"""Lazy public exports for the soccer forecasting model package.

Keeping package initialization lightweight avoids importing NumPy, pandas, and
scikit-learn when a caller only needs configuration metadata. It also prevents
concurrent module discovery from contending for the training-module import lock.
"""

from __future__ import annotations

from importlib import import_module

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

_EXPORTS = {
    "DEFAULT_TRAINING_CONFIG": ("config", "DEFAULT_TRAINING_CONFIG"),
    "LEAGUES": ("config", "LEAGUES"),
    "PRESET_NAMES": ("config", "PRESET_NAMES"),
    "DashboardConfig": ("config", "DashboardConfig"),
    "TrainingConfig": ("config", "TrainingConfig"),
    "ModelResult": ("training", "ModelResult"),
    "build_modeling_dataset": ("data", "build_modeling_dataset"),
    "eligible_feature_groups": ("data", "eligible_feature_groups"),
    "train_model": ("training", "train_model"),
}


def __getattr__(name: str):
    """Load a public export only when it is first requested."""
    try:
        module_name, attribute_name = _EXPORTS[name]
    except KeyError as exc:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from exc
    value = getattr(import_module(f".{module_name}", __name__), attribute_name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()).union(__all__))
