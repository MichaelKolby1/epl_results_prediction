"""PitchIQ Streamlit entry point."""

from __future__ import annotations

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
from soccer_app.pages import (  # noqa: E402
    league_forecast,
    model_comparison,
    statistical_diagnostics,
    team_explorer,
)
from soccer_app.services import (  # noqa: E402
    get_dataset,
    get_match_counts,
    get_model_result,
    static_feature_groups,
)
from soccer_app.sidebar import render_sidebar  # noqa: E402
from soccer_app.styles import apply_app_styles  # noqa: E402


st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_app_styles()

feature_groups = static_feature_groups()
pending_config, run_clicked, selected_page = render_sidebar(feature_groups)

if run_clicked and pending_config is not None:
    st.session_state["active_dashboard_config"] = pending_config

active_config = st.session_state["active_dashboard_config"]
active_league = LEAGUES[active_config.training.league_key]
if not active_league.operational:
    st.error(
        f"{active_league.display_name} is configured for future expansion but its full "
        "data pipeline has not been validated. Select Premier League and run the model."
    )
    st.stop()

with st.spinner("Loading cached features and tuned model…"):
    active_data = get_dataset(active_config.training)
    active_result = get_model_result(active_config.training)

if selected_page == "League Forecast":
    league_forecast.render(active_config, active_result, get_match_counts())
elif selected_page == "Team Explorer":
    team_explorer.render(active_config, active_result, active_data)
elif selected_page == "Model Comparison":
    model_comparison.render(active_config, active_result)
else:
    statistical_diagnostics.render(active_config, active_result, active_data)

app_footer()
