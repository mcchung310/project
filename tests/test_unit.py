"""Unit tests: each function on small inputs you can check by hand."""

import pandas as pd
import pytest

from survey_cleaner import short_name, recode, reverse_code, AGREE, COMFORT, GENERATIONS
from survey_stats import holm_correction, generation_summary


# ---------- survey_cleaner.py ----------

def test_short_name_with_brackets():
    assert short_name("Rate your agreement with the following statements. [I fear AI.]") == "I fear AI."
    assert short_name("How comfortable would you be with AI... [Driving a car you are in.]") == "Driving a car you are in."


def test_short_name_without_brackets():
    # no brackets: keep the name, just trim the extra space at the end
    assert short_name("How often do you use AI tools? ") == "How often do you use AI tools?"


def test_recode_agree():
    answers = pd.Series(["Strongly agree", "Neither agree nor disagree", "Strongly disagree"])
    assert recode(answers, AGREE).tolist() == [5, 3, 1]


def test_recode_comfort():
    answers = pd.Series(["Not comfortable at all", "Very comfortable"])
    assert recode(answers, COMFORT).tolist() == [1, 4]


def test_recode_generation():
    answers = pd.Series(["18 - 29 years old (born 1997-2008)", "46 - 61 years old (born 1965-1980)"])
    assert recode(answers, GENERATIONS).tolist() == ["Gen Z", "Gen X"]


def test_recode_typo_raises_error():
    # "Strongly Agree" (capital A) isn't in the lookup, so it should stop the pipeline
    answers = pd.Series(["Agree", "Strongly Agree"])
    with pytest.raises(ValueError):
        recode(answers, AGREE)


def test_reverse_code():
    assert reverse_code(5) == 1
    assert reverse_code(4) == 2
    assert reverse_code(3) == 3


# ---------- survey_stats.py ----------

def test_holm_correction():
    # sorted: 0.01 x 3 = 0.03, then 0.03 x 2 = 0.06, then 0.04 x 1 = 0.04
    # but a p-value can't go down as you move up the list, so 0.04 becomes 0.06
    assert holm_correction([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_holm_never_above_one():
    assert holm_correction([0.5, 0.9]) == [1.0, 1.0]


def test_generation_summary():
    # 3 made-up people: two Gen Z, one Boomer
    people = pd.DataFrame({
        "generation": ["Gen Z", "Gen Z", "Boomer"],
        "skep_score": [4.0, 3.0, 2.0],
        "comfort_score": [1.0, 2.0, 5.0],
    })
    summary = generation_summary(people).set_index("generation")
    assert summary.loc["Gen Z", "n"] == 2
    assert summary.loc["Gen Z", "skep_mean"] == 3.5
    assert summary.loc["Boomer", "comfort_mean"] == 5.0
    assert summary.loc["Gen Z", "pct"] == pytest.approx(66.67)
