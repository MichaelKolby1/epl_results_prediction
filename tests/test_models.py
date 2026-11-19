"""Reference and configuration tests for the reusable modeling package."""

import pytest

from soccer_models.config import (
    DEFAULT_TRAINING_CONFIG,
    LEAGUES,
    TrainingConfig,
    preset_components,
    redundancy_warnings,
)
from soccer_models.data import build_modeling_dataset
from soccer_models.training import feature_contributions, season_grouped_splits, train_model


@pytest.fixture(scope="module")
def reference_data():
    return build_modeling_dataset(DEFAULT_TRAINING_CONFIG)


@pytest.fixture(scope="module")
def reference_result(reference_data):
    return train_model(reference_data, DEFAULT_TRAINING_CONFIG)


def test_research_presets_have_expected_sizes():
    expected = {
        "Experiment A": 11,
        "Experiment B": 20,
        "Experiment C": 24,
    }
    for preset, count in expected.items():
        current, previous, transfer, promoted = preset_components(preset)
        assert len(current) + len(previous) + len(transfer) + int(promoted) == count


def test_leave_one_season_out_splits_keep_seasons_intact(reference_data):
    development = reference_data.loc[reference_data["Season"].between(2016, 2022)]
    development = development.sort_values(["Season", "Team"]).reset_index(drop=True)
    splits = season_grouped_splits(development)
    assert len(splits) == 7
    for train_indices, validation_indices in splits:
        validation_seasons = development.iloc[validation_indices]["Season"].unique()
        training_seasons = development.iloc[train_indices]["Season"].unique()
        assert len(validation_seasons) == 1
        assert validation_seasons[0] not in training_seasons
        assert len(validation_indices) == 20


def test_original_elastic_net_reference_is_reproduced(reference_result):
    assert reference_result.best_params["model__alpha"] == pytest.approx(
        0.825404185268019
    )
    assert reference_result.best_params["model__l1_ratio"] == pytest.approx(0.05)
    assert reference_result.test_metrics["MSE"] == pytest.approx(82.0263704, abs=1e-4)
    assert reference_result.test_metrics["MAE"] == pytest.approx(7.5233948, abs=1e-4)
    assert reference_result.test_metrics["RMSE"] == pytest.approx(9.0568411, abs=1e-4)


def test_feature_contributions_reconstruct_remaining_prediction(
    reference_data, reference_result
):
    observation = reference_data.loc[
        reference_data["Season"].eq(2025)
        & reference_data["Team"].eq("Arsenal")
    ].iloc[0]
    contributions, intercept = feature_contributions(reference_result, observation)
    reconstructed = intercept + contributions["Contribution"].sum()
    direct = reference_result.estimator.predict(
        observation[list(reference_result.features)].to_frame().T
    )[0]
    assert reconstructed == pytest.approx(direct)


def test_redundancy_warnings_and_league_gating():
    warnings = redundancy_warnings(
        [
            "Fee_Spending",
            "Fee_Earnings",
            "Net_Spending",
            "Curr_Avg_Win_Percentage",
            "Curr_Avg_Draw_Percentage",
            "Curr_Avg_Loss_Percentage",
        ]
    )
    assert len(warnings) == 2
    assert LEAGUES["premier_league"].operational
    assert not LEAGUES["la_liga"].operational


def test_invalid_or_empty_configuration_is_rejected():
    with pytest.raises(ValueError, match="at least one predictor"):
        TrainingConfig(
            current_features=(),
            previous_features=(),
            transfer_features=(),
            include_promoted=False,
        )
