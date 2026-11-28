"""Cached data and model services used by all Streamlit pages."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from soccer_models.config import DEFAULT_TRAINING_CONFIG, TrainingConfig
from soccer_models.data import (
    DEFAULT_MATCH_PATH,
    build_modeling_dataset,
    eligible_feature_groups,
    file_signature,
    load_match_counts,
    load_static_modeling_dataset,
    source_signatures,
)
from soccer_models.training import ModelResult, train_model


MODEL_CACHE_TTL_SECONDS = 6 * 60 * 60
MODEL_CACHE_MAX_ENTRIES = 24


@st.cache_data(show_spinner=False)
def static_feature_groups() -> dict[str, tuple[str, ...]]:
    return dict(eligible_feature_groups(load_static_modeling_dataset()))


@st.cache_data(
    show_spinner=False,
    ttl=MODEL_CACHE_TTL_SECONDS,
    max_entries=MODEL_CACHE_MAX_ENTRIES,
)
def cached_dataset(
    config: TrainingConfig,
    signatures: tuple[tuple[str, int, int], ...],
) -> pd.DataFrame:
    del signatures  # Included only to invalidate the cache when source files change.
    return build_modeling_dataset(config)


def get_dataset(config: TrainingConfig) -> pd.DataFrame:
    return cached_dataset(config, source_signatures(config))


@st.cache_resource(
    show_spinner=False,
    ttl=MODEL_CACHE_TTL_SECONDS,
    max_entries=MODEL_CACHE_MAX_ENTRIES,
)
def cached_model(
    config: TrainingConfig,
    signatures: tuple[tuple[str, int, int], ...],
) -> ModelResult:
    data = cached_dataset(config, signatures)
    return train_model(data, config)


def get_model_result(config: TrainingConfig) -> ModelResult:
    return cached_model(config, source_signatures(config))


@st.cache_data(show_spinner=False)
def cached_match_counts(signature: tuple[str, int, int]) -> pd.DataFrame:
    del signature
    return load_match_counts()


def get_match_counts() -> pd.DataFrame:
    return cached_match_counts(file_signature(DEFAULT_MATCH_PATH))


def get_reference_result() -> ModelResult:
    return get_model_result(DEFAULT_TRAINING_CONFIG)
