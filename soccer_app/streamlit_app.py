"""Soccer forecasting dashboard Streamlit entry point."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for path in (ROOT, SRC):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from soccer_models.config import LEAGUES  # noqa: E402

from soccer_app.components import app_footer  # noqa: E402
from soccer_app.config import APP_ICON, APP_NAME  # noqa: E402
from soccer_app.configuration import (  # noqa: E402
    initialize_state,
    render as render_configuration,
)
from soccer_app.pages import (  # noqa: E402
    league_forecast,
    model_comparison,
    statistical_diagnostics,
    team_explorer,
)
from soccer_app.services import (  # noqa: E402
    get_dataset,
    get_model_result,
    static_feature_groups,
)
from soccer_app.styles import apply_app_styles  # noqa: E402


LOGGER = logging.getLogger(__name__)


st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="collapsed",
)
apply_app_styles()

try:
    feature_groups = static_feature_groups()
except Exception:
    LOGGER.exception("Unable to load the dashboard's bundled modeling data.")
    st.error(
        "The dashboard could not load its bundled Premier League modeling data. "
        "Please refresh the page. If the problem continues, contact the dashboard "
        "maintainer."
    )
    st.stop()

initialize_state()

PAGE_OPTIONS = (
    "Model Configuration",
    "League Forecast",
    "Team Explorer",
    "Model Comparison",
    "Statistical Diagnostics",
)

if not st.session_state["model_has_run"]:
    render_configuration(feature_groups)
    app_footer()
    st.stop()

active_config = st.session_state["active_dashboard_config"]
active_league = LEAGUES[active_config.training.league_key]
if not active_league.operational:
    st.error(
        f"{active_league.display_name} is configured for future expansion but its full "
        "data pipeline has not been validated. Select Premier League and run the model."
    )
    st.stop()

try:
    with st.spinner("Loading cached features and tuned model…"):
        active_data = get_dataset(active_config.training)
        active_result = get_model_result(active_config.training)
except Exception:
    LOGGER.exception("Unable to prepare the selected dashboard model configuration.")
    st.error(
        "The selected model could not be prepared. Return to Model Configuration, "
        "adjust the settings, and try again. If the problem continues, contact the "
        "dashboard maintainer."
    )
    if st.button("Return to Model Configuration", type="primary"):
        st.session_state["active_page"] = "Model Configuration"
        st.session_state["model_has_run"] = False
        st.rerun()
    app_footer()
    st.stop()

if st.session_state.get("active_page") not in PAGE_OPTIONS:
    st.session_state["active_page"] = "Model Configuration"

active_page = st.segmented_control(
    "Dashboard page",
    PAGE_OPTIONS,
    key="active_page",
    required=True,
    width="stretch",
    label_visibility="collapsed",
)

if active_page == "Model Configuration":
    render_configuration(feature_groups)
elif active_page == "League Forecast":
    league_forecast.render(active_config, active_result)
elif active_page == "Team Explorer":
    team_explorer.render(active_config, active_result, active_data)
elif active_page == "Model Comparison":
    model_comparison.render(active_config, active_result)
elif active_page == "Statistical Diagnostics":
    statistical_diagnostics.render(active_config, active_result, active_data)

app_footer()
