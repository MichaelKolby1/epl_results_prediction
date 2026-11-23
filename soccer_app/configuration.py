"""Compact landing page and model configuration workspace."""

from __future__ import annotations

from html import escape

import streamlit as st

from soccer_models.config import (
    ALGORITHMS,
    DEFAULT_CURRENT_FEATURES,
    DEFAULT_DASHBOARD_CONFIG,
    DEFAULT_PREVIOUS_FEATURES,
    DEFAULT_TRANSFER_FEATURES,
    LEAGUES,
    MODEL_SEASONS,
    DashboardConfig,
    TrainingConfig,
    preset_components,
    redundancy_warnings,
    season_label,
)

from .assets import image_data_uri, league_logo_path
from .components import page_header


DEFAULT_FEATURE_SET = "Default predictor set"
FEATURE_SET_OPTIONS = {
    DEFAULT_FEATURE_SET: "Experiment C",
    "Current season only": "Experiment A",
    "Current + previous season": "Experiment B",
    "Current + previous + transfer": "Experiment C",
}

WIDGET_DEFAULTS = {
    "league_key": DEFAULT_DASHBOARD_CONFIG.training.league_key,
    "evaluation_season": DEFAULT_DASHBOARD_CONFIG.evaluation_season,
    "algorithm": DEFAULT_DASHBOARD_CONFIG.training.algorithm,
    "current_window": 10,
    "previous_window": 10,
    "current_features": list(DEFAULT_CURRENT_FEATURES),
    "previous_features": [*DEFAULT_PREVIOUS_FEATURES, "Promoted"],
    "transfer_features": list(DEFAULT_TRANSFER_FEATURES),
    "feature_set_selector": DEFAULT_FEATURE_SET,
    "predictors_manually_modified": False,
}

CONFIGURATION_WIDGET_KEYS = (
    "league_key",
    "evaluation_season",
    "algorithm",
    "current_window",
    "previous_window",
    "current_features",
    "previous_features",
    "transfer_features",
    "feature_set_selector",
)


def _active_widget_values(configuration: DashboardConfig) -> dict[str, object]:
    training = configuration.training
    return {
        "league_key": training.league_key,
        "evaluation_season": configuration.evaluation_season,
        "algorithm": training.algorithm,
        "current_window": training.current_window,
        "previous_window": training.previous_window,
        "current_features": list(training.current_features),
        "previous_features": [
            *training.previous_features,
            *(["Promoted"] if training.include_promoted else []),
        ],
        "transfer_features": list(training.transfer_features),
        "feature_set_selector": st.session_state.get(
            "active_feature_set_label", DEFAULT_FEATURE_SET
        ),
        "predictors_manually_modified": st.session_state.get(
            "active_predictors_manually_modified", False
        ),
    }


def initialize_state() -> None:
    st.session_state.setdefault("active_dashboard_config", DEFAULT_DASHBOARD_CONFIG)
    st.session_state.setdefault("saved_configurations", [])
    st.session_state.setdefault("model_has_run", False)
    st.session_state.setdefault("active_page", "Model Configuration")
    st.session_state.setdefault("active_feature_set_label", DEFAULT_FEATURE_SET)
    st.session_state.setdefault("active_predictors_manually_modified", False)

    configuration_state_missing = any(
        key not in st.session_state for key in CONFIGURATION_WIDGET_KEYS
    )
    if configuration_state_missing:
        values = (
            _active_widget_values(st.session_state["active_dashboard_config"])
            if st.session_state["model_has_run"]
            else WIDGET_DEFAULTS
        )
        for key, value in values.items():
            st.session_state[key] = value.copy() if isinstance(value, list) else value
    else:
        st.session_state.setdefault("predictors_manually_modified", False)

    if st.session_state["feature_set_selector"] not in FEATURE_SET_OPTIONS:
        st.session_state["feature_set_selector"] = DEFAULT_FEATURE_SET


def _mark_manual() -> None:
    st.session_state["predictors_manually_modified"] = True


def _set_category(key: str, values: tuple[str, ...]) -> None:
    st.session_state[key] = list(values)
    _mark_manual()


def _apply_feature_set() -> None:
    preset = FEATURE_SET_OPTIONS[st.session_state["feature_set_selector"]]
    current, previous, transfer, promoted = preset_components(preset)
    st.session_state["current_features"] = list(current)
    st.session_state["previous_features"] = [
        *previous,
        *(["Promoted"] if promoted else []),
    ]
    st.session_state["transfer_features"] = list(transfer)
    st.session_state["predictors_manually_modified"] = False


