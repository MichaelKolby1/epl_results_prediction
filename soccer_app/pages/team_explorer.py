"""Team Explorer page."""

from __future__ import annotations

from html import escape

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from soccer_models.config import (
    DEVELOPMENT_SEASONS,
    TEST_SEASONS,
    DashboardConfig,
    season_label,
)
from soccer_models.data import eligible_feature_groups
from soccer_models.training import ModelResult, feature_contributions

from soccer_app.assets import (
    club_crest_path,
    image_data_uri,
)
from soccer_app.components import (
    configuration_chips,
    evaluation_set_label,
    metric_cards,
    page_header,
)
from soccer_app.config import COLORS
from soccer_app.styles import PLOTLY_CONFIG, style_figure


FEATURE_LABELS = {
    "Curr_Points": "Points after current-season cutoff",
    "Curr_Avg_Win_Percentage": "Current win rate",
    "Curr_Avg_Draw_Percentage": "Current draw rate",
    "Curr_Avg_Goals": "Current goals per match",
    "Curr_Avg_xG": "Current expected goals per match",
    "Prev_Total_Points": "Previous final points",
    "Prev_Points": "Previous-window points",
    "Prev_Avg_Goals": "Previous goals per match",
    "Prev_Avg_xG": "Previous expected goals per match",
    "Prev_Avg_SOT": "Previous shots on target per match",
    "Fee_Spending": "Summer fee spending",
    "Fee_Earnings": "Summer fee earnings",
    "Net_Spending": "Summer net spending",
    "Permanent_In_Count": "Permanent arrivals",
    "Permanent_Out_Count": "Permanent departures",
    "Loan_In_Count": "Loan arrivals",
}

EASY_FEATURES = {
    "current": (
        "Curr_Points",
        "Curr_Avg_Win_Percentage",
        "Curr_Avg_Draw_Percentage",
        "Curr_Avg_Goals",
        "Curr_Avg_xG",
    ),
    "previous": (
        "Prev_Total_Points",
        "Prev_Points",
        "Prev_Avg_Goals",
        "Prev_Avg_xG",
        "Prev_Avg_SOT",
    ),
    "transfer": (
        "Fee_Spending",
        "Fee_Earnings",
        "Net_Spending",
        "Permanent_In_Count",
        "Permanent_Out_Count",
        "Loan_In_Count",
    ),
}


def _format_feature_value(feature: str, value: float) -> str:
    if "Percentage" in feature:
        return f"{100 * value:.1f}%"
    if feature in {"Fee_Spending", "Fee_Earnings", "Net_Spending"}:
        return f"{value / 1_000_000:.1f}m"
    if feature.endswith("Count"):
        return f"{value:.0f}"
    return f"{value:.2f}" if not float(value).is_integer() else f"{value:.0f}"


def _input_card(
    title: str,
    observation: pd.Series,
    selected_features: tuple[str, ...],
    easy_features: tuple[str, ...],
) -> str:
    chosen = [feature for feature in easy_features if feature in selected_features]
    chosen.extend(feature for feature in selected_features if feature not in chosen)
    chosen = chosen[:5]
    if not chosen:
        chosen = list(selected_features[:5])
    lines = "".join(
        f'<div class="input-line"><span>{escape(FEATURE_LABELS.get(feature, feature.replace("_", " ")))}</span>'
        f"<strong>{_format_feature_value(feature, float(observation[feature]))}</strong></div>"
        for feature in chosen
        if feature in observation.index
    )
    if not lines:
        lines = '<div class="input-line"><span>No predictors selected in this category</span></div>'
    return f'<div class="input-card"><h4>{escape(title)}</h4>{lines}</div>'


