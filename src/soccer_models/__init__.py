"""Reusable football forecasting models for the soccer forecasting dashboard."""

from .config import (
    DEFAULT_TRAINING_CONFIG,
    LEAGUES,
    PRESET_NAMES,
    DashboardConfig,
    TrainingConfig,
)
from .data import build_modeling_dataset, eligible_feature_groups
from .training import ModelResult, train_model

__all__ = [
    "DEFAULT_TRAINING_CONFIG",
    "LEAGUES",
    "PRESET_NAMES",
    "DashboardConfig",
    "TrainingConfig",
    "ModelResult",
    "build_modeling_dataset",
    "eligible_feature_groups",
    "train_model",
]
