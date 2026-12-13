"""Smoke tests: does each program run start to finish without crashing?"""

import subprocess
import sys

import pandas as pd
from streamlit.testing.v1 import AppTest


def test_cleaner_runs():
    result = subprocess.run(
        [sys.executable, "code/survey_cleaner.py"],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
    assert "saved 129 rows" in result.stdout


def test_clean_file_looks_right():
    clean = pd.read_csv("cache/survey_clean.csv")
    assert len(clean) == 129
    # scores stay between 1 and 5
    assert clean["skep_score"].between(1, 5).all()
    assert clean["comfort_score"].between(1, 5).all()
    # every person got a generation
    assert clean["generation"].notna().all()
    # private columns are gone
    assert "timestamp" not in clean.columns


def test_dashboard_runs():
    # path is relative to this test file
    app = AppTest.from_file("../code/survey_ui.py").run(timeout=30)
    assert not app.exception
