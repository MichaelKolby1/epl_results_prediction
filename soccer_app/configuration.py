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

from .assets import generated_asset_path, image_data_uri, league_logo_path
from .components import page_header
from .config import APP_CODENAME


DEFAULT_FEATURE_SET = "Default predictor set"
FEATURE_SET_OPTIONS = {
    DEFAULT_FEATURE_SET: "Experiment C",
    "Current season only": "Experiment A",
    "Current + previous season": "Experiment B",
    "Current + previous + transfer": "Experiment C",
}

EXCLUDED_TRANSFER_FEATURES = {
    "Missing_In_Fees_Count",
    "Missing_Out_Fees_Count",
}

PREDICTOR_LABELS = {
    "Avg_Win_Percentage": "Average forecast win probability",
    "Avg_Draw_Percentage": "Average forecast draw probability",
    "Avg_Loss_Percentage": "Average forecast loss probability",
    "Avg_Goals": "Goals per match",
    "Avg_Shots": "Shots per match",
    "Avg_SOT": "Shots on target per match",
    "Avg_Opp_Goals": "Opponent goals per match",
    "Avg_Opp_Shots": "Opponent shots per match",
    "Avg_Opp_SOT": "Opponent shots on target per match",
    "Avg_xG": "Expected goals per match",
    "Avg_xGA": "Expected goals against per match",
    "Avg_npxG": "Non-penalty expected goals per match",
    "Avg_npxGA": "Non-penalty expected goals against per match",
    "Avg_Deep": "Deep completions per match",
    "Avg_Deep_Allowed": "Deep completions allowed per match",
    "Expected_Points": "Expected points across the match window",
    "Points": "Points earned across the match window",
    "Total_Points": "Previous season final points",
    "Promoted": "Promoted-club indicator",
    "Fee_Spending": "Summer transfer-fee spending",
    "Fee_Earnings": "Summer transfer-fee earnings",
    "Net_Spending": "Summer net transfer spending",
    "Permanent_In_Count": "Permanent arrivals",
    "Permanent_Out_Count": "Permanent departures",
    "Loan_In_Count": "Loan arrivals",
    "Loan_Out_Count": "Loan departures",
    "Average_Age_In": "Average age of incoming players",
}

