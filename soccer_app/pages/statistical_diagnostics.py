"""Statistical Diagnostics page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from soccer_models.config import DEVELOPMENT_SEASONS, DashboardConfig
from soccer_models.diagnostics import (
    coefficient_figure,
    correlation_heatmap,
    lagged_residuals,
    qq_plot,
    residual_histogram,
    residuals_by_season,
    residuals_vs_fitted,
)
from soccer_models.training import ModelResult

from soccer_app.components import configuration_chips, page_header
from soccer_app.styles import style_figure


def render(config: DashboardConfig, result: ModelResult, data: pd.DataFrame) -> None:
    page_header(
        "Statistical Diagnostics",
        "Exploratory out-of-fold checks for model form, residual behavior, dependence, and multicollinearity.",
    )
    configuration_chips(config)
    st.info(
        "Diagnostics use development observations predicted out of fold. Hyperparameters "
        "were selected with the same folds, so these checks are exploratory rather than "
        "fully independent. The test sample is not used to revise specifications."
    )
    include_lowess = st.toggle("Show LOWESS smoother", value=True)

    residual_tab, normality_tab, dependence_tab, correlation_tab, coefficients_tab = st.tabs(
        ["Residual form", "Normality", "Dependence", "Correlation", "Coefficients"]
    )
    with residual_tab:
        st.markdown(
            "**Evaluates:** linearity, zero conditional error mean, and homoscedasticity. "
            "Look for curvature, funnels, or systematic displacement from zero without "
            "treating a visually favorable plot as proof that assumptions hold."
        )
        st.plotly_chart(
            style_figure(residuals_vs_fitted(result, include_lowess), 520),
            width="stretch",
        )
        st.plotly_chart(
            style_figure(residual_histogram(result), 430),
            width="stretch",
        )

    with normality_tab:
        st.markdown(
            "**Evaluates:** whether residual quantiles broadly resemble a normal distribution. "
            "Tail departures matter more for inference than for the core forecasting objective."
        )
        st.plotly_chart(style_figure(qq_plot(result), 540), width="stretch")

    with dependence_tab:
        st.markdown(
            "**Evaluates:** temporal shifts and potential persistence in club-specific errors. "
            "Only the same club in consecutive EPL seasons is treated as a lagged pair."
        )
        left, right = st.columns(2)
        left.plotly_chart(
            style_figure(residuals_by_season(result), 500), width="stretch"
        )
        right.plotly_chart(
            style_figure(lagged_residuals(result), 500), width="stretch"
        )

    with correlation_tab:
        st.markdown(
            "**Evaluates:** multicollinearity among the active predictors. Correlation can "
            "motivate regularization but does not by itself establish that a feature is unnecessary."
        )
        development = data.loc[data["Season"].isin(DEVELOPMENT_SEASONS)]
        st.plotly_chart(
            style_figure(correlation_heatmap(development, result.features), 760),
            width="stretch",
        )

    with coefficients_tab:
        st.markdown(
            "Standardized coefficients express the change in predicted remaining points for "
            "a one-standard-deviation predictor increase, holding other selected predictors fixed."
        )
        st.plotly_chart(
            style_figure(coefficient_figure(result)), width="stretch"
        )

    with st.expander("Methodology and limitations"):
        st.markdown(
            """
            - Predictors are standardized inside each training fold.
            - Elastic Net, Ridge, and Lasso shrink coefficients to manage correlated predictors.
            - Hyperparameters minimize mean validation MSE across seven season-held-out folds.
            - Residual plots use out-of-fold development predictions.
            - Validation is season-grouped but not strictly chronological.
            - No conventional OLS hypothesis tests are presented.
            - Visual patterns are diagnostic evidence, not automatic proof that assumptions hold.
            """
        )
