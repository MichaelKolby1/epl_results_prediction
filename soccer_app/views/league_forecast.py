"""League Forecast page."""

from __future__ import annotations

from html import escape

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from soccer_models.config import DashboardConfig, LEAGUES, season_label
from soccer_models.training import ModelResult

from soccer_app.assets import club_crest_path, image_data_uri, league_logo_path
from soccer_app.components import (
    configuration_chips,
    evaluation_set_label,
    metric_cards,
    page_header,
)
from soccer_app.config import COLORS
from soccer_app.styles import PLOTLY_CONFIG, style_figure


def _league_hero(league_key: str, league_name: str, season: int) -> None:
    logo = league_logo_path(league_key)
    logo_html = (
        f'<img src="{image_data_uri(logo)}" alt="{escape(league_name)} logo">'
        if logo is not None
        else ""
    )
    st.html(
        f'<div class="league-hero">{logo_html}'
        f"<div><h2>{escape(league_name)}</h2><p>{season_label(season)} Performance Forecast</p></div>"
        "</div>"
    )


def _forecast_table(
    predictions,
    observed_matches: int,
    league_key: str,
) -> None:
    header = (
        "<thead><tr>"
        "<th>Rank</th><th>Club</th><th>Forecast MP</th><th>Pred. Pts</th>"
        "<th>Actual Pts</th><th>Actual Rank</th><th>Rank Δ</th>"
        "</tr></thead>"
    )
    rows: list[str] = []
    for row in predictions.itertuples():
        crest = club_crest_path(row.Team, league_key)
        crest_html = (
            f'<img src="{image_data_uri(crest)}" alt="{escape(row.Team)} crest">'
            if crest is not None
            else ""
        )
        position_difference = int(row.Position_Difference)
        delta = "—" if position_difference == 0 else f"{position_difference:+d}"
        rows.append(
            f"<tr>"
            f'<td class="forecast-rank">{int(row.Predicted_Position)}</td>'
            f'<td><div class="forecast-team">{crest_html}<span>{escape(row.Team)}</span></div></td>'
            f"<td>{observed_matches}</td>"
            f'<td class="forecast-points">{row.Predicted_Final_Points:.1f}</td>'
            f"<td>{row.EOS_Total_Points:.0f}</td>"
            f"<td>{int(row.Actual_Position)}</td>"
            f"<td>{delta}</td>"
            f"</tr>"
        )
    st.html(
        f'<div class="forecast-table-wrap"><table class="forecast-table">'
        f'{header}<tbody>{"".join(rows)}</tbody></table></div>'
    )


def render(
    config: DashboardConfig,
    result: ModelResult,
) -> None:
    league = LEAGUES[config.training.league_key]
    page_header(
        "League Forecast",
        "Explore end-of-season points forecasts from the active regularized regression model.",
    )

    available_seasons = sorted(result.all_predictions["Season"].unique())
    default_index = available_seasons.index(config.evaluation_season)
    season = st.selectbox(
        "Performance Season",
        available_seasons,
        index=default_index,
        format_func=season_label,
        key="league_forecast_season",
    )
    display_config = DashboardConfig(training=config.training, evaluation_season=season)
    configuration_chips(display_config)
    _league_hero(config.training.league_key, league.display_name, season)

    predictions = result.all_predictions.loc[
        result.all_predictions["Season"].eq(season)
    ].copy()
    metrics = result.all_season_metrics.loc[
        result.all_season_metrics["Season"].eq(season)
    ].iloc[0]
    evaluation_set = evaluation_set_label(predictions["Evaluation_Set"].iat[0])
    observed_matches = config.training.current_window

    metric_cards(
        [
            ("Mean squared error", f"{metrics['MSE']:.2f}", "Lower is better"),
            (
                "Mean absolute error",
                f"{metrics['MAE']:.2f} pts",
                "Average absolute points difference",
            ),
            (
                "Within 10 points",
                f"{metrics['Within_10_Pct']:.0f}%",
                "Share of clubs forecast within 10 final points",
            ),
        ]
    )
    st.caption(
        f"Evaluation basis: {evaluation_set}. Forecasts use each club's first "
        f"{observed_matches} matches."
    )

    st.markdown("### Forecast Standings")
    sort_label = st.segmented_control(
        "Table Order",
        ["Predicted standings", "Actual standings"],
        default="Predicted standings",
        label_visibility="collapsed",
    )
    if sort_label == "Actual standings":
        predictions = predictions.sort_values("Actual_Position")
    else:
        predictions = predictions.sort_values("Predicted_Position")
    _forecast_table(predictions, observed_matches, config.training.league_key)
    st.caption(
        "Teams are ranked by points. When clubs have the same number of points, the "
        "dashboard orders them alphabetically because goal difference and other official "
        "league tie-breakers are not modeled."
    )

    st.markdown("### Forecast Accuracy")
    left, right = st.columns(2)
    minimum = (
        min(
            predictions["EOS_Total_Points"].min(),
            predictions["Predicted_Final_Points"].min(),
        )
        - 3
    )
    maximum = (
        max(
            predictions["EOS_Total_Points"].max(),
            predictions["Predicted_Final_Points"].max(),
        )
        + 3
    )
    scatter = px.scatter(
        predictions,
        x="EOS_Total_Points",
        y="Predicted_Final_Points",
        hover_name="Team",
        labels={
            "EOS_Total_Points": "Actual final points",
            "Predicted_Final_Points": "Predicted final points",
        },
        color_discrete_sequence=[COLORS["blue"]],
        title="Actual vs. Predicted Final Points",
    )
    scatter.add_trace(
        go.Scatter(
            x=[minimum, maximum],
            y=[minimum, maximum],
            mode="lines",
            name="Perfect prediction",
            line={"dash": "dash", "color": COLORS["purple"]},
        )
    )
    scatter.update_xaxes(range=[minimum, maximum])
    scatter.update_yaxes(range=[minimum, maximum])
    left.plotly_chart(style_figure(scatter, 480), width="stretch", config=PLOTLY_CONFIG)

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
        title="Club Final-Points Comparison",
        barmode="group",
        xaxis_title="Final points",
        yaxis_title=None,
    )
    right.plotly_chart(
        style_figure(grouped, 560), width="stretch", config=PLOTLY_CONFIG
    )
