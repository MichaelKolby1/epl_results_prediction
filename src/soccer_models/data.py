"""Dataset loading, validation, and dynamic match-window feature rebuilding."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

import pandas as pd

from soccer_data import Config as DataConfig
from soccer_data import DatasetMerge, SourceData

from .config import ELIGIBLE_TRANSFER_FEATURES, LEAGUES, TrainingConfig


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MERGED_PATH = REPO_ROOT / "outputs" / "epl_merged_data.xlsx"
DEFAULT_MATCH_PATH = REPO_ROOT / "data" / "raw" / "epl_match_data.xlsx"
DEFAULT_TRANSFER_PATH = REPO_ROOT / "data" / "raw" / "epl_transfer_data.xlsx"
TRANSFER_DATA_ROOT = REPO_ROOT / "data" / "transfer_data"


class UnsupportedLeagueError(ValueError):
    """Raised when a league is configured but not yet validated for production use."""


def league_transfer_folder(league_key: str) -> Path:
    """Return the local annual-CSV directory configured for a dashboard league."""
    try:
        folder = LEAGUES[league_key].transfer_folder
    except KeyError as exc:
        raise ValueError(f"Unknown league key: {league_key}") from exc
    return TRANSFER_DATA_ROOT / folder


def file_signature(path: Path) -> tuple[str, int, int]:
    stat = path.stat()
    return str(path.resolve()), stat.st_size, stat.st_mtime_ns


def validate_modeling_dataset(data: pd.DataFrame) -> pd.DataFrame:
    required = {"Season", "Team", "Curr_Points", "EOS_Total_Points", "Promoted"}
    missing = sorted(required.difference(data.columns))
    if missing:
        raise KeyError(f"Modeling dataset is missing columns: {missing}")
    if data.duplicated(["Season", "Team"]).any():
        raise ValueError("Modeling dataset contains duplicate Season-Team rows.")
    result = data.copy()
    result["Remaining_Points"] = (
        result["EOS_Total_Points"] - result["Curr_Points"]
    )
    if result["Remaining_Points"].isna().any():
        raise ValueError("Remaining_Points contains missing values.")
    return result


def load_static_modeling_dataset(path: Path = DEFAULT_MERGED_PATH) -> pd.DataFrame:
    return validate_modeling_dataset(pd.read_excel(path))


def build_modeling_dataset(
    config: TrainingConfig,
    match_path: Path = DEFAULT_MATCH_PATH,
    transfer_path: Path = DEFAULT_TRANSFER_PATH,
    merged_path: Path = DEFAULT_MERGED_PATH,
) -> pd.DataFrame:
    league = LEAGUES[config.league_key]
    if not league.operational:
        raise UnsupportedLeagueError(
            f"{league.display_name} is not operational: {league.status}"
        )

    # The verified static artifact is the fastest and most reproducible default.
    if config.current_window == 10 and config.previous_window == 10:
        return load_static_modeling_dataset(merged_path)

    matches, results, transfers = SourceData.workbooks(match_path, transfer_path)
    data_config = DataConfig(
        start_year=2015,
        end_year=2025,
        previous_matches=config.previous_window,
        current_matches=config.current_window,
        league=league.understat_id,
        transfer_league=league.transfer_label,
    )
    rebuilt = DatasetMerge(data_config).merge(matches, results, transfers)
    return validate_modeling_dataset(rebuilt)


def eligible_feature_groups(data: pd.DataFrame) -> Mapping[str, tuple[str, ...]]:
    current = tuple(column for column in data.columns if column.startswith("Curr_"))
    previous = tuple(column for column in data.columns if column.startswith("Prev_"))
    transfer = tuple(
        feature for feature in ELIGIBLE_TRANSFER_FEATURES if feature in data.columns
    )
    return {
        "current": current,
        "previous": previous,
        "transfer": transfer,
    }


def load_match_counts(path: Path = DEFAULT_MATCH_PATH) -> pd.DataFrame:
    matches = pd.read_excel(path, sheet_name="Match Data", usecols=["Season", "Team"])
    return (
        matches.groupby(["Season", "Team"])
        .size()
        .rename("Total_Matches")
        .reset_index()
    )


def source_signatures(config: TrainingConfig) -> tuple[tuple[str, int, int], ...]:
    if config.current_window == 10 and config.previous_window == 10:
        return (file_signature(DEFAULT_MERGED_PATH),)
    return (
        file_signature(DEFAULT_MATCH_PATH),
        file_signature(DEFAULT_TRANSFER_PATH),
    )