def _feature_selector(
    title: str,
    key: str,
    options: tuple[str, ...],
    defaults: tuple[str, ...],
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
            args=(key, defaults),
            width="stretch",
        )
        st.multiselect(
            "Predictors",
            options=options,
            key=key,
            label_visibility="collapsed",
            on_change=_mark_manual,
            persist_state="session",
        )


def _render_league_coverage() -> None:
    cards: list[str] = []
    for league_key, league in LEAGUES.items():
        logo = league_logo_path(league_key)
        if logo is None:
            logo_html = '<div class="league-logo-fallback">Logo unavailable</div>'
        else:
            logo_html = (
                f'<img src="{image_data_uri(logo)}" '
                f'alt="{escape(league.display_name)} competition logo">'
            )
        status_class = "league-ready" if league.operational else "league-roadmap"
        status = "Available" if league.operational else "Planned - validation pending"
        cards.append(
            f'<div class="league-card">{logo_html}'
            f'<strong>{escape(league.display_name)}</strong>'
            f'<span class="{status_class}">{escape(status)}</span></div>'
        )
    st.html(f'<div class="league-grid">{"".join(cards)}</div>')


def _render_dashboard_overview() -> None:
    st.html(
        """
        <section class="dashboard-overview">
          <p>
            Build and evaluate regularized regression models that forecast each club's
            final league points and expected finishing position. Choose the competition,
            forecast season, modeling method, and football predictors before running the model.
          </p>
          <div class="dashboard-overview-grid">
            <div><strong>1. Configure</strong><span>Select a league, season, model, and predictors.</span></div>
            <div><strong>2. Run</strong><span>Train the model with season-aware validation.</span></div>
            <div><strong>3. Explore</strong><span>Review league forecasts, clubs, comparisons, and diagnostics.</span></div>
          </div>
        </section>
        """
    )


def _open_league_forecast() -> None:
    st.session_state["active_page"] = "League Forecast"


def _build_configuration() -> DashboardConfig | None:
    try:
        previous = tuple(
            feature
            for feature in st.session_state["previous_features"]
            if feature != "Promoted"
        )
        training = TrainingConfig(
            league_key=st.session_state["league_key"],
            algorithm=st.session_state["algorithm"],
            current_window=st.session_state["current_window"],
            previous_window=st.session_state["previous_window"],
            current_features=tuple(st.session_state["current_features"]),
            previous_features=previous,
            transfer_features=tuple(st.session_state["transfer_features"]),
            include_promoted="Promoted" in st.session_state["previous_features"],
        )
        return DashboardConfig(
            training=training,
            evaluation_season=st.session_state["evaluation_season"],
        )
    except ValueError as exc:
        st.error(str(exc))
        return None


def _render_summary(
    configuration: DashboardConfig | None,
    is_active_configuration: bool,
) -> None:
    predictor_count = (
        len(configuration.training.model_features) if configuration is not None else 0
    )
    model_name = (
        configuration.training.algorithm
        if configuration is not None
        else st.session_state["algorithm"]
    )
    feature_set = (
        "Manually adjusted predictors"
        if st.session_state["predictors_manually_modified"]
        else st.session_state["feature_set_selector"]
    )
    rows = (
        ("Forecast target", "Final league points and predicted position"),
        ("Selected model", model_name),
        ("Feature set", feature_set),
        ("Selected predictors", str(predictor_count)),
        ("Evaluation", "Season-grouped validation + test seasons"),
    )
    rows_html = "".join(
        f'<div class="summary-row"><span>{escape(label)}</span>'
        f'<strong>{escape(value)}</strong></div>'
        for label, value in rows
    )
    if is_active_configuration:
        status = "Active results"
        status_class = "summary-ready"
    elif st.session_state["model_has_run"]:
        status = "Changes not run"
        status_class = "summary-pending"
    else:
        status = "Run required"
        status_class = "summary-pending"
    st.html(
        f'<div class="configuration-summary">{rows_html}'
        f'<div class="summary-status {status_class}">{status}</div></div>'
    )
    st.caption(
        "Running a valid model unlocks League Forecast, Team Explorer, Model Comparison, "
        "and Statistical Diagnostics."
    )