PREDICTOR_DEFINITIONS = {
    "Avg_Win_Percentage": "Mean Understat pre-match probability of a win.",
    "Avg_Draw_Percentage": "Mean Understat pre-match probability of a draw.",
    "Avg_Loss_Percentage": "Mean Understat pre-match probability of a loss.",
    "Avg_Goals": "Average goals scored.",
    "Avg_Shots": "Average shots attempted.",
    "Avg_SOT": "Average shots on target.",
    "Avg_Opp_Goals": "Average goals conceded.",
    "Avg_Opp_Shots": "Average shots attempted by opponents.",
    "Avg_Opp_SOT": "Average opponent shots on target.",
    "Avg_xG": "Average expected goals generated from shot quality.",
    "Avg_xGA": "Average expected goals conceded from opponent shot quality.",
    "Avg_npxG": "Average expected goals excluding penalties.",
    "Avg_npxGA": "Average expected goals against excluding penalties.",
    "Avg_Deep": "Average completed passes within roughly 20 yards of the opponent goal.",
    "Avg_Deep_Allowed": "Average deep completions conceded to opponents.",
    "Expected_Points": "Sum of Understat expected points over the selected matches.",
    "Points": "Actual league points earned over the selected matches.",
    "Total_Points": "Actual final league points in the preceding season.",
    "Promoted": "One when the club entered from the lower division; otherwise zero.",
    "Fee_Spending": "Reported fees paid for incoming summer transfers.",
    "Fee_Earnings": "Reported fees received for outgoing summer transfers.",
    "Net_Spending": "Incoming fees paid minus outgoing fees received.",
    "Permanent_In_Count": "Number of non-loan summer arrivals.",
    "Permanent_Out_Count": "Number of non-loan summer departures.",
    "Loan_In_Count": "Number of incoming summer loans.",
    "Loan_Out_Count": "Number of outgoing summer loans.",
    "Average_Age_In": "Mean age of incoming summer players.",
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


def _predictor_base_name(feature: str) -> str:
    for prefix in ("Curr_", "Prev_"):
        if feature.startswith(prefix):
            return feature.removeprefix(prefix)
    return feature


def _predictor_label(feature: str) -> str:
    base_name = _predictor_base_name(feature)
    label = PREDICTOR_LABELS.get(base_name, feature.replace("_", " "))
    if feature.startswith("Curr_"):
        return f"Current: {label}"
    if feature.startswith("Prev_") and feature != "Prev_Total_Points":
        return f"Previous: {label}"
    return label


def _predictor_definition(feature: str) -> str:
    return PREDICTOR_DEFINITIONS.get(
        _predictor_base_name(feature),
        "Model input derived from the selected data source.",
    )


def _available_transfer_features(features: tuple[str, ...]) -> tuple[str, ...]:
    """Remove retired options from cached feature lists and existing sessions."""
    return tuple(
        feature for feature in features if feature not in EXCLUDED_TRANSFER_FEATURES
    )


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
        with st.popover("View Predictor Definitions"):
            for option in options:
                st.markdown(
                    f"**{_predictor_label(option)}**  \n"
                    f"{_predictor_definition(option)}"
                )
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
            format_func=_predictor_label,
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
        status = (
            "Available" if league.operational else "External match data unavailable"
        )
        cards.append(
            f'<div class="league-card">{logo_html}'
            f"<strong>{escape(league.display_name)}</strong>"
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
            performance season, regression algorithm, and football predictors before running the model.
          </p>
          <div class="dashboard-overview-grid">
            <div><strong>1. Configure</strong><span>Select a league, performance season, algorithm, and predictors.</span></div>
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
    league_operational: bool,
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
        ("Regression algorithm", model_name),
        ("Predictor set", feature_set),
        ("Selected predictors", str(predictor_count)),
        (
            "Match windows",
            (
                f"{configuration.training.current_window} current / "
                f"{configuration.training.previous_window} previous"
                if configuration is not None
                else "10 current / 10 previous"
            ),
        ),
        ("Evaluation design", "Season-grouped validation + test seasons"),
    )
    rows_html = "".join(
        f'<div class="summary-row"><span>{escape(label)}</span>'
        f"<strong>{escape(value)}</strong></div>"
        for label, value in rows
    )
    if not league_operational:
        status = "External data source unavailable"
        status_class = "summary-pending"
    elif is_active_configuration:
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
    if league_operational:
        st.caption(
            "Running a valid model unlocks League Forecast, Team Explorer, Model "
            "Comparison, and Statistical Diagnostics."
        )
    else:
        st.caption(
            "Configuration is available for review, but training is paused until the "
            "external historical match data can be collected and validated."
        )


def render(feature_groups: dict[str, tuple[str, ...]]) -> None:
    initialize_state()
    configuration_art = generated_asset_path("model_configuration_stadium.webp")
    if configuration_art is not None:
        st.html(
            f'<section class="configuration-title-hero" '
            f"style=\"--configuration-art: url('{image_data_uri(configuration_art)}')\" "
            f'role="img" aria-label="Floodlit football stadium at night">'
            f"<div><span>{escape(APP_CODENAME)}</span>"
            f"<h1>European Football Forecasting &amp; Analytics</h1>"
            f"<p>Create data-driven end-of-season forecasts for Europe's major football (soccer) leagues.</p>"
            f"</div></section>"
        )
    else:
        page_header(
            "European Football Forecasting & Analytics",
            "Create data-driven end-of-season forecasts for Europe's major football (soccer) leagues.",
            eyebrow=APP_CODENAME,
        )
    _render_dashboard_overview()

    st.markdown("#### League Coverage")
    _render_league_coverage()

    workspace, summary = st.columns([2, 1], gap="large")
    configuration: DashboardConfig | None = None
    with workspace:
        with st.container(border=True):
            st.markdown("### Model Configuration")
            st.html(
                '<div class="configuration-guide">'
                "<strong>How to Configure and Run a Model</strong>"
                "<ol>"
                "<li>Choose the league, performance season, and regression algorithm.</li>"
                "<li>Adjust the current- and previous-season match windows if desired.</li>"
                "<li>Apply a predictor set, or add and remove individual predictors below.</li>"
                "<li>Review the summary, then select <b>Run Model</b>.</li>"
                "</ol></div>"
            )
            st.html(
                '<p class="configuration-defaults"><strong>Default Modeling Setup:</strong> '
                "Premier League forecast using Elastic Net regression, the default predictor "
                "set, the first 10 matches of the performance season, and the final 10 matches "
                "of the previous season.</p>"
            )

            league_keys = list(LEAGUES)
            primary_columns = st.columns(3)
            primary_columns[0].selectbox(
                "Football League",
                league_keys,
                format_func=lambda key: (
                    LEAGUES[key].display_name
                    + (
                        " - Available"
                        if LEAGUES[key].operational
                        else " - Temporarily unavailable"
                    )
                ),
                key="league_key",
                persist_state="session",
            )
            primary_columns[1].selectbox(
                "Performance Season",
                MODEL_SEASONS,
                format_func=season_label,
                key="evaluation_season",
                persist_state="session",
            )
            primary_columns[2].selectbox(
                "Regression Algorithm",
                ALGORITHMS,
                key="algorithm",
                persist_state="session",
            )

            selected_league = LEAGUES[st.session_state["league_key"]]
            if not selected_league.operational:
                st.warning(
                    f"**External match data is unavailable for "
                    f"{selected_league.display_name}.** "
                    f"{selected_league.status} Premier League forecasting remains "
                    "available from the verified local data snapshot."
                )

            st.markdown("#### Match Windows")
            st.caption(
                "Each match-window value determines how many matches are used to form "
                "that season's predictors."
            )
            window_columns = st.columns(2)
            window_columns[0].slider(
                "Current-Season Window (Matches)",
                5,
                20,
                key="current_window",
                persist_state="session",
            )
            window_columns[1].slider(
                "Previous-Season Window (Matches)",
                5,
                20,
                key="previous_window",
                persist_state="session",
            )

            st.markdown("#### Predictor Configuration")
            st.html(
                '<p class="configuration-instructions">Select a predefined predictor set and '
                "choose <strong>Apply</strong>, or directly add and remove predictors below.</p>"
            )
            preset_columns = st.columns([3, 1], vertical_alignment="bottom")
            preset_columns[0].selectbox(
                "Predictor Set",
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
            transfer_options = _available_transfer_features(feature_groups["transfer"])
            st.session_state["transfer_features"] = [
                feature
                for feature in st.session_state["transfer_features"]
                if feature in transfer_options
            ]
            _feature_selector(
                "Current-Season Performance",
                "current_features",
                feature_groups["current"],
                DEFAULT_CURRENT_FEATURES,
            )
            _feature_selector(
                "Previous-Season Performance",
                "previous_features",
                previous_options,
                previous_defaults,
            )
            _feature_selector(
                "Summer Transfer Activity",
                "transfer_features",
                transfer_options,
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
            st.markdown("### Configuration Summary")
            _render_summary(
                configuration,
                is_active_configuration,
                selected_league.operational,
            )
            run_button_label = (
                "Run Model"
                if selected_league.operational
                else "Cannot run - external match data unavailable"
            )
            if st.button(
                run_button_label,
                type="secondary" if is_active_configuration else "primary",
                disabled=(
                    configuration is None
                    or not selected_league.operational
                    or is_active_configuration
                ),
                width="stretch",
                key="run_model_action",
                help=(None if selected_league.operational else selected_league.status),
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