def render(config: DashboardConfig, result: ModelResult, data: pd.DataFrame) -> None:
    page_header(
        "Team Explorer",
        "Evaluate one club's forecast, season inputs, and performance across the full modeling sample.",
    )

    available_seasons = sorted(result.all_predictions["Season"].unique())
    selector_left, selector_right = st.columns(2)
    season = selector_right.selectbox(
        "Performance Season",
        available_seasons,
        index=available_seasons.index(config.evaluation_season),
        format_func=season_label,
        key="team_explorer_season",
    )
    season_predictions = result.all_predictions.loc[
        result.all_predictions["Season"].eq(season)
    ].copy()
    club = selector_left.selectbox("Club", sorted(season_predictions["Team"].unique()))
    display_config = DashboardConfig(training=config.training, evaluation_season=season)
    configuration_chips(display_config)
    prediction = season_predictions.loc[season_predictions["Team"].eq(club)].iloc[0]
    observation = data.loc[data["Season"].eq(season) & data["Team"].eq(club)].iloc[0]

    crest = club_crest_path(club, config.training.league_key)
    crest_uri = image_data_uri(crest) if crest is not None else ""
    primary_crest = (
        f'<img class="team-club-crest" src="{crest_uri}" '
        f'alt="{escape(club)} crest">'
        if crest is not None
        else ""
    )
    evaluation_label = escape(evaluation_set_label(str(prediction["Evaluation_Set"])))
    st.html(
        f'<section class="team-club-header">'
        f'<div class="team-club-crest-frame">{primary_crest}</div>'
        f'<div class="team-club-copy">'
        f'<span class="team-club-eyebrow">Club Results</span>'
        f"<h2>{escape(club)}</h2>"
        f'<div class="team-result-subheader">'
        f"<span>{season_label(season)} Performance Results</span>"
        f'<i aria-hidden="true"></i>'
        f"<span>{evaluation_label} Prediction</span>"
        f"</div></div></section>"
    )

    metric_cards(
        [
            (
                "Predicted final points",
                f"{prediction['Predicted_Final_Points']:.1f}",
                None,
            ),
            ("Actual final points", f"{prediction['EOS_Total_Points']:.0f}", None),
            ("Predicted position", f"{prediction['Predicted_Position']:.0f}", None),
            ("Actual position", f"{prediction['Actual_Position']:.0f}", None),
        ]
    )

    historical = result.all_predictions.loc[
        result.all_predictions["Team"].eq(club)
    ].sort_values("Season")
    history_chart = go.Figure()
    history_chart.add_scatter(
        x=historical["Season_Label"],
        y=historical["EOS_Total_Points"],
        mode="lines+markers",
        name="Actual",
        line={"color": COLORS["blue"]},
    )
    history_chart.add_scatter(
        x=historical["Season_Label"],
        y=historical["Predicted_Final_Points"],
        mode="lines+markers",
        name="Predicted",
        line={"color": COLORS["green"], "dash": "dash"},
    )
    history_chart.update_layout(
        title=f"{club}: Predicted vs. Actual Points Across Sample Seasons",
        xaxis_title="Season",
        yaxis_title="Final points",
    )
    development_count = int(historical["Season"].isin(DEVELOPMENT_SEASONS).sum())
    test_count = int(historical["Season"].isin(TEST_SEASONS).sum())
    if development_count and test_count:
        history_chart.add_vline(
            x=development_count - 0.5,
            line_dash="dot",
            line_width=2,
            line_color=COLORS["muted"],
        )
        history_note = (
            f"The plot includes every sample season in which {club} appears. The dotted "
            "divider separates leave-one-season-out development predictions on the left "
            "(2016/17–2022/23) from reserved test forecasts on the right "
            "(2023/24–2025/26). Development predictions were generated out of fold for "
            "validation; only the final three seasons constitute "
            "the reserved test period."
        )
    elif test_count:
        history_note = (
            f"The plot includes every sample season in which {club} appears. All available "
            "observations for this club fall within the reserved test period "
            "(2023/24–2025/26)."
        )
    else:
        history_note = (
            f"The plot includes every sample season in which {club} appears. These are "
            "out-of-fold development predictions from 2016/17–2022/23; they are not "
            "reserved test forecasts."
        )
    st.plotly_chart(
        style_figure(history_chart, 490), width="stretch", config=PLOTLY_CONFIG
    )
    st.caption(history_note)

    st.markdown(f"### Model Inputs for {club} in {season_label(season)}")
    st.caption(
        "These summaries describe the selected team's inputs for the particular season shown above."
    )
    groups = eligible_feature_groups(data)
    selected_groups = {
        "current": tuple(
            feature for feature in groups["current"] if feature in result.features
        ),
        "previous": tuple(
            feature for feature in groups["previous"] if feature in result.features
        ),
        "transfer": tuple(
            feature for feature in groups["transfer"] if feature in result.features
        ),
    }
    input_columns = st.columns(3)
    input_columns[0].markdown(
        _input_card(
            "Current Season",
            observation,
            selected_groups["current"],
            EASY_FEATURES["current"],
        ),
        unsafe_allow_html=True,
    )
    input_columns[1].markdown(
        _input_card(
            "Previous Season",
            observation,
            selected_groups["previous"],
            EASY_FEATURES["previous"],
        ),
        unsafe_allow_html=True,
    )
    input_columns[2].markdown(
        _input_card(
            "Summer Transfers",
            observation,
            selected_groups["transfer"],
            EASY_FEATURES["transfer"],
        ),
        unsafe_allow_html=True,
    )

    st.markdown("### Predictor Contributions")
    contributions, _ = feature_contributions(result, observation)
    contribution_chart = go.Figure(
        go.Bar(
            x=contributions["Contribution"],
            y=contributions["Feature"],
            orientation="h",
            marker_color=np.where(
                contributions["Contribution"].ge(0), COLORS["green"], COLORS["red"]
            ),
            customdata=contributions[
                ["Raw_Value", "Standardized_Value", "Coefficient"]
            ],
            hovertemplate=(
                "%{y}<br>Contribution: %{x:+.2f} remaining points"
                "<br>Raw value: %{customdata[0]:.3f}"
                "<br>Standardized: %{customdata[1]:.3f}"
                "<br>Coefficient: %{customdata[2]:.3f}<extra></extra>"
            ),
        )
    )
    contribution_chart.add_vline(x=0, line_color=COLORS["muted"])
    contribution_chart.update_layout(
        title="Contribution to Predicted Remaining-Season Points",
        xaxis_title="Points contribution",
        yaxis_title=None,
        height=max(470, 28 * len(contributions)),
    )
    st.plotly_chart(
        style_figure(contribution_chart), width="stretch", config=PLOTLY_CONFIG
    )