def render(feature_groups: dict[str, tuple[str, ...]]) -> None:
    initialize_state()
    page_header(
        "European Football Forecasting & Analytics",
        "Create data-driven end-of-season forecasts for Europe's major football leagues.",
        eyebrow="Name TBD",
    )
    _render_dashboard_overview()

    st.markdown("#### League coverage")
    _render_league_coverage()

    workspace, summary = st.columns([2, 1], gap="large")
    configuration: DashboardConfig | None = None
    with workspace:
        with st.container(border=True):
            st.markdown("### Model configuration")

            league_keys = list(LEAGUES)
            primary_columns = st.columns(3)
            primary_columns[0].selectbox(
                "Football league",
                league_keys,
                format_func=lambda key: (
                    LEAGUES[key].display_name
                    + (" - Available" if LEAGUES[key].operational else " - Planned")
                ),
                key="league_key",
                persist_state="session",
            )
            primary_columns[1].selectbox(
                "Forecast season",
                MODEL_SEASONS,
                format_func=season_label,
                key="evaluation_season",
                persist_state="session",
            )
            primary_columns[2].selectbox(
                "Regression algorithm", ALGORITHMS, key="algorithm", persist_state="session"
            )
            st.html(
                '<p class="configuration-defaults"><strong>Default modeling setup:</strong> '
                'Elastic Net regression with 10 current-season matches and '
                '10 previous-season matches.</p>'
            )

            selected_league = LEAGUES[st.session_state["league_key"]]
            if not selected_league.operational:
                st.info(selected_league.status)

            st.markdown("#### Match windows")
            window_columns = st.columns(2)
            window_columns[0].slider(
                "Current-season match window", 5, 20, key="current_window",
                persist_state="session",
            )
            window_columns[1].slider(
                "Previous-season match window", 5, 20, key="previous_window",
                persist_state="session",
            )

            st.markdown("#### Predictor configuration")
            st.html(
                '<p class="configuration-instructions">Apply a predefined predictor set, '
                'or directly edit any predictor group to create your own modeling configuration.</p>'
            )
            preset_columns = st.columns([3, 1], vertical_alignment="bottom")
            preset_columns[0].selectbox(
                "Feature set",
                tuple(FEATURE_SET_OPTIONS),
                key="feature_set_selector",
                persist_state="session",
            )
            preset_columns[1].button(
                "Apply",
                on_click=_apply_feature_set,
                width="stretch",
            )

            previous_options = tuple(
                dict.fromkeys((*feature_groups["previous"], "Promoted"))
            )
            previous_defaults = (*DEFAULT_PREVIOUS_FEATURES, "Promoted")
            _feature_selector(
                "Current-season performance",
                "current_features",
                feature_groups["current"],
                DEFAULT_CURRENT_FEATURES,
            )
            _feature_selector(
                "Previous-season performance",
                "previous_features",
                previous_options,
                previous_defaults,
            )
            _feature_selector(
                "Summer transfer activity",
                "transfer_features",
                feature_groups["transfer"],
                DEFAULT_TRANSFER_FEATURES,
            )

            selected_features = (
                list(st.session_state["current_features"])
                + list(st.session_state["previous_features"])
                + list(st.session_state["transfer_features"])
            )
            for warning in redundancy_warnings(selected_features):
                st.warning(warning)

            configuration = _build_configuration()

    with summary:
        with st.container(border=True):
            is_active_configuration = bool(
                st.session_state["model_has_run"]
                and configuration is not None
                and configuration == st.session_state["active_dashboard_config"]
            )
            st.markdown("### Configuration summary")
            _render_summary(configuration, is_active_configuration)
            if st.button(
                "Run Model",
                type="secondary" if is_active_configuration else "primary",
                disabled=(
                    configuration is None
                    or not selected_league.operational
                    or is_active_configuration
                ),
                width="stretch",
                key="run_model_action",
            ):
                st.session_state["active_dashboard_config"] = configuration
                st.session_state["active_feature_set_label"] = st.session_state[
                    "feature_set_selector"
                ]
                st.session_state["active_predictors_manually_modified"] = (
                    st.session_state["predictors_manually_modified"]
                )
                st.session_state["model_has_run"] = True
                st.rerun()
            if is_active_configuration:
                st.button(
                    "View League Forecast \u2192",
                    type="primary",
                    width="stretch",
                    key="view_league_forecast",
                    on_click=_open_league_forecast,
                )
