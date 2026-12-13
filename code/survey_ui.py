"""Step 2 of the pipeline: Streamlit dashboard built from cache/survey_clean.csv.

Run it with Run and Debug -> Streamlit Run: Current File, or:

    streamlit run code/survey_ui.py
"""
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import streamlit as st

CLEAN_FILE = "cache/survey_clean.csv"
GEN_ORDER = ["Gen Z", "Millennial", "Gen X", "Boomer"]

# short column names -> readable labels for the charts
LABELS = {
    "att_fear": "I fear AI",
    "att_trust": "I trust AI",
    "att_destroy": "AI will destroy humankind",
    "att_benefit": "AI will benefit humankind",
    "att_jobs": "AI will cause job losses",
    "att_goodharm": "More good than harm",
    "att_real": "Harder to know what's real",
    "cf_recs": "Music/show recs",
    "cf_email": "Writing emails",
    "cf_jobscreen": "Screening job apps",
    "cf_medical": "Medical diagnosis",
    "cf_driving": "Driving a car",
    "cf_news": "Writing news",
    "cf_actor": "Acting in TV/film",
}


@st.cache_data
def load_clean(filename: str) -> pd.DataFrame:
    """Load the clean CSV the cleaner script made."""
    return pd.read_csv(filename)


def to_long(df: pd.DataFrame, cols: list) -> pd.DataFrame:
    """Melt wide -> long: one row per person per question, with readable labels."""
    long_df = df.melt(id_vars=["generation"], value_vars=cols,
                      var_name="question", value_name="score")
    long_df["question"] = long_df["question"].map(LABELS)
    return long_df


st.title("AI Skepticism Across Generations")
st.caption("IST 414 survey, 129 responses. 1 = strongly disagree / not comfortable, 5 = strongly agree / extremely comfortable")

try:
    survey = load_clean(CLEAN_FILE)
except FileNotFoundError:
    st.error(f"Can't find {CLEAN_FILE}. Run `python code/survey_cleaner.py` first.")
    st.stop()

# sidebar filter: which generations to show
picked = st.sidebar.multiselect("Generations", GEN_ORDER, default=GEN_ORDER)
survey = survey[survey["generation"].isin(picked)]
st.sidebar.write("Responses per generation:")
st.sidebar.dataframe(survey["generation"].value_counts())

# 1. overall scores by generation
st.subheader("Overall scores by generation")
score = st.selectbox("Score", ["skep_score", "comfort_score"],
                     format_func=lambda s: "Skepticism score" if s == "skep_score" else "Comfort score")
figure, series1 = plt.subplots()
sns.barplot(data=survey, x="generation", y=score, hue="generation",
            order=[g for g in GEN_ORDER if g in picked], errorbar=None, ax=series1)
series1.set_ylim(1, 5)
st.pyplot(figure)

# 2. heatmap: every question x every generation
st.subheader("Average answer to each question")
section = st.radio("Questions", ["Attitudes", "Comfort with AI..."], horizontal=True)
if section == "Attitudes":
    cols = [c for c in LABELS if c.startswith("att_")]
else:
    cols = [c for c in LABELS if c.startswith("cf_")]

long_df = to_long(survey, cols)
heat = long_df.pivot_table(values="score", index="question", columns="generation", aggfunc="mean")
heat = heat[[g for g in GEN_ORDER if g in heat.columns]]
figure2, series2 = plt.subplots()
sns.heatmap(heat, annot=True, cmap="Blues", vmin=1, vmax=5, ax=series2)
st.pyplot(figure2)

# 3. the data itself
with st.expander("See the clean data"):
    st.dataframe(survey)