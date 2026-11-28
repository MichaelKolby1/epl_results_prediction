"""Model Comparison page."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from soccer_models.config import (
    ALGORITHMS,
    DashboardConfig,
    TrainingConfig,
    preset_components,
)
from soccer_models.training import ModelResult

from soccer_app.components import configuration_chips, page_header
from soccer_app.config import COLORS
from soccer_app.services import get_model_result, get_reference_result
from soccer_app.styles import PLOTLY_CONFIG, style_figure


def _performance_row(label: str, result: ModelResult) -> dict[str, object]:
    return {
        "Configuration": label,
        "Algorithm": result.config.algorithm,
        "Predictors": len(result.features),
        "Current Window (Matches)": result.config.current_window,
        "Previous Window (Matches)": result.config.previous_window,
        "Validation MSE": result.cv_metrics["MSE"],
        "Validation MAE": result.cv_metrics["MAE"],
        "Validation RMSE": result.cv_metrics["RMSE"],
        "Test MSE": result.test_metrics["MSE"],
        "Test MAE": result.test_metrics["MAE"],
        "Test RMSE": result.test_metrics["RMSE"],
        "Nonzero Coefficients": int(result.coefficients["Nonzero"].sum()),
    }


def _research_config(
    feature_set: str, algorithm: str = "Elastic Net"
) -> TrainingConfig:
    current, previous, transfer, promoted = preset_components(feature_set)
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
        "Compare the active model with the research reference, predictor sets, and regularization methods.",
    )
    configuration_chips(config)

    st.html(
        """
        <section class="training-framework">
          <div class="training-framework-heading">
            <span>Shared Evaluation Design</span>
            <strong>How Models are Trained and Evaluated</strong>
          </div>
          <div class="training-framework-grid">
            <div><span>Development Seasons</span><strong>2016/17-2022/23</strong></div>
            <div><span>Test Seasons</span><strong>2023/24-2025/26</strong></div>
            <div><span>Validation</span><strong>7 leave-one-season-out folds</strong></div>
            <div><span>Selection and Target</span><strong>MSE tuning; remaining-season points</strong></div>
          </div>
          <p>Predictors are standardized inside each validation fold to keep comparisons consistent.</p>
        </section>
        """
    )

    with st.spinner("Loading cached reference model…"):
        reference = get_reference_result()

    overview = pd.DataFrame(
        [
            _performance_row("Research reference", reference),
            _performance_row("Active configuration", active_result),
        ]
    )
    st.markdown("### Reference vs. Active Configuration")
    st.dataframe(
        overview.style.format(
            {
                "Validation MSE": "{:.3f}",
                "Validation MAE": "{:.3f}",
                "Validation RMSE": "{:.3f}",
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
        with st.expander(f"Saved Configurations ({len(saved)})"):
            st.dataframe(pd.DataFrame(saved), hide_index=True, width="stretch")

    overview_tab, benchmarks_tab, forecasts_tab, coefficients_tab = st.tabs(
        ["Accuracy", "Research Benchmarks", "Forecast Detail", "Coefficients"]
    )

    with overview_tab:
        metric_data = overview.melt(
            id_vars=["Configuration"],
            value_vars=[
                "Validation MSE",
                "Validation MAE",
                "Validation RMSE",
                "Test MSE",
                "Test MAE",
                "Test RMSE",
            ],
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
            title="Research Reference vs. Active Model",
        )
        st.plotly_chart(
            style_figure(metric_chart, 440), width="stretch", config=PLOTLY_CONFIG
        )

    with benchmarks_tab:
        with st.spinner("Loading cached research benchmark models…"):
            feature_results = [
                (
                    "Current season only",
                    get_model_result(_research_config("Experiment A")),
                ),
                (
                    "Current + previous season",
                    get_model_result(_research_config("Experiment B")),
                ),
                (
                    "Full predictor set",
                    get_model_result(_research_config("Experiment C")),
                ),
            ]
            regularizer_results = [
                get_model_result(_research_config("Experiment C", algorithm))
                for algorithm in ALGORITHMS
            ]
        feature_table = pd.DataFrame(
            [_performance_row(label, result) for label, result in feature_results]
        )
        regularizer_table = pd.DataFrame(
            [
                _performance_row(result.config.algorithm, result)
                for result in regularizer_results
            ]
        )
        left, right = st.columns(2)
        feature_chart = px.bar(
            feature_table,
            x="Configuration",
            y=["Validation MSE", "Test MSE"],
            barmode="group",
            title="Elastic Net Predictor Sets",
            color_discrete_sequence=[COLORS["green"], COLORS["blue"]],
        )
        left.plotly_chart(
            style_figure(feature_chart, 400), width="stretch", config=PLOTLY_CONFIG
        )
        regularizer_chart = px.bar(
            regularizer_table,
            x="Algorithm",
            y=["Validation MSE", "Test MSE"],
            barmode="group",
            title="Regularization Methods With the Full Predictor Set",
            color_discrete_sequence=[COLORS["green"], COLORS["blue"]],
        )
        right.plotly_chart(
            style_figure(regularizer_chart, 400), width="stretch", config=PLOTLY_CONFIG
        )
        st.dataframe(feature_table, hide_index=True, width="stretch")
        st.dataframe(regularizer_table, hide_index=True, width="stretch")

    with forecasts_tab:
        season = config.evaluation_season
        predictions = active_result.all_predictions.loc[
            active_result.all_predictions["Season"].eq(season)
        ].copy()
        standing_chart = px.scatter(
            predictions,
            x="Actual_Position",
            y="Predicted_Position",
            hover_name="Team",
            title="Actual vs. Predicted League Position",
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
                line={"dash": "dash", "color": COLORS["purple"]},
            )
        )
        standing_chart.update_xaxes(autorange="reversed")
        standing_chart.update_yaxes(autorange="reversed")
        st.plotly_chart(
            style_figure(standing_chart, 460), width="stretch", config=PLOTLY_CONFIG
        )

        left, right = st.columns(2)
        season_chart = px.line(
            active_result.all_season_metrics,
            x="Season_Label",
            y=["MSE", "MAE", "RMSE"],
            markers=True,
            title="Performance by Sample Season",
        )
        left.plotly_chart(
            style_figure(season_chart, 390), width="stretch", config=PLOTLY_CONFIG
        )
        group_chart = px.bar(
            active_result.group_metrics,
            x="Team_Status",
            y=["MSE", "MAE", "RMSE"],
            barmode="group",
            title="Promoted vs. Returning Clubs in the Test Sample",
        )
        right.plotly_chart(
            style_figure(group_chart, 390), width="stretch", config=PLOTLY_CONFIG
        )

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
        coefficient_chart.add_vline(x=0, line_color=COLORS["muted"])
        coefficient_chart.update_layout(
            title="Active Model Standardized Coefficients",
            xaxis_title="Coefficient",
            height=max(480, 28 * len(coefficient_data)),
        )
        st.plotly_chart(
            style_figure(coefficient_chart), width="stretch", config=PLOTLY_CONFIG
        )
        nonzero = int(active_result.coefficients["Nonzero"].sum())
        st.metric("Nonzero coefficients", f"{nonzero} of {len(active_result.features)}")
