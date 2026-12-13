"""Stats helpers for the dashboard: sample table, ANOVA, Welch t-tests with Holm correction."""
from itertools import combinations

import pandas as pd
from scipy import stats

GEN_ORDER = ["Gen Z", "Millennial", "Gen X", "Boomer"]
GEN_INFO = {"Gen Z": ("1997 - 2008", "18-29"),
            "Millennial": ("1981 - 1996", "30-45"),
            "Gen X": ("1965 - 1980", "46-61"),
            "Boomer": ("1946 - 1964", "62-80")}


def sample_table(df: pd.DataFrame) -> pd.DataFrame:
    """Count people per generation, like the table on the poster."""
    rows = []
    for gen in GEN_ORDER:
        n = (df["generation"] == gen).sum()
        if n > 0:
            born, age = GEN_INFO[gen]
            rows.append({"Generation": gen, "Born": born, "Age": age, "n": n,
                         "%": round(100 * n / len(df), 1)})
    return pd.DataFrame(rows)


def anova(df: pd.DataFrame, score: str) -> float:
    """One-way ANOVA p-value: do the generations differ at all on this score?"""
    groups = [df.loc[df["generation"] == g, score] for g in GEN_ORDER]
    groups = [g for g in groups if len(g) > 1]
    if len(groups) < 2:
        return float("nan")
    return stats.f_oneway(*groups).pvalue


def welch_test(df: pd.DataFrame, score: str, gen1: str, gen2: str) -> float:
    """Welch t-test p-value comparing two generations (doesn't assume equal spread)."""
    a = df.loc[df["generation"] == gen1, score]
    b = df.loc[df["generation"] == gen2, score]
    if len(a) < 2 or len(b) < 2:
        return float("nan")
    return stats.ttest_ind(a, b, equal_var=False).pvalue


def holm_adjust(pvalues: list) -> list:
    """Holm correction: makes p-values stricter when you run lots of tests at once.
    Smallest p gets multiplied by the number of tests, the next by one less, and so on.
    """
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, i in enumerate(order):
        value = min(1.0, (m - rank) * pvalues[i])
        running_max = max(running_max, value)   # adjusted p's can't go down
        adjusted[i] = running_max
    return adjusted


def pairwise_table(df: pd.DataFrame, score: str) -> pd.DataFrame:
    """Every pair of generations: means, Welch p-value, Holm-adjusted p-value."""
    gens = [g for g in GEN_ORDER if (df["generation"] == g).sum() > 1]
    rows = []
    for gen1, gen2 in combinations(gens, 2):
        rows.append({"Pair": f"{gen1} vs. {gen2}",
                     "Mean 1": round(df.loc[df["generation"] == gen1, score].mean(), 2),
                     "Mean 2": round(df.loc[df["generation"] == gen2, score].mean(), 2),
                     "p": welch_test(df, score, gen1, gen2)})
    table = pd.DataFrame(rows)
    if len(table) > 0:
        table["Holm p"] = holm_adjust(table["p"].tolist())
        table["Significant?"] = table["Holm p"] < 0.05
        table["p"] = table["p"].round(3)
        table["Holm p"] = table["Holm p"].round(3)
    return table