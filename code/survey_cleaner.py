"""Step 1 of the pipeline: clean the AI attitudes survey.

Reads the raw Google Forms export (data/survey_raw.xlsx), cleans and recodes it,
and saves the result to cache/survey_clean.csv. Run it from the repo root:

    python code/survey_cleaner.py
"""
import re
import os
import pandas as pd

RAW_FILE = "data/survey_raw.xlsx"
CLEAN_FILE = "cache/survey_clean.csv"

# long Google Forms names -> short column names
RENAME_MAP = {
    "Timestamp": "timestamp",
    "How often do you use AI tools?": "ai_freq",
    "How would you describe your knowledge of AI?": "ai_know",
    "How often do you check information from AI tools against another source?": "ai_verify",
    "What do you use AI tools for most often?": "ai_use_for",
    "I fear AI.": "att_fear",
    "I trust AI.": "att_trust",
    "AI will destroy humankind.": "att_destroy",
    "AI will benefit humankind.": "att_benefit",
    "AI will cause many job losses.": "att_jobs",
    "AI will do more good than harm for society.": "att_goodharm",
    "AI makes it harder to know what’s real online.": "att_real",
    "Recommending music, shows, or videos to you.": "cf_recs",
    "Writing emails for you.": "cf_email",
    "Screening your job applications when you apply for a job.": "cf_jobscreen",
    "Helping a doctor diagnose a medical condition you have.": "cf_medical",
    "Driving a car you are in.": "cf_driving",
    "Writing a news article you read.": "cf_news",
    "Playing a character in a TV show or movie you watch.": "cf_actor",
    "What is your age group?": "age_group",
    "Which best describes your gender?": "gender",
    "What is the highest level of education you have completed?": "education",
    "Which best describes your current employment status?": "employment",
}

# answer text -> numbers
AGREE = {"Strongly disagree": 1, "Disagree": 2, "Neither agree nor disagree": 3,
         "Agree": 4, "Strongly agree": 5}
COMFORT = {"Not comfortable at all": 1, "Slightly comfortable": 2,
           "Moderately comfortable": 3, "Very comfortable": 4, "Extremely comfortable": 5}
GENERATIONS = {"18 - 29 years old (born 1997-2008)": "Gen Z",
               "30 - 45 years old (born 1981-1996)": "Millennial",
               "46 - 61 years old (born 1965-1980)": "Gen X",
               "62 - 80 years old (born 1946-1964)": "Boomer"}

ATT_COLS = ["att_fear", "att_trust", "att_destroy", "att_benefit",
            "att_jobs", "att_goodharm", "att_real"]
CF_COLS = ["cf_recs", "cf_email", "cf_jobscreen", "cf_medical",
           "cf_driving", "cf_news", "cf_actor"]
# "positive" statements get flipped so 5 always = more skeptical
POSITIVE_COLS = ["att_trust", "att_benefit", "att_goodharm"]
SKEP_COLS = ["att_fear", "att_destroy", "att_jobs", "att_real",
             "att_trust_r", "att_benefit_r", "att_goodharm_r"]


def load_survey(filename: str) -> pd.DataFrame:
    """Read the raw Google Forms export. Stops with a clear message if the file is missing."""
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Can't find {filename}. Put the Google Forms export in data/")
    return pd.read_excel(filename)


def short_name(col: str) -> str:
    """Grab the text inside [brackets] from a Google Forms column name.
    "Rate your agreement... [I fear AI.]" -> "I fear AI."
    No brackets? Just return the name with extra spaces removed.
    """
    match = re.search(r"\[(.*)\]", col)
    if match:
        return match.group(1).strip()
    return col.strip()


def rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Shorten the Google Forms column names, then swap in the short code names."""
    df = df.rename(columns=short_name)
    df = df.rename(columns=RENAME_MAP)
    return df


def recode(answers: pd.Series, lookup: dict) -> pd.Series:
    """Turn answer text into numbers with a lookup dictionary.
    Raises an error if an answer isn't in the dictionary, so a typo can't turn into a blank.
    """
    numbers = answers.map(lookup)
    not_found = answers[numbers.isna() & answers.notna()].unique()
    if len(not_found) > 0:
        raise ValueError(f"Answers in {answers.name} not in lookup: {list(not_found)}")
    return numbers


def reverse_code(score):
    """Flip a 1-5 score: 5 -> 1, 4 -> 2, 3 stays 3."""
    return 6 - score


def clean_survey(df: pd.DataFrame) -> pd.DataFrame:
    """Run every cleaning step on the raw survey and return the clean table."""
    df = rename_columns(df)

    # agree/disagree and comfort answers -> 1 to 5
    for col in ATT_COLS:
        df[col] = recode(df[col], AGREE)
    for col in CF_COLS:
        df[col] = recode(df[col], COMFORT)

    # flip the positive statements
    for col in POSITIVE_COLS:
        df[col + "_r"] = df[col].apply(reverse_code)

    # one score per person = average of their answers
    df["skep_score"] = df[SKEP_COLS].mean(axis=1).round(2)
    df["comfort_score"] = df[CF_COLS].mean(axis=1).round(2)

    # long age group labels -> generation names
    df["generation"] = recode(df["age_group"], GENERATIONS)

    # keep only the columns we need (drops timestamp, consent, open-ended answers)
    keep_cols = (["ai_freq", "ai_know", "ai_verify", "ai_use_for"] + ATT_COLS + CF_COLS
                 + [c + "_r" for c in POSITIVE_COLS]
                 + ["skep_score", "comfort_score", "generation", "age_group",
                    "gender", "education", "employment"])
    return df[keep_cols]


def save_survey(df: pd.DataFrame, filename: str) -> None:
    """Save the clean table to CSV, making the folder first if it's missing."""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    df.to_csv(filename, index=False)


if __name__ == "__main__":
    raw = load_survey(RAW_FILE)
    print(f"loaded {len(raw)} responses")
    clean = clean_survey(raw)
    save_survey(clean, CLEAN_FILE)
    print(f"saved {len(clean)} rows, {len(clean.columns)} columns to {CLEAN_FILE}")
