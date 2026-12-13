"""Smoke tests: does each step of the pipeline run start to finish without crashing?"""

import subprocess
import sys

import pandas as pd
from streamlit.testing.v1 import AppTest


def run(script):
    return subprocess.run([sys.executable, script], capture_output=True, text=True, timeout=60)


def test_cleaner_runs():
    result = run("code/survey_cleaner.py")
    assert result.returncode == 0, result.stderr
    assert "saved 129 rows" in result.stdout


def test_clean_file_looks_right():
    clean = pd.read_csv("cache/survey_clean.csv")
    assert len(clean) == 129
    assert clean["skep_score"].between(1, 5).all()
    assert clean["comfort_score"].between(1, 5).all()
    assert clean["generation"].notna().all()
    assert "timestamp" not in clean.columns


def test_stats_runs():
    result = run("code/survey_stats.py")
    assert result.returncode == 0, result.stderr
    tests = pd.read_csv("cache/significance_tests.csv")
    assert tests["p_adjusted"].between(0, 1).all()


def test_dashboard_runs():
    # path is relative to this test file
    app = AppTest.from_file("../code/survey_ui.py").run(timeout=30)
    assert not app.exception
