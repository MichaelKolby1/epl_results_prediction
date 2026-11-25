"""Configuration, league metadata, and predictor presets."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Iterable


DEVELOPMENT_SEASONS = tuple(range(2016, 2023))
TEST_SEASONS = tuple(range(2023, 2026))
MODEL_SEASONS = DEVELOPMENT_SEASONS + TEST_SEASONS
ALGORITHMS = ("Elastic Net", "Ridge", "Lasso")


@dataclass(frozen=True)
class LeagueDefinition:
    key: str
    display_name: str
    understat_id: str
    transfer_label: str
    transfer_folder: str
    operational: bool = False
    status: str = (
        "Understat, the external match-data source, is unavailable and is returning "
        "a maintenance page instead of historical match data. This is an upstream "
        "data-source outage, not a dashboard pipeline failure. Transfer data and club "
        "assets are already staged for 2015/16-2025/26; model training can be enabled "
        "after the required match data is available and validated."
    )


LEAGUES = {
    "premier_league": LeagueDefinition(
        key="premier_league",
        display_name="Premier League",
        understat_id="EPL",
        transfer_label="Premier League",
        transfer_folder="premier_league",
        operational=True,
        status="Operational with the bundled 2015/16-2025/26 data snapshot.",
    ),
    "la_liga": LeagueDefinition(
        "la_liga", "La Liga", "La_liga", "La Liga", "la_liga"
    ),
    "bundesliga": LeagueDefinition(
        "bundesliga", "Bundesliga", "Bundesliga", "Bundesliga", "bundesliga"
    ),
    "serie_a": LeagueDefinition(
        "serie_a", "Serie A", "Serie_A", "Serie A", "serie_a"
    ),
    "ligue_1": LeagueDefinition(
        "ligue_1", "Ligue 1", "Ligue_1", "Ligue 1", "ligue_1"
    ),
}


DEFAULT_CURRENT_FEATURES = (
    "Curr_Avg_Win_Percentage",
    "Curr_Avg_Draw_Percentage",
    "Curr_Avg_Goals",
    "Curr_Avg_SOT",
    "Curr_Avg_Opp_Goals",
    "Curr_Avg_Opp_SOT",
    "Curr_Avg_xG",
    "Curr_Avg_xGA",
    "Curr_Avg_Deep",
    "Curr_Avg_Deep_Allowed",
    "Curr_Points",
)

DEFAULT_PREVIOUS_FEATURES = (
    "Prev_Total_Points",
    "Prev_Avg_Goals",
    "Prev_Avg_SOT",
    "Prev_Avg_Opp_Goals",
    "Prev_Avg_Opp_SOT",
    "Prev_Avg_xG",
    "Prev_Avg_xGA",
    "Prev_Points",
)

DEFAULT_TRANSFER_FEATURES = (
    "Fee_Spending",
    "Fee_Earnings",
    "Permanent_In_Count",
    "Permanent_Out_Count",
)

ELIGIBLE_TRANSFER_FEATURES = (
    "Fee_Spending",
    "Fee_Earnings",
    "Net_Spending",
    "Permanent_In_Count",
    "Permanent_Out_Count",
    "Loan_In_Count",
    "Loan_Out_Count",
    "Average_Age_In",
)

PRESET_NAMES = ("Experiment A", "Experiment B", "Experiment C", "Custom")


def preset_components(name: str) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...], bool]:
    if name == "Experiment A":
        return DEFAULT_CURRENT_FEATURES, (), (), False
    if name == "Experiment B":
        return DEFAULT_CURRENT_FEATURES, DEFAULT_PREVIOUS_FEATURES, (), True
    if name == "Experiment C":
        return (
            DEFAULT_CURRENT_FEATURES,
            DEFAULT_PREVIOUS_FEATURES,
            DEFAULT_TRANSFER_FEATURES,
            True,
        )
    raise ValueError(f"No fixed components exist for preset {name!r}.")


def infer_preset(
    current: Iterable[str],
    previous: Iterable[str],
    transfer: Iterable[str],
    include_promoted: bool,
) -> str:
    candidate = (tuple(current), tuple(previous), tuple(transfer), include_promoted)
    for name in PRESET_NAMES[:-1]:
        if candidate == preset_components(name):
            return name
    return "Custom"


@dataclass(frozen=True)
class TrainingConfig:
    league_key: str = "premier_league"
    algorithm: str = "Elastic Net"
    current_window: int = 10
    previous_window: int = 10
    current_features: tuple[str, ...] = DEFAULT_CURRENT_FEATURES
    previous_features: tuple[str, ...] = DEFAULT_PREVIOUS_FEATURES
    transfer_features: tuple[str, ...] = DEFAULT_TRANSFER_FEATURES
    include_promoted: bool = True

    def __post_init__(self) -> None:
        if self.league_key not in LEAGUES:
            raise ValueError(f"Unknown league key: {self.league_key}")
        if self.algorithm not in ALGORITHMS:
            raise ValueError(f"Unknown algorithm: {self.algorithm}")
        if not 5 <= self.current_window <= 20:
            raise ValueError("Current-season window must be between 5 and 20.")
        if not 5 <= self.previous_window <= 20:
            raise ValueError("Previous-season window must be between 5 and 20.")
        if not self.model_features:
            raise ValueError("Select at least one predictor.")

    @property
    def model_features(self) -> tuple[str, ...]:
        features = (
            tuple(self.current_features)
            + tuple(self.previous_features)
            + tuple(self.transfer_features)
        )
        if self.include_promoted:
            features += ("Promoted",)
        return tuple(dict.fromkeys(features))

    @property
    def preset(self) -> str:
        return infer_preset(
            self.current_features,
            self.previous_features,
            self.transfer_features,
            self.include_promoted,
        )

    def with_algorithm(self, algorithm: str) -> "TrainingConfig":
        return replace(self, algorithm=algorithm)


@dataclass(frozen=True)
class DashboardConfig:
    training: TrainingConfig = TrainingConfig()
    evaluation_season: int = 2025

    def __post_init__(self) -> None:
        if self.evaluation_season not in MODEL_SEASONS:
            raise ValueError("Evaluation season must be available in the modeling sample.")


DEFAULT_TRAINING_CONFIG = TrainingConfig()
DEFAULT_DASHBOARD_CONFIG = DashboardConfig()


def redundancy_warnings(features: Iterable[str]) -> list[str]:
    selected = set(features)
    warnings: list[str] = []
    redundant_groups = [
        (
            {
                "Curr_Avg_Win_Percentage",
                "Curr_Avg_Draw_Percentage",
                "Curr_Avg_Loss_Percentage",
            },
            "Current win, draw, and loss probabilities sum to one.",
        ),
        (
            {
                "Prev_Avg_Win_Percentage",
                "Prev_Avg_Draw_Percentage",
                "Prev_Avg_Loss_Percentage",
            },
            "Previous-season win, draw, and loss probabilities sum to one.",
        ),
        (
            {"Fee_Spending", "Fee_Earnings", "Net_Spending"},
            "Net spending is calculated from spending and earnings.",
        ),
    ]
    for group, message in redundant_groups:
        if group.issubset(selected):
            warnings.append(message)
    return warnings


def season_label(season: int) -> str:
    return f"{season}/{str(season + 1)[-2:]}"
