"""Smoke test: the Streamlit app runs end to end without exceptions."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def test_app_runs():
    at = AppTest.from_file(APP, default_timeout=90).run()
    assert not at.exception
    labels = [m.label for m in at.metric]
    assert "Revenue FY26" in labels and len(labels) == 6
