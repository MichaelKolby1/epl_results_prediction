"""Regularized regression tuning, forecasting, and evaluation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.linear_model import ElasticNet, Lasso, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import DEVELOPMENT_SEASONS, TEST_SEASONS, TrainingConfig, season_label


RANDOM_STATE = 4031
TARGET = "Remaining_Points"


@dataclass
class ModelResult:
    config: TrainingConfig
    estimator: Pipeline
    best_params: dict[str, Any]
    features: tuple[str, ...]
    fold_metrics: pd.DataFrame
    cv_metrics: dict[str, float]
    training_metrics: dict[str, float]
    test_metrics: dict[str, float]
    season_metrics: pd.DataFrame
    group_metrics: pd.DataFrame
    predictions: pd.DataFrame
    oof_predictions: pd.DataFrame
    all_predictions: pd.DataFrame
    all_season_metrics: pd.DataFrame
    coefficients: pd.DataFrame


def model_specification(algorithm: str) -> tuple[Pipeline, dict[str, Any]]:
    if algorithm == "Elastic Net":
        model = ElasticNet(
            max_iter=100_000,
            tol=1e-4,
            random_state=RANDOM_STATE,
        )
        grid = {
            "model__alpha": np.logspace(-3, 2, 25),
            "model__l1_ratio": [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 1.00],
        }
    elif algorithm == "Ridge":
        model = Ridge()
        grid = {"model__alpha": np.logspace(-3, 3, 50)}
    elif algorithm == "Lasso":
        model = Lasso(
            max_iter=100_000,
            tol=1e-4,
            random_state=RANDOM_STATE,
        )
        grid = {"model__alpha": np.logspace(-3, 2, 50)}
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")
    return Pipeline([("scaler", StandardScaler()), ("model", model)]), grid


def season_grouped_splits(development: pd.DataFrame) -> list[tuple[np.ndarray, np.ndarray]]:
    splits: list[tuple[np.ndarray, np.ndarray]] = []
    for validation_season in DEVELOPMENT_SEASONS:
        train_indices = np.flatnonzero(development["Season"].ne(validation_season))
        validation_indices = np.flatnonzero(
            development["Season"].eq(validation_season)
        )
        if not len(validation_indices):
            raise ValueError(f"No observations for validation season {validation_season}.")
        if np.intersect1d(train_indices, validation_indices).size:
            raise ValueError("Training and validation indices overlap.")
        splits.append((train_indices, validation_indices))
    return splits


def _metrics(
    actual_remaining: pd.Series | np.ndarray,
    predicted_remaining: np.ndarray,
    current_points: pd.Series | np.ndarray,
) -> dict[str, float]:
    actual_remaining_array = np.asarray(actual_remaining, dtype=float)
    predicted_remaining_array = np.asarray(predicted_remaining, dtype=float)
    current_points_array = np.asarray(current_points, dtype=float)
    actual_final = current_points_array + actual_remaining_array
    predicted_final = current_points_array + predicted_remaining_array
    mse = mean_squared_error(actual_remaining_array, predicted_remaining_array)
    return {
        "MSE": float(mse),
        "MAE": float(
            mean_absolute_error(actual_remaining_array, predicted_remaining_array)
        ),
        "RMSE": float(np.sqrt(mse)),
        "Remaining_R2": float(
            r2_score(actual_remaining_array, predicted_remaining_array)
        ),
        "Final_R2": float(r2_score(actual_final, predicted_final)),
    }


def _rank_positions(frame: pd.DataFrame) -> pd.DataFrame:
    ranked_frames: list[pd.DataFrame] = []
    for _, season_data in frame.groupby("Season", sort=True):
        season_data = season_data.copy()
        predicted_order = season_data.sort_values(
            ["Predicted_Final_Points", "Team"], ascending=[False, True]
        ).index
        actual_order = season_data.sort_values(
            ["EOS_Total_Points", "Team"], ascending=[False, True]
        ).index
        season_data.loc[predicted_order, "Predicted_Position"] = np.arange(
            1, len(season_data) + 1
        )
        season_data.loc[actual_order, "Actual_Position"] = np.arange(
            1, len(season_data) + 1
        )
        season_data["Predicted_Position"] = season_data[
            "Predicted_Position"
        ].astype(int)
        season_data["Actual_Position"] = season_data["Actual_Position"].astype(int)
        season_data["Position_Difference"] = (
            season_data["Predicted_Position"] - season_data["Actual_Position"]
        )
        ranked_frames.append(season_data)
    return pd.concat(ranked_frames).sort_index()


def _summarize_test_groups(predictions: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    season_rows: list[dict[str, float | int | str]] = []
    for season, group in predictions.groupby("Season"):
        metrics = _metrics(
            group["Remaining_Points"],
            group["Predicted_Remaining_Points"].to_numpy(),
            group["Curr_Points"],
        )
        season_rows.append(
            {
                "Season": int(season),
                "Season_Label": season_label(int(season)),
                "Observations": len(group),
                **metrics,
                "Within_5_Pct": 100 * group["Absolute_Error"].le(5).mean(),
                "Within_10_Pct": 100 * group["Absolute_Error"].le(10).mean(),
            }
        )

    group_rows: list[dict[str, float | int | str]] = []
    status = np.where(predictions["Promoted"].eq(1), "Promoted", "Returning")
    for label, group in predictions.assign(Team_Status=status).groupby("Team_Status"):
        metrics = _metrics(
            group["Remaining_Points"],
            group["Predicted_Remaining_Points"].to_numpy(),
            group["Curr_Points"],
        )
        group_rows.append({"Team_Status": label, "Observations": len(group), **metrics})
    return pd.DataFrame(season_rows), pd.DataFrame(group_rows)


def train_model(data: pd.DataFrame, config: TrainingConfig) -> ModelResult:
    features = config.model_features
    missing = sorted(set(features).difference(data.columns))
    if missing:
        raise KeyError(f"Selected predictors are missing: {missing}")
    if data[list(features)].isna().any().any():
        raise ValueError("Selected predictors contain missing values.")

    development = (
        data.loc[data["Season"].isin(DEVELOPMENT_SEASONS)]
        .sort_values(["Season", "Team"])
        .reset_index(drop=True)
    )
    test_data = (
        data.loc[data["Season"].isin(TEST_SEASONS)]
        .sort_values(["Season", "Team"])
        .reset_index(drop=True)
    )
    splits = season_grouped_splits(development)
    pipeline, parameter_grid = model_specification(config.algorithm)
    scoring = {
        "mse": "neg_mean_squared_error",
        "mae": "neg_mean_absolute_error",
        "r2": "r2",
    }

    X_development = development[list(features)]
    y_development = development[TARGET]
    search = GridSearchCV(
        estimator=pipeline,
        param_grid=parameter_grid,
        scoring=scoring,
        refit="mse",
        cv=splits,
        n_jobs=-1,
        error_score="raise",
    )
    search.fit(X_development, y_development)

    oof_values = np.full(len(development), np.nan)
    fold_rows: list[dict[str, float | int | str]] = []
    for fold, (train_indices, validation_indices) in enumerate(splits, start=1):
        fold_model = clone(search.best_estimator_)
        fold_model.fit(
            X_development.iloc[train_indices],
            y_development.iloc[train_indices],
        )
        predicted = fold_model.predict(X_development.iloc[validation_indices])
        oof_values[validation_indices] = predicted
        validation = development.iloc[validation_indices]
        metrics = _metrics(
            validation[TARGET], predicted, validation["Curr_Points"]
        )
        fold_rows.append(
            {
                "Fold": fold,
                "Validation_Season": int(validation["Season"].iat[0]),
                "Season_Label": season_label(int(validation["Season"].iat[0])),
                **metrics,
            }
        )
    if np.isnan(oof_values).any():
        raise ValueError("At least one development observation lacks an OOF prediction.")

    fold_metrics = pd.DataFrame(fold_rows)
    cv_metrics = {
        "MSE": float(fold_metrics["MSE"].mean()),
        "MAE": float(fold_metrics["MAE"].mean()),
        "RMSE": float(np.sqrt(fold_metrics["MSE"].mean())),
        "Remaining_R2": float(fold_metrics["Remaining_R2"].mean()),
        "Final_R2": float(fold_metrics["Final_R2"].mean()),
    }

    estimator = search.best_estimator_
    training_predictions = estimator.predict(X_development)
    training_metrics = _metrics(
        development[TARGET], training_predictions, development["Curr_Points"]
    )

    test_predictions = estimator.predict(test_data[list(features)])
    test_metrics = _metrics(
        test_data[TARGET], test_predictions, test_data["Curr_Points"]
    )
    predictions = test_data[
        [
            "Season",
            "Team",
            "Promoted",
            "Curr_Points",
            "Remaining_Points",
            "EOS_Total_Points",
        ]
    ].copy()
    predictions["Predicted_Remaining_Points"] = test_predictions
    predictions["Predicted_Final_Points"] = (
        predictions["Curr_Points"] + predictions["Predicted_Remaining_Points"]
    )
    predictions["Prediction_Error"] = (
        predictions["Predicted_Final_Points"] - predictions["EOS_Total_Points"]
    )
    predictions["Residual"] = -predictions["Prediction_Error"]
    predictions["Absolute_Error"] = predictions["Prediction_Error"].abs()
    predictions["Season_Label"] = predictions["Season"].map(season_label)
    predictions = _rank_positions(predictions)

    oof = development[
        [
            "Season",
            "Team",
            "Promoted",
            "Curr_Points",
            "Remaining_Points",
            "EOS_Total_Points",
        ]
    ].copy()
    oof["Predicted_Remaining_Points"] = oof_values
    oof["Predicted_Final_Points"] = oof["Curr_Points"] + oof_values
    oof["Prediction_Error"] = (
        oof["Predicted_Final_Points"] - oof["EOS_Total_Points"]
    )
    oof["Residual"] = oof["Remaining_Points"] - oof_values
    oof["Absolute_Error"] = oof["Prediction_Error"].abs()
    oof["Season_Label"] = oof["Season"].map(season_label)
    oof = _rank_positions(oof)

    predictions["Evaluation_Set"] = "Test"
    oof["Evaluation_Set"] = "Season-held-out development"
    all_predictions = (
        pd.concat([oof, predictions], ignore_index=True)
        .sort_values(["Season", "Team"])
        .reset_index(drop=True)
    )
    all_season_metrics, _ = _summarize_test_groups(all_predictions)

    fitted_model = estimator.named_steps["model"]
    coefficients = pd.DataFrame(
        {
            "Feature": features,
            "Coefficient": fitted_model.coef_,
        }
    )
    coefficients["Absolute_Coefficient"] = coefficients["Coefficient"].abs()
    coefficients["Nonzero"] = ~np.isclose(
        coefficients["Coefficient"], 0.0, atol=1e-10
    )
    coefficients = coefficients.sort_values(
        "Absolute_Coefficient", ascending=False
    ).reset_index(drop=True)

    season_metrics, group_metrics = _summarize_test_groups(predictions)
    return ModelResult(
        config=config,
        estimator=estimator,
        best_params=dict(search.best_params_),
        features=features,
        fold_metrics=fold_metrics,
        cv_metrics=cv_metrics,
        training_metrics=training_metrics,
        test_metrics=test_metrics,
        season_metrics=season_metrics,
        group_metrics=group_metrics,
        predictions=predictions,
        oof_predictions=oof,
        all_predictions=all_predictions,
        all_season_metrics=all_season_metrics,
        coefficients=coefficients,
    )


def feature_contributions(
    result: ModelResult, observation: pd.Series
) -> tuple[pd.DataFrame, float]:
    scaler = result.estimator.named_steps["scaler"]
    model = result.estimator.named_steps["model"]
    raw_values = observation[list(result.features)].astype(float).to_numpy()
    standardized = (raw_values - scaler.mean_) / scaler.scale_
    contributions = standardized * model.coef_
    table = pd.DataFrame(
        {
            "Feature": result.features,
            "Raw_Value": raw_values,
            "Standardized_Value": standardized,
            "Coefficient": model.coef_,
            "Contribution": contributions,
        }
    ).sort_values("Contribution")
    return table.reset_index(drop=True), float(model.intercept_)
