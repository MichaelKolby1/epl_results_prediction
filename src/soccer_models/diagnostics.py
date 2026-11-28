"""Plotly figures for out-of-fold regression diagnostics."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats
from statsmodels.nonparametric.smoothers_lowess import lowess

from .training import ModelResult


GREEN = "#39d98a"
BLUE = "#4c9aff"
RED = "#ff6b6b"


def residuals_vs_fitted(result: ModelResult, include_lowess: bool = True) -> go.Figure:
    data = result.oof_predictions
    figure = px.scatter(
        data,
        x="Predicted_Remaining_Points",
        y="Residual",
        hover_data=["Team", "Season_Label"],
        labels={
            "Predicted_Remaining_Points": "Predicted remaining points",
            "Residual": "Residual (actual - predicted)",
        },
    )
    figure.add_hline(y=0, line_dash="dash", line_color="#64748b")
    if include_lowess:
        smoothed = lowess(
            data["Residual"],
            data["Predicted_Remaining_Points"],
            frac=0.45,
            return_sorted=True,
        )
        figure.add_trace(
            go.Scatter(
                x=smoothed[:, 0],
                y=smoothed[:, 1],
                mode="lines",
                name="LOWESS",
                line={"color": RED, "width": 3},
            )
        )
    figure.update_layout(title="Out-of-Fold Residuals vs. Fitted Values")
    return figure


def qq_plot(result: ModelResult) -> go.Figure:
    theoretical, ordered = stats.probplot(
        result.oof_predictions["Residual"], dist="norm", fit=False
    )
    slope, intercept, _ = stats.probplot(
        result.oof_predictions["Residual"], dist="norm", fit=True
    )[1]
    theoretical = np.asarray(theoretical)
    ordered = np.asarray(ordered)
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=theoretical,
            y=ordered,
            mode="markers",
            name="Residual quantiles",
            marker={"color": BLUE},
        )
    )
    reference = np.array([theoretical.min(), theoretical.max()])
    figure.add_trace(
        go.Scatter(
            x=reference,
            y=intercept + slope * reference,
            mode="lines",
            name="Normal reference",
            line={"color": RED, "dash": "dash"},
        )
    )
    figure.update_layout(
        title="Normal Q-Q Plot",
        xaxis_title="Theoretical normal quantiles",
        yaxis_title="Ordered residuals",
    )
    return figure


def correlation_heatmap(data: pd.DataFrame, features: tuple[str, ...]) -> go.Figure:
    correlations = data[list(features)].corr(method="pearson")
    figure = px.imshow(
        correlations,
        zmin=-1,
        zmax=1,
        color_continuous_scale="RdBu_r",
        aspect="auto",
        labels={"color": "Pearson correlation"},
    )
    figure.update_layout(title="Selected Predictor Correlations - Development Data")
    figure.update_xaxes(tickangle=55)
    return figure


def residuals_by_season(result: ModelResult) -> go.Figure:
    figure = px.box(
        result.oof_predictions,
        x="Season_Label",
        y="Residual",
        points="outliers",
        labels={"Season_Label": "Validation season", "Residual": "Residual"},
    )
    means = (
        result.oof_predictions.groupby("Season_Label", sort=False)["Residual"]
        .mean()
        .reset_index()
    )
    figure.add_trace(
        go.Scatter(
            x=means["Season_Label"],
            y=means["Residual"],
            mode="lines+markers",
            name="Season mean",
            line={"color": RED},
        )
    )
    figure.add_hline(y=0, line_dash="dash", line_color="#64748b")
    figure.update_layout(title="Out-of-Fold Residual Distributions by Season")
    return figure


def lagged_residuals(result: ModelResult) -> go.Figure:
    lagged = result.oof_predictions.sort_values(["Team", "Season"]).copy()
    lagged["Previous_Season"] = lagged.groupby("Team")["Season"].shift(1)
    lagged["Previous_Residual"] = lagged.groupby("Team")["Residual"].shift(1)
    lagged = lagged.loc[
        lagged["Season"].sub(lagged["Previous_Season"]).eq(1)
    ].copy()
    figure = px.scatter(
        lagged,
        x="Previous_Residual",
        y="Residual",
        hover_data=["Team", "Season_Label"],
        labels={
            "Previous_Residual": "Residual in previous EPL season",
            "Residual": "Residual in current EPL season",
        },
    )
    figure.add_hline(y=0, line_dash="dash", line_color="#64748b")
    figure.add_vline(x=0, line_dash="dash", line_color="#64748b")
    figure.update_layout(
        title=f"Within-Club Consecutive-Season Residuals ({len(lagged)} Pairs)"
    )
    return figure


def residual_histogram(result: ModelResult) -> go.Figure:
    figure = px.histogram(
        result.oof_predictions,
        x="Residual",
        nbins=25,
        marginal="box",
        labels={"Residual": "Residual (actual - predicted)"},
    )
    figure.add_vline(x=0, line_dash="dash", line_color="#64748b")
    figure.update_layout(title="Out-of-Fold Residual Distribution")
    return figure


def coefficient_figure(result: ModelResult) -> go.Figure:
    coefficients = result.coefficients.sort_values("Coefficient")
    colors = np.where(coefficients["Coefficient"].ge(0), GREEN, RED)
    figure = go.Figure(
        go.Bar(
            x=coefficients["Coefficient"],
            y=coefficients["Feature"],
            orientation="h",
            marker_color=colors,
            customdata=coefficients[["Nonzero"]],
            hovertemplate=(
                "%{y}<br>Standardized coefficient: %{x:.3f}"
                "<br>Nonzero: %{customdata[0]}<extra></extra>"
            ),
        )
    )
    figure.add_vline(x=0, line_color="#64748b")
    figure.update_layout(
        title="Standardized Regression Coefficients",
        xaxis_title="Coefficient",
        yaxis_title=None,
        height=max(450, 28 * len(coefficients)),
    )
    return figure
