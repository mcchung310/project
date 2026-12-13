"""Unit tests: each cleaning function on small inputs that can be checked by hand."""

import pandas as pd
import pytest

from survey_cleaner import short_name, recode, reverse_code, AGREE, COMFORT, GENERATIONS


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