"""End-to-end smoke coverage for the Streamlit dashboard workflow."""

from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "soccer_app" / "streamlit_app.py"
RESULT_PAGES = (
    "League Forecast",
    "Team Explorer",
    "Model Comparison",
    "Statistical Diagnostics",
)


def test_default_dashboard_workflow_renders_without_errors() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=120).run()
    assert not app.exception
    assert not app.error

    run_model = next(button for button in app.button if button.label == "Run Model")
    run_model.click().run()
    assert not app.exception
    assert not app.error

    for page in RESULT_PAGES:
        app.segmented_control[0].set_value(page).run()
        assert not app.exception, page
        assert not app.error, page
