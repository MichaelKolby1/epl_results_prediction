"""Statistical Diagnostics page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from soccer_models.config import DEVELOPMENT_SEASONS, DashboardConfig
from soccer_models.diagnostics import (
    correlation_heatmap,
    lagged_residuals,
    qq_plot,
    residual_histogram,
    residuals_by_season,
    residuals_vs_fitted,
)
from soccer_models.training import ModelResult

from soccer_app.components import configuration_chips, page_header
from soccer_app.styles import PLOTLY_CONFIG, style_figure


def render(config: DashboardConfig, result: ModelResult, data: pd.DataFrame) -> None:
    page_header(
        "Statistical Diagnostics",
        "Exploratory out-of-fold checks for model form, residual behavior, dependence, and multicollinearity.",
    )
    configuration_chips(config)
    residual_tab, normality_tab, dependence_tab, correlation_tab = st.tabs(
        ["Residual form", "Normality", "Dependence", "Correlation"]
    )
    with residual_tab:
        st.html(
            """
            <section class="diagnostic-guidance">
              <strong>Residual form guidance</strong>
              <p>Evaluates linearity, zero conditional error mean, and homoscedasticity.</p>
              <ul>
                <li>Predictors are standardized inside each training fold.</li>
                <li>Residual plots use out-of-fold development predictions.</li>
                <li>Visual patterns are diagnostic evidence, not automatic proof that assumptions hold.</li>
              </ul>
            </section>
            """
        )
        st.plotly_chart(
            style_figure(residuals_vs_fitted(result, include_lowess=True), 520),
            width="stretch",
            config=PLOTLY_CONFIG,
        )
        st.plotly_chart(
            style_figure(residual_histogram(result), 430),
            width="stretch",
            config=PLOTLY_CONFIG,
        )

    with normality_tab:
        st.html(
            """
            <section class="diagnostic-guidance">
              <strong>Normality guidance</strong>
              <p>Evaluates whether residual quantiles broadly resemble a normal distribution.</p>
              <ul>
                <li>Residuals come from out-of-fold development predictions.</li>
                <li>Elastic Net, Ridge, and Lasso shrink coefficients to manage correlated predictors.</li>
                <li>Tail departures matter more for inference than for the forecasting objective.</li>
                <li>Visual patterns are diagnostic evidence, not automatic proof that assumptions hold.</li>
              </ul>
            </section>
            """
        )
        st.plotly_chart(
            style_figure(qq_plot(result), 540),
            width="stretch",
            config=PLOTLY_CONFIG,
        )

    with dependence_tab:
        st.html(
            """
            <section class="diagnostic-guidance">
              <strong>Dependence guidance</strong>
              <p>Evaluates temporal shifts and potential persistence in club-specific errors.</p>
              <ul>
                <li>Validation is season-grouped but not strictly chronological.</li>
                <li>Residual plots use out-of-fold development predictions.</li>
                <li>Only the same club in consecutive seasons is treated as a lagged pair.</li>
                <li>Visual patterns are diagnostic evidence, not automatic proof that assumptions hold.</li>
              </ul>
            </section>
            """
        )
        left, right = st.columns(2)
        left.plotly_chart(
            style_figure(residuals_by_season(result), 500),
            width="stretch",
            config=PLOTLY_CONFIG,
        )
        right.plotly_chart(
            style_figure(lagged_residuals(result), 500),
            width="stretch",
            config=PLOTLY_CONFIG,
        )

    with correlation_tab:
        st.html(
            """
            <section class="diagnostic-guidance">
              <strong>Correlation guidance</strong>
              <p>Evaluates multicollinearity among the active predictors.</p>
              <ul>
                <li>Predictors are standardized inside each training fold.</li>
                <li>Elastic Net, Ridge, and Lasso shrink coefficients to manage correlated predictors.</li>
                <li>Hyperparameters minimize mean validation MSE across seven leave-one-season-out folds.</li>
                <li>Correlation alone does not establish that a feature is unnecessary.</li>
              </ul>
            </section>
            """
        )
        development = data.loc[data["Season"].isin(DEVELOPMENT_SEASONS)]
        st.plotly_chart(
            style_figure(correlation_heatmap(development, result.features), 760),
            width="stretch",
            config=PLOTLY_CONFIG,
        )
