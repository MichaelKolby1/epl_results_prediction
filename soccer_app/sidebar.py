"""Persistent global dashboard configuration sidebar."""

from __future__ import annotations

from dataclasses import replace

import streamlit as st

from soccer_models.config import (
    ALGORITHMS,
    DEFAULT_DASHBOARD_CONFIG,
    DEFAULT_CURRENT_FEATURES,
    DEFAULT_PREVIOUS_FEATURES,
    DEFAULT_TRANSFER_FEATURES,
    LEAGUES,
    PRESET_NAMES,
    DashboardConfig,
    TrainingConfig,
    preset_components,
    redundancy_warnings,
    season_label,
)

from .config import APP_CODENAME


WIDGET_DEFAULTS = {
    "league_key": DEFAULT_DASHBOARD_CONFIG.training.league_key,
    "evaluation_season": DEFAULT_DASHBOARD_CONFIG.evaluation_season,
    "algorithm": DEFAULT_DASHBOARD_CONFIG.training.algorithm,
    "current_window": 10,
    "previous_window": 10,
    "current_features": list(DEFAULT_CURRENT_FEATURES),
    "previous_features": list(DEFAULT_PREVIOUS_FEATURES),
    "transfer_features": list(DEFAULT_TRANSFER_FEATURES),
    "include_promoted": True,
    "preset_selector": "Experiment C",
}


def _initialize_state() -> None:
    for key, value in WIDGET_DEFAULTS.items():
        st.session_state.setdefault(key, value.copy() if isinstance(value, list) else value)
    st.session_state.setdefault("active_dashboard_config", DEFAULT_DASHBOARD_CONFIG)
    st.session_state.setdefault("saved_configurations", [])


def _set_category(key: str, values: tuple[str, ...]) -> None:
    st.session_state[key] = list(values)


def _apply_preset() -> None:
    preset = st.session_state["preset_selector"]
    if preset == "Custom":
        return
    current, previous, transfer, promoted = preset_components(preset)
    st.session_state["current_features"] = list(current)
    st.session_state["previous_features"] = list(previous)
    st.session_state["transfer_features"] = list(transfer)
    st.session_state["include_promoted"] = promoted


def _reset_defaults() -> None:
    for key, value in WIDGET_DEFAULTS.items():
        st.session_state[key] = value.copy() if isinstance(value, list) else value
    st.session_state["active_dashboard_config"] = DEFAULT_DASHBOARD_CONFIG


def _feature_selector(
    title: str,
    key: str,
    options: tuple[str, ...],
    research_defaults: tuple[str, ...],
) -> None:
    with st.expander(title, expanded=False):
        columns = st.columns(3)
        columns[0].button(
            "Select all",
            key=f"{key}_all",
            on_click=_set_category,
            args=(key, options),
            width="stretch",
        )
        columns[1].button(
            "Clear",
            key=f"{key}_clear",
            on_click=_set_category,
            args=(key, ()),
            width="stretch",
        )
        columns[2].button(
            "Defaults",
            key=f"{key}_defaults",
            on_click=_set_category,
            args=(key, research_defaults),
            width="stretch",
        )
        st.multiselect(
            "Predictors",
            options=options,
            key=key,
            label_visibility="collapsed",
        )


def render_sidebar(
    feature_groups: dict[str, tuple[str, ...]],
) -> tuple[DashboardConfig | None, bool, str]:
    _initialize_state()
    with st.sidebar:
        st.markdown(f"## ⚽ {APP_CODENAME}")
        page = st.radio(
            "Navigate",
            [
                "League Forecast",
                "Team Explorer",
                "Model Comparison",
                "Statistical Diagnostics",
            ],
            label_visibility="collapsed",
        )
        st.divider()
        st.markdown("### Model configuration")

        league_keys = list(LEAGUES)
        st.selectbox(
            "Football league",
            league_keys,
            format_func=lambda key: (
                f"{LEAGUES[key].display_name}"
                + (" · Ready" if LEAGUES[key].operational else " · Roadmap")
            ),
            key="league_key",
        )
        selected_league = LEAGUES[st.session_state["league_key"]]
        if selected_league.operational:
            st.markdown(
                '<span class="status-operational">● Operational</span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="status-roadmap">● Not yet validated</span>',
                unsafe_allow_html=True,
            )
            st.caption(selected_league.status)

        st.selectbox(
            "Evaluation season",
            [2023, 2024, 2025],
            format_func=season_label,
            key="evaluation_season",
        )
        st.selectbox("Regression algorithm", ALGORITHMS, key="algorithm")
        st.slider("Current-season match window", 5, 20, key="current_window")
        st.slider("Previous-season match window", 5, 20, key="previous_window")

        st.markdown("#### Feature preset")
        preset_columns = st.columns([2, 1])
        preset_columns[0].selectbox(
            "Feature preset",
            PRESET_NAMES,
            key="preset_selector",
            label_visibility="collapsed",
        )
        preset_columns[1].button(
            "Apply",
            on_click=_apply_preset,
            width="stretch",
        )

        _feature_selector(
            "Current-season performance",
            "current_features",
            feature_groups["current"],
            DEFAULT_CURRENT_FEATURES,
        )
        _feature_selector(
            "Previous-season performance",
            "previous_features",
            feature_groups["previous"],
            DEFAULT_PREVIOUS_FEATURES,
        )
        _feature_selector(
            "Summer transfer activity",
            "transfer_features",
            feature_groups["transfer"],
            DEFAULT_TRANSFER_FEATURES,
        )
        st.checkbox("Include promotion indicator", key="include_promoted")

        selected_features = (
            list(st.session_state["current_features"])
            + list(st.session_state["previous_features"])
            + list(st.session_state["transfer_features"])
            + (["Promoted"] if st.session_state["include_promoted"] else [])
        )
        for warning in redundancy_warnings(selected_features):
            st.warning(warning, icon="⚠️")

        with st.expander("Fixed methodology", expanded=False):
            st.markdown(
                """
                - Development: 2016/17–2022/23
                - Test: 2023/24–2025/26
                - Seven leave-one-season-out validation folds
                - MSE-selected `GridSearchCV`
                - Scaling inside every training fold
                - Remaining points response
                - Existing promoted-club imputation

                Validation holds out complete seasons but is not strictly chronological.
                """
            )

        configuration: DashboardConfig | None = None
        validation_error: str | None = None
        try:
            training = TrainingConfig(
                league_key=st.session_state["league_key"],
                algorithm=st.session_state["algorithm"],
                current_window=st.session_state["current_window"],
                previous_window=st.session_state["previous_window"],
                current_features=tuple(st.session_state["current_features"]),
                previous_features=tuple(st.session_state["previous_features"]),
                transfer_features=tuple(st.session_state["transfer_features"]),
                include_promoted=st.session_state["include_promoted"],
            )
            configuration = DashboardConfig(
                training=training,
                evaluation_season=st.session_state["evaluation_season"],
            )
        except ValueError as exc:
            validation_error = str(exc)
            st.error(validation_error)

        action_columns = st.columns(2)
        action_columns[0].button(
            "Reset defaults",
            on_click=_reset_defaults,
            width="stretch",
        )
        run_clicked = action_columns[1].button(
            "Run model",
            type="primary",
            disabled=(configuration is None or not selected_league.operational),
            width="stretch",
        )
        st.caption(
            "Changes remain pending until **Run model** is selected. Trained models are "
            "cached by league, match windows, algorithm, and predictors."
        )
    return configuration, run_clicked, page
