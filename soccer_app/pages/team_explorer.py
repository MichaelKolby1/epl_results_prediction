"""Team Explorer page."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from soccer_models.config import ALGORITHMS, DashboardConfig
from soccer_models.data import eligible_feature_groups
from soccer_models.training import ModelResult, feature_contributions

from soccer_app.components import configuration_chips, metric_cards, page_header
from soccer_app.config import COLORS
from soccer_app.services import get_model_result
from soccer_app.styles import style_figure


def _feature_table(row: pd.Series, features: tuple[str, ...]) -> pd.DataFrame:
    available = [feature for feature in features if feature in row.index]
    return pd.DataFrame(
        {"Predictor": available, "Value": [row[feature] for feature in available]}
    )


def render(config: DashboardConfig, result: ModelResult, data: pd.DataFrame) -> None:
    page_header(
        "Team Explorer",
        "Inspect club forecasts, historical test performance, model agreement, and feature contributions.",
    )
    configuration_chips(config)
    season = config.evaluation_season
    season_predictions = result.predictions.loc[
        result.predictions["Season"].eq(season)
    ].copy()
    club = st.selectbox("Select a club", sorted(season_predictions["Team"].unique()))
    prediction = season_predictions.loc[season_predictions["Team"].eq(club)].iloc[0]
    observation = data.loc[
        data["Season"].eq(season) & data["Team"].eq(club)
    ].iloc[0]

    initials = "".join(word[0] for word in club.split()[:2]).upper()
    header_left, header_right = st.columns([1, 8])
    header_left.markdown(
        f'<div class="club-badge">{initials}</div>', unsafe_allow_html=True
    )
    header_right.markdown(f"## {club}")
    header_right.caption(
        "No licensed crest asset is bundled; the generated badge is used as a neutral placeholder."
    )

    metric_cards(
        [
            ("Predicted final", f"{prediction['Predicted_Final_Points']:.1f}", None),
            ("Actual final", f"{prediction['EOS_Total_Points']:.0f}", None),
            ("Points error", f"{prediction['Prediction_Error']:+.1f}", None),
            ("Predicted position", f"{prediction['Predicted_Position']:.0f}", None),
            ("Actual position", f"{prediction['Actual_Position']:.0f}", None),
            ("Promotion status", "Promoted" if prediction["Promoted"] else "Returning", None),
        ]
    )

    historical = result.predictions.loc[result.predictions["Team"].eq(club)].sort_values(
        "Season"
    )
    left, right = st.columns(2)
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
        title="Historical test forecasts",
        xaxis_title="Test season",
        yaxis_title="Final points",
    )
    left.plotly_chart(style_figure(history_chart, 430), width="stretch")

    error_history = px.bar(
        historical,
        x="Season_Label",
        y="Prediction_Error",
        color="Prediction_Error",
        color_continuous_scale=[COLORS["red"], COLORS["blue"], COLORS["green"]],
        color_continuous_midpoint=0,
        labels={"Season_Label": "Test season", "Prediction_Error": "Points error"},
        title="Historical prediction errors",
    )
    error_history.add_hline(y=0, line_color="white")
    right.plotly_chart(style_figure(error_history, 430), width="stretch")
    st.caption(
        "These are reserved test-season forecasts from a model fitted only on the fixed "
        "development seasons; historical training predictions are not shown as independent forecasts."
    )

    st.markdown("### Algorithm comparison")
    comparison_rows = []
    with st.spinner("Loading cached algorithm comparisons…"):
        for algorithm in ALGORITHMS:
            algorithm_result = get_model_result(config.training.with_algorithm(algorithm))
            row = algorithm_result.predictions.loc[
                algorithm_result.predictions["Season"].eq(season)
                & algorithm_result.predictions["Team"].eq(club)
            ].iloc[0]
            comparison_rows.append(
                {
                    "Algorithm": algorithm,
                    "Predicted_Final_Points": row["Predicted_Final_Points"],
                    "Actual_Final_Points": row["EOS_Total_Points"],
                    "Prediction_Error": row["Prediction_Error"],
                }
            )
    algorithm_comparison = pd.DataFrame(comparison_rows)
    algorithm_chart = px.bar(
        algorithm_comparison,
        x="Algorithm",
        y="Predicted_Final_Points",
        color="Algorithm",
        text_auto=".1f",
        title=f"{club} forecast by regularization method",
        color_discrete_sequence=[COLORS["green"], COLORS["blue"], COLORS["amber"]],
    )
    algorithm_chart.add_hline(
        y=float(prediction["EOS_Total_Points"]),
        line_dash="dash",
        line_color="white",
        annotation_text="Actual final points",
    )
    st.plotly_chart(style_figure(algorithm_chart, 430), width="stretch")

    st.markdown("### Feature contributions")
    contributions, intercept = feature_contributions(result, observation)
    contribution_chart = go.Figure(
        go.Bar(
            x=contributions["Contribution"],
            y=contributions["Feature"],
            orientation="h",
            marker_color=np.where(
                contributions["Contribution"].ge(0), COLORS["green"], COLORS["red"]
            ),
            customdata=contributions[["Raw_Value", "Standardized_Value", "Coefficient"]],
            hovertemplate=(
                "%{y}<br>Contribution: %{x:+.2f} remaining points"
                "<br>Raw value: %{customdata[0]:.3f}"
                "<br>Standardized: %{customdata[1]:.3f}"
                "<br>Coefficient: %{customdata[2]:.3f}<extra></extra>"
            ),
        )
    )
    contribution_chart.add_vline(x=0, line_color="white")
    contribution_chart.update_layout(
        title="Contribution to predicted remaining-season points",
        xaxis_title="Points contribution",
        yaxis_title=None,
        height=max(520, 28 * len(contributions)),
    )
    st.plotly_chart(style_figure(contribution_chart), width="stretch")
    st.markdown(
        f'<div class="method-note">Points already earned: <strong>{prediction["Curr_Points"]:.0f}</strong> · '
        f'Model intercept: <strong>{intercept:.2f}</strong> remaining points · '
        f'Contributions + intercept: <strong>{prediction["Predicted_Remaining_Points"]:.2f}</strong></div>',
        unsafe_allow_html=True,
    )

    st.markdown("### Club inputs at the forecast cutoff")
    groups = eligible_feature_groups(data)
    current_tab, previous_tab, transfer_tab = st.tabs(
        ["Current season", "Previous season", "Summer transfers"]
    )
    current_tab.dataframe(
        _feature_table(observation, groups["current"]),
        hide_index=True,
        width="stretch",
    )
    previous_tab.dataframe(
        _feature_table(observation, groups["previous"]),
        hide_index=True,
        width="stretch",
    )
    transfer_tab.dataframe(
        _feature_table(observation, groups["transfer"]),
        hide_index=True,
        width="stretch",
    )
