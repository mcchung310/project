# rough streamlit chart to see if a heatmap by generation makes sense
import re
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import streamlit as st

df = pd.read_excel("data/survey_raw.xlsx")
df.columns = [re.search(r"\[(.*)\]", c).group(1) if "[" in c else c for c in df.columns]

agree = {"Strongly disagree": 1, "Disagree": 2, "Neither agree nor disagree": 3,
         "Agree": 4, "Strongly agree": 5}
statements = ["I fear AI.", "I trust AI.", "AI will destroy humankind."]
for s in statements:
    df[s] = df[s].map(agree)
df["generation"] = df["What is your age group?"]

st.title("AI Attitudes by Generation (Draft)")
st.dataframe(df[statements + ["generation"]])

# melt so each row = one person's answer to one statement
long_df = df.melt(id_vars=["generation"], value_vars=statements,
                  var_name="statement", value_name="score")
heat = long_df.pivot_table(values="score", index="statement", columns="generation", aggfunc="mean")

figure, series1 = plt.subplots()
sns.heatmap(heat, annot=True, ax=series1)
st.pyplot(figure)