import re
import pandas as pd
 
df = pd.read_excel("data/survey_raw.xlsx")
 
# the column names are super long, grab the part in [brackets]
new_names = []
for col in df.columns:
    match = re.search(r"\[(.*)\]", col)
    if match:
        new_names.append(match.group(1).strip())
    else:
        new_names.append(col.strip())
df.columns = new_names
 
agree = {"Strongly disagree": 1, "Disagree": 2, "Neither agree nor disagree": 3,
         "Agree": 4, "Strongly agree": 5}
statements = ["I fear AI.", "I trust AI.", "AI will destroy humankind.",
              "AI will benefit humankind.", "AI will cause many job losses.",
              "AI will do more good than harm for society.",
              "AI makes it harder to know what’s real online."]
for s in statements:
    df[s] = df[s].map(agree)
 
gen = {"18 - 29 years old (born 1997-2008)": "Gen Z",
       "30 - 45 years old (born 1981-1996)": "Millennial",
       "46 - 61 years old (born 1965-1980)": "Gen X",
       "62 - 80 years old (born 1946-1964)": "Boomer"}
df["generation"] = df["What is your age group?"].map(gen)
 
# did anything not map? 
print(df[statements + ["generation"]].isna().sum())
 
print(df.groupby("generation")[statements].mean().round(2))
print(df["generation"].value_counts())