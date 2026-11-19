"""League Forecast page."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from soccer_models.config import DashboardConfig, LEAGUES, season_label
from soccer_models.training import ModelResult

from soccer_app.components import configuration_chips, metric_cards, page_header
from soccer_app.config import COLORS
from soccer_app.styles import style_figure


def render(
    config: DashboardConfig,
    result: ModelResult,
    match_counts: pd.DataFrame,
) -> None:
    league = LEAGUES[config.training.league_key]
    page_header(
        "League Forecast",
        "Interactive end-of-season points forecasts from the active regularized regression model.",
    )
    configuration_chips(config)

    season = config.evaluation_season
    predictions = result.predictions.loc[result.predictions["Season"].eq(season)].copy()
    metrics = result.season_metrics.loc[result.season_metrics["Season"].eq(season)].iloc[0]
    season_counts = match_counts.loc[match_counts["Season"].eq(season)]
    total_matches = int(season_counts["Total_Matches"].median())
    observed_matches = config.training.current_window
    remaining_matches = max(total_matches - observed_matches, 0)

    st.markdown(f"### {league.display_name} · {season_label(season)}")
    metric_cards(
        [
            ("Observed matches", str(observed_matches), "Information cutoff per club"),
            ("Remaining matches", str(remaining_matches), "Typical scheduled matches per club"),
            ("Season MSE", f"{metrics['MSE']:.2f}", "Mean squared final-points error"),
            ("Season MAE", f"{metrics['MAE']:.2f}", "Mean absolute final-points error"),
            ("Season RMSE", f"{metrics['RMSE']:.2f}", "Root mean squared final-points error"),
        ]
    )
    st.write("")
    metric_cards(
        [
            ("Within 5 points", f"{metrics['Within_5_Pct']:.0f}%", None),
            ("Within 10 points", f"{metrics['Within_10_Pct']:.0f}%", None),
            ("Algorithm", config.training.algorithm, None),
            ("Predictors", str(len(config.training.model_features)), None),
        ]
    )

    st.markdown("### Forecast table")
    sort_label = st.selectbox(
        "Sort table by",
        ["Predicted standings", "Actual standings", "Absolute prediction error"],
    )
    if sort_label == "Predicted standings":
        predictions = predictions.sort_values("Predicted_Position")
    elif sort_label == "Actual standings":
        predictions = predictions.sort_values("Actual_Position")
    else:
        predictions = predictions.sort_values("Absolute_Error", ascending=False)

    table = predictions[
        [
            "Predicted_Position",
            "Team",
            "Curr_Points",
            "Predicted_Remaining_Points",
            "Predicted_Final_Points",
            "EOS_Total_Points",
            "Actual_Position",
            "Prediction_Error",
            "Position_Difference",
        ]
    ].rename(
        columns={
            "Predicted_Position": "Pred. Pos.",
            "Curr_Points": "Points at Cutoff",
            "Predicted_Remaining_Points": "Pred. Remaining",
            "Predicted_Final_Points": "Pred. Final",
            "EOS_Total_Points": "Actual Final",
            "Actual_Position": "Actual Pos.",
            "Prediction_Error": "Points Error",
            "Position_Difference": "Position Error",
        }
    )
    st.dataframe(
        table.style.format(
            {
                "Pred. Remaining": "{:.1f}",
                "Pred. Final": "{:.1f}",
                "Points Error": "{:+.1f}",
                "Position Error": "{:+d}",
            }
        ),
        hide_index=True,
        width="stretch",
        height=760,
    )
    st.caption(
        "Club crests are not bundled because no verified reusable crest asset set is "
        "currently included. Actual and predicted positions use points ordering with "
        "club name as a deterministic tie-break; official tie-break rules are not modeled."
    )

    st.markdown("### Forecast accuracy")
    left, right = st.columns(2)
    minimum = min(
        predictions["EOS_Total_Points"].min(),
        predictions["Predicted_Final_Points"].min(),
    ) - 3
    maximum = max(
        predictions["EOS_Total_Points"].max(),
        predictions["Predicted_Final_Points"].max(),
    ) + 3
    scatter = px.scatter(
        predictions,
        x="EOS_Total_Points",
        y="Predicted_Final_Points",
        color="Promoted",
        hover_name="Team",
        hover_data={"Promoted": False, "Prediction_Error": ":.2f"},
        labels={
            "EOS_Total_Points": "Actual final points",
            "Predicted_Final_Points": "Predicted final points",
        },
        color_discrete_map={0: COLORS["blue"], 1: COLORS["green"]},
        title="Actual vs. predicted final points",
    )
    scatter.add_trace(
        go.Scatter(
            x=[minimum, maximum],
            y=[minimum, maximum],
            mode="lines",
            name="Perfect prediction",
            line={"dash": "dash", "color": "white"},
        )
    )
    scatter.update_xaxes(range=[minimum, maximum])
    scatter.update_yaxes(range=[minimum, maximum])
    left.plotly_chart(style_figure(scatter, 520), width="stretch")

    bar_data = predictions.sort_values("EOS_Total_Points")
    grouped = go.Figure()
    grouped.add_bar(
        y=bar_data["Team"],
        x=bar_data["EOS_Total_Points"],
        name="Actual",
        orientation="h",
        marker_color=COLORS["blue"],
    )
    grouped.add_bar(
        y=bar_data["Team"],
        x=bar_data["Predicted_Final_Points"],
        name="Predicted",
        orientation="h",
        marker_color=COLORS["green"],
    )
    grouped.update_layout(
        title="Club final-points comparison",
        barmode="group",
        xaxis_title="Final points",
        yaxis_title=None,
    )
    right.plotly_chart(style_figure(grouped, 620), width="stretch")

    left, right = st.columns(2)
    errors = predictions.sort_values("Prediction_Error")
    error_chart = go.Figure(
        go.Bar(
            x=errors["Prediction_Error"],
            y=errors["Team"],
            orientation="h",
            marker_color=np.where(
                errors["Prediction_Error"].ge(0), COLORS["green"], COLORS["red"]
            ),
            hovertemplate="%{y}<br>Error: %{x:+.2f} points<extra></extra>",
        )
    )
    error_chart.add_vline(x=0, line_color="white")
    error_chart.update_layout(
        title="Overprediction and underprediction",
        xaxis_title="Predicted - actual final points",
        yaxis_title=None,
    )
    left.plotly_chart(style_figure(error_chart, 620), width="stretch")

    histogram = px.histogram(
        predictions,
        x="Absolute_Error",
        nbins=10,
        hover_data=["Team"],
        labels={"Absolute_Error": "Absolute final-points error"},
        title="Distribution of absolute errors",
        color_discrete_sequence=[COLORS["blue"]],
    )
    histogram.add_vline(x=5, line_dash="dash", line_color=COLORS["green"])
    histogram.add_vline(x=10, line_dash="dash", line_color=COLORS["red"])
    right.plotly_chart(style_figure(histogram, 450), width="stretch")
