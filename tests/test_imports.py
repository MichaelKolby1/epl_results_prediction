"""Regression coverage for lightweight model-package initialization."""

from pathlib import Path
import subprocess
import sys


SRC = Path(__file__).resolve().parents[1] / "src"


def test_model_package_loads_training_lazily() -> None:
    script = f"""
import sys
sys.path.insert(0, {str(SRC)!r})
import soccer_models
assert "soccer_models.training" not in sys.modules
_ = soccer_models.TrainingConfig
assert "soccer_models.training" not in sys.modules
_ = soccer_models.train_model
assert "soccer_models.training" in sys.modules
"""
    completed = subprocess.run(
        [sys.executable, "-c", script],
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr
