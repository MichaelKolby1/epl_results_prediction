"""Reusable page-level Streamlit components."""

from __future__ import annotations

from html import escape
from typing import Iterable

import streamlit as st

from soccer_models.config import DashboardConfig, LEAGUES, season_label

from .config import APP_CODENAME, APP_SUBTITLE


def page_header(title: str, description: str, eyebrow: str | None = None) -> None:
    st.markdown(
        f'<div class="app-eyebrow">{escape(eyebrow or APP_CODENAME)}</div>',
        unsafe_allow_html=True,
    )
    st.title(title)
    st.markdown(
        f'<div class="app-subtitle">{escape(description)}</div>',
        unsafe_allow_html=True,
    )


def configuration_chips(config: DashboardConfig) -> None:
    training = config.training
    league = LEAGUES[training.league_key]
    chips = [
        league.display_name,
        season_label(config.evaluation_season),
        training.algorithm,
        f"{len(training.model_features)} predictors",
        f"Current window: {training.current_window} matches",
        f"Previous window: {training.previous_window} matches",
    ]
    html = "".join(
        f'<span class="config-chip">{escape(str(chip))}</span>' for chip in chips
    )
    st.markdown(html, unsafe_allow_html=True)


def evaluation_set_label(value: str) -> str:
    """Return a concise user-facing label for a prediction's evaluation source."""
    labels = {
        "Test": "Test",
        "Season-held-out development": "Development Validation",
    }
    return labels.get(value, value.replace("_", " ").title())


def metric_cards(items: Iterable[tuple[str, str, str | None]]) -> None:
    values = list(items)
    columns = st.columns(len(values))
    for column, (label, value, help_text) in zip(columns, values):
        column.metric(label, value, help=help_text)


def app_footer() -> None:
    st.divider()
    st.caption(
        f"{APP_CODENAME} · {APP_SUBTITLE} · Forecast positions use points "
        "ordering and do not model official tie-break procedures. Club and league marks "
        "are shown for identification only; no endorsement is implied."
    )
