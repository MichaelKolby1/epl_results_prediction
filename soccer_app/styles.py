"""Shared Streamlit and Plotly styling."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from .config import COLORS


def apply_app_styles() -> None:
    st.markdown(
        f"""
        <style>
        .stApp {{ background: {COLORS['background']}; }}
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #0c1b2a 0%, #08131f 100%);
            border-right: 1px solid rgba(76, 154, 255, 0.16);
        }}
        .block-container {{ max-width: 1480px; padding-top: 2rem; padding-bottom: 4rem; }}
        h1, h2, h3 {{ letter-spacing: -0.025em; }}
        .pitchiq-eyebrow {{
            color: {COLORS['green']}; font-size: .78rem; font-weight: 800;
            letter-spacing: .14em; text-transform: uppercase; margin-bottom: .35rem;
        }}
        .pitchiq-subtitle {{ color: {COLORS['muted']}; font-size: 1.02rem; margin-top: -.5rem; }}
        .config-chip {{
            display: inline-block; margin: .2rem .35rem .2rem 0; padding: .3rem .65rem;
            border-radius: 999px; background: rgba(57,217,138,.10);
            border: 1px solid rgba(57,217,138,.28); color: #bff5da; font-size: .78rem;
        }}
        [data-testid="stMetric"] {{
            background: linear-gradient(145deg, {COLORS['surface']} 0%, {COLORS['surface_alt']} 100%);
            border: 1px solid rgba(76,154,255,.18); border-radius: 14px;
            padding: 1rem 1.05rem; box-shadow: 0 10px 30px rgba(0,0,0,.16);
        }}
        [data-testid="stMetricLabel"] {{ color: {COLORS['muted']}; }}
        [data-testid="stMetricValue"] {{ color: {COLORS['text']}; }}
        div[data-testid="stDataFrame"] {{
            border: 1px solid rgba(76,154,255,.16); border-radius: 12px; overflow: hidden;
        }}
        .method-note {{
            background: rgba(76,154,255,.08); border-left: 3px solid {COLORS['blue']};
            padding: .75rem 1rem; border-radius: 0 10px 10px 0; color: #c8d7e5;
        }}
        .club-badge {{
            width: 64px; height: 64px; border-radius: 18px; display: flex;
            align-items: center; justify-content: center; font-size: 1.35rem;
            font-weight: 800; color: {COLORS['background']};
            background: linear-gradient(135deg, {COLORS['green']}, {COLORS['blue']});
        }}
        .status-operational {{ color: {COLORS['green']}; font-weight: 700; }}
        .status-roadmap {{ color: {COLORS['amber']}; font-weight: 700; }}
        button[kind="primary"] {{ font-weight: 750; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_figure(figure: go.Figure, height: int | None = None) -> go.Figure:
    figure.update_layout(
        template="plotly_dark",
        paper_bgcolor=COLORS["background"],
        plot_bgcolor=COLORS["surface"],
        font={"color": COLORS["text"], "family": "Inter, Segoe UI, sans-serif"},
        title={"font": {"size": 20}},
        legend={"bgcolor": "rgba(0,0,0,0)"},
        margin={"l": 20, "r": 20, "t": 62, "b": 30},
        hoverlabel={"bgcolor": COLORS["surface_alt"], "font_color": COLORS["text"]},
    )
    figure.update_xaxes(gridcolor=COLORS["grid"], zerolinecolor=COLORS["grid"])
    figure.update_yaxes(gridcolor=COLORS["grid"], zerolinecolor=COLORS["grid"])
    if height is not None:
        figure.update_layout(height=height)
    return figure
