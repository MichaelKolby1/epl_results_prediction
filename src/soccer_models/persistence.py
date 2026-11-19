"""Optional joblib persistence for verified model artifacts."""

from pathlib import Path

import joblib

from .training import ModelResult


def save_model_artifact(result: ModelResult, path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(result, target)
    return target


def load_model_artifact(path: str | Path) -> ModelResult:
    result = joblib.load(Path(path))
    if not isinstance(result, ModelResult):
        raise TypeError("Artifact does not contain a ModelResult.")
    return result
