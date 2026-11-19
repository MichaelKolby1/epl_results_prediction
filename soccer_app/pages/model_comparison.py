"""Model Comparison page."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from soccer_models.config import (
    ALGORITHMS,
    DEFAULT_CURRENT_FEATURES,
    DEFAULT_PREVIOUS_FEATURES,
    DEFAULT_TRAINING_CONFIG,
    DEFAULT_TRANSFER_FEATURES,
    DashboardConfig,
    TrainingConfig,
    preset_components,
)
from soccer_models.training import ModelResult

from soccer_app.components import configuration_chips, page_header
from soccer_app.config import COLORS
from soccer_app.services import get_model_result, get_reference_result
from soccer_app.styles import style_figure


def _performance_row(label: str, result: ModelResult) -> dict[str, object]:
    return {
        "Configuration": label,
        "Algorithm": result.config.algorithm,
        "Preset": result.config.preset,
        "Predictors": len(result.features),
        "Current Window": result.config.current_window,
        "Previous Window": result.config.previous_window,
        "CV MSE": result.cv_metrics["MSE"],
        "CV MAE": result.cv_metrics["MAE"],
        "CV RMSE": result.cv_metrics["RMSE"],
        "Test MSE": result.test_metrics["MSE"],
        "Test MAE": result.test_metrics["MAE"],
        "Test RMSE": result.test_metrics["RMSE"],
        "Nonzero Coefficients": int(result.coefficients["Nonzero"].sum()),
        "Best Parameters": str(result.best_params),
    }


def _research_config(preset: str, algorithm: str = "Elastic Net") -> TrainingConfig:
    current, previous, transfer, promoted = preset_components(preset)
    return TrainingConfig(
        algorithm=algorithm,
        current_features=current,
        previous_features=previous,
        transfer_features=transfer,
        include_promoted=promoted,
    )


def render(config: DashboardConfig, active_result: ModelResult) -> None:
    page_header(
        "Model Comparison",
        "Compare the active configuration with the permanent research reference and original benchmark experiments.",
    )
    configuration_chips(config)
    st.warning(
        "Prioritize development-period cross-validation when choosing configurations. "
        "Repeated test-season comparisons can introduce indirect selection bias.",
        icon="⚠️",
    )

    with st.spinner("Loading cached reference and benchmark models…"):
        reference = get_reference_result()

    overview = pd.DataFrame(
        [
            _performance_row("Research reference", reference),
            _performance_row("Active configuration", active_result),
        ]
    )
    st.markdown("### Reference vs. active configuration")
    st.dataframe(
        overview.style.format(
            {
                "CV MSE": "{:.3f}",
                "CV MAE": "{:.3f}",
                "CV RMSE": "{:.3f}",
                "Test MSE": "{:.3f}",
                "Test MAE": "{:.3f}",
                "Test RMSE": "{:.3f}",
            }
        ),
        hide_index=True,
        width="stretch",
    )
    if active_result.config.current_window != reference.config.current_window:
        st.info(
            "The active and reference models use different current-season information "
            "cutoffs, so their forecast horizons are not directly equivalent."
        )

    save_columns = st.columns([1, 4])
    if save_columns[0].button("Save active configuration", width="stretch"):
        saved = st.session_state.setdefault("saved_configurations", [])
        record = _performance_row(f"Saved {len(saved) + 1}", active_result)
        if record not in saved:
            saved.append(record)
    saved = st.session_state.get("saved_configurations", [])
    if saved:
        with st.expander(f"Saved configurations ({len(saved)})"):
            st.dataframe(pd.DataFrame(saved), hide_index=True, width="stretch")

    overview_tab, benchmarks_tab, forecasts_tab, coefficients_tab = st.tabs(
        ["Accuracy", "Research benchmarks", "Forecast detail", "Coefficients"]
    )

    with overview_tab:
        metric_data = overview.melt(
            id_vars=["Configuration"],
            value_vars=["CV MSE", "CV MAE", "CV RMSE", "Test MSE", "Test MAE", "Test RMSE"],
            var_name="Metric",
            value_name="Value",
        )
        metric_chart = px.bar(
            metric_data,
            x="Metric",
            y="Value",
            color="Configuration",
            barmode="group",
            color_discrete_sequence=[COLORS["blue"], COLORS["green"]],
            title="Research reference vs. active model",
        )
        st.plotly_chart(style_figure(metric_chart, 480), width="stretch")

    with benchmarks_tab:
        with st.spinner("Loading cached research benchmark models…"):
            elastic_results = [
                get_model_result(_research_config(preset))
                for preset in ("Experiment A", "Experiment B", "Experiment C")
            ]
            regularizer_results = [
                get_model_result(_research_config("Experiment C", algorithm))
                for algorithm in ALGORITHMS
            ]
        elastic_table = pd.DataFrame(
            [_performance_row(result.config.preset, result) for result in elastic_results]
        )
        regularizer_table = pd.DataFrame(
            [_performance_row(result.config.algorithm, result) for result in regularizer_results]
        )
        left, right = st.columns(2)
        elastic_chart = px.bar(
            elastic_table,
            x="Preset",
            y=["CV MSE", "Test MSE"],
            barmode="group",
            title="Elastic Net Experiments A, B, and C",
            color_discrete_sequence=[COLORS["green"], COLORS["blue"]],
        )
        left.plotly_chart(style_figure(elastic_chart, 430), width="stretch")
        regularizer_chart = px.bar(
            regularizer_table,
            x="Algorithm",
            y=["CV MSE", "Test MSE"],
            barmode="group",
            title="Experiment C regularization methods",
            color_discrete_sequence=[COLORS["green"], COLORS["blue"]],
        )
        right.plotly_chart(style_figure(regularizer_chart, 430), width="stretch")
        st.dataframe(elastic_table, hide_index=True, width="stretch")
        st.dataframe(regularizer_table, hide_index=True, width="stretch")

    with forecasts_tab:
        season = config.evaluation_season
        predictions = active_result.predictions.loc[
            active_result.predictions["Season"].eq(season)
        ].copy()
        left, right = st.columns(2)
        standing_chart = px.scatter(
            predictions,
            x="Actual_Position",
            y="Predicted_Position",
            hover_name="Team",
            title="Actual vs. predicted league position",
            labels={
                "Actual_Position": "Actual position",
                "Predicted_Position": "Predicted position",
            },
        )
        standing_chart.add_trace(
            go.Scatter(
                x=[1, len(predictions)],
                y=[1, len(predictions)],
                mode="lines",
                name="Perfect ranking",
                line={"dash": "dash", "color": "white"},
            )
        )
        standing_chart.update_xaxes(autorange="reversed")
        standing_chart.update_yaxes(autorange="reversed")
        left.plotly_chart(style_figure(standing_chart, 430), width="stretch")

        club_errors = predictions.sort_values("Prediction_Error")
        errors = go.Figure(
            go.Bar(
                x=club_errors["Prediction_Error"],
                y=club_errors["Team"],
                orientation="h",
                marker_color=np.where(
                    club_errors["Prediction_Error"].ge(0),
                    COLORS["green"],
                    COLORS["red"],
                ),
            )
        )
        errors.update_layout(
            title="Individual club prediction errors",
            xaxis_title="Predicted - actual points",
        )
        right.plotly_chart(style_figure(errors, 560), width="stretch")

        left, right = st.columns(2)
        season_chart = px.line(
            active_result.season_metrics,
            x="Season_Label",
            y=["MSE", "MAE", "RMSE"],
            markers=True,
            title="Performance by test season",
        )
        left.plotly_chart(style_figure(season_chart, 420), width="stretch")
        group_chart = px.bar(
            active_result.group_metrics,
            x="Team_Status",
            y=["MSE", "MAE", "RMSE"],
            barmode="group",
            title="Promoted vs. returning clubs",
        )
        right.plotly_chart(style_figure(group_chart, 420), width="stretch")

    with coefficients_tab:
        coefficient_data = active_result.coefficients.sort_values("Coefficient")
        coefficient_chart = go.Figure(
            go.Bar(
                x=coefficient_data["Coefficient"],
                y=coefficient_data["Feature"],
                orientation="h",
                marker_color=np.where(
                    coefficient_data["Coefficient"].ge(0),
                    COLORS["green"],
                    COLORS["red"],
                ),
            )
        )
        coefficient_chart.add_vline(x=0, line_color="white")
        coefficient_chart.update_layout(
            title="Active model standardized coefficients",
            xaxis_title="Coefficient",
            height=max(520, 28 * len(coefficient_data)),
        )
        st.plotly_chart(style_figure(coefficient_chart), width="stretch")
        nonzero = int(active_result.coefficients["Nonzero"].sum())
        st.metric("Nonzero coefficients", f"{nonzero} of {len(active_result.features)}")
