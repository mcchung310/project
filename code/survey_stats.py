"""Step 2 of the pipeline: summarize the clean survey and test the differences.

Reads cache/survey_clean.csv and saves three tables the dashboard uses:
    cache/generation_summary.csv   how many people per generation + average scores
    cache/significance_tests.csv   is each difference real, or could it be luck?
    cache/task_comfort.csv         average comfort with each AI task, per generation

Run it from the repo root:

    python code/survey_stats.py
"""
import os
import itertools
import pandas as pd
from scipy import stats

CLEAN_FILE = "cache/survey_clean.csv"
SUMMARY_FILE = "cache/generation_summary.csv"
TESTS_FILE = "cache/significance_tests.csv"
TASKS_FILE = "cache/task_comfort.csv"

GEN_ORDER = ["Gen Z", "Millennial", "Gen X", "Boomer"]
SCORES = ["skep_score", "comfort_score"]
CF_COLS = ["cf_recs", "cf_email", "cf_jobscreen", "cf_medical",
           "cf_driving", "cf_news", "cf_actor"]


def load_clean(filename: str) -> pd.DataFrame:
    """Read the clean CSV that survey_cleaner.py made."""
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Can't find {filename}. Run python code/survey_cleaner.py first.")
    return pd.read_csv(filename)


def generation_summary(df: pd.DataFrame) -> pd.DataFrame:
    """One row per generation: number of people, % of the sample, and average scores."""
    summary = df.groupby("generation").agg(
        n=("generation", "size"),
        skep_mean=("skep_score", "mean"),
        comfort_mean=("comfort_score", "mean"),
    )
    summary["pct"] = summary["n"] / summary["n"].sum() * 100
    summary = summary.reindex(GEN_ORDER).reset_index()
    return summary.round(2)


def holm_correction(p_values: list) -> list:
    """Holm correction: makes p-values stricter when you run several tests at once.

    Sort the p-values smallest to largest. Multiply the smallest by the number of tests,
    the next by (number of tests - 1), and so on. A p-value can't go down as you move
    up the list, and can't go above 1.
    """
    m = len(p_values)
    order = sorted(range(m), key=lambda i: p_values[i])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, i in enumerate(order):
        value = min(1.0, p_values[i] * (m - rank))
        running_max = max(running_max, value)
        adjusted[i] = running_max
    return adjusted


def significance_tests(df: pd.DataFrame, score: str) -> pd.DataFrame:
    """Test whether a score really differs by generation.

    1. One-way ANOVA: is there ANY difference between the 4 generations?
    2. Welch t-test for every pair of generations, then Holm correction.
    """
    groups = [df.loc[df["generation"] == g, score] for g in GEN_ORDER]
    anova = stats.f_oneway(*groups)
    rows = [{"score": score, "comparison": "All 4 generations (ANOVA)",
             "p_value": anova.pvalue, "p_adjusted": anova.pvalue}]

    pairs = list(itertools.combinations(GEN_ORDER, 2))
    raw_p = []
    for a, b in pairs:
        test = stats.ttest_ind(df.loc[df["generation"] == a, score],
                               df.loc[df["generation"] == b, score],
                               equal_var=False)   # Welch: doesn't assume equal spread
        raw_p.append(test.pvalue)
    for (a, b), p, p_adj in zip(pairs, raw_p, holm_correction(raw_p)):
        rows.append({"score": score, "comparison": f"{a} vs {b}",
                     "p_value": p, "p_adjusted": p_adj})

    result = pd.DataFrame(rows)
    result["significant"] = result["p_adjusted"] < 0.05
    return result.round(4)


def task_comfort(df: pd.DataFrame) -> pd.DataFrame:
    """Average comfort (1-5) with each AI task, one column per generation."""
    long_df = df.melt(id_vars=["generation"], value_vars=CF_COLS,
                      var_name="task", value_name="comfort")
    table = long_df.pivot_table(values="comfort", index="task",
                                columns="generation", aggfunc="mean")
    return table[GEN_ORDER].round(2).reset_index()


if __name__ == "__main__":
    survey = load_clean(CLEAN_FILE)

    summary = generation_summary(survey)
    summary.to_csv(SUMMARY_FILE, index=False)
    print(summary)

    tests = pd.concat([significance_tests(survey, s) for s in SCORES])
    tests.to_csv(TESTS_FILE, index=False)
    print(tests)

    tasks = task_comfort(survey)
    tasks.to_csv(TASKS_FILE, index=False)
    print(tasks)
    print(f"saved {SUMMARY_FILE}, {TESTS_FILE}, {TASKS_FILE}")