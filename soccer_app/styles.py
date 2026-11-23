"""Shared Streamlit and Plotly styling."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from .config import COLORS


PLOTLY_CONFIG = {
    "displayModeBar": False,
    "scrollZoom": False,
    "doubleClick": False,
}


def apply_app_styles() -> None:
    st.markdown(
        f"""
        <style>
        .stApp {{ background: {COLORS['background']}; }}
        .stApp::before {{
            content: ""; position: fixed; inset: 5rem 2.5% 2rem; z-index: 0;
            pointer-events: none; border: 1px solid rgba(57,217,138,.10);
            border-radius: 26px; opacity: .55;
            background-image:
                linear-gradient(90deg, transparent calc(50% - 1px), rgba(57,217,138,.10) 50%, transparent calc(50% + 1px)),
                radial-gradient(circle at 50% 50%, transparent 0 92px, rgba(57,217,138,.10) 93px 94px, transparent 95px),
                repeating-linear-gradient(90deg, rgba(57,217,138,.018) 0 9%, transparent 9% 18%);
        }}
        [data-testid="stSidebar"] {{ display: none; }}
        [data-testid="stHeader"] {{ background: {COLORS['background']}; }}
        .block-container {{
            position: relative; z-index: 1; max-width: 1480px;
            padding-top: 4rem; padding-bottom: 4rem;
        }}
        h1, h2, h3 {{ letter-spacing: -0.025em; color: {COLORS['text']}; }}
        .app-eyebrow {{
            color: {COLORS['green']}; font-size: .78rem; font-weight: 800;
            letter-spacing: .14em; text-transform: uppercase; margin-bottom: .35rem;
        }}
        .app-subtitle {{
            color: {COLORS['muted']}; font-size: 1.02rem; margin-top: -.5rem; margin-bottom: .8rem;
        }}
        .dashboard-overview {{
            margin: .9rem 0 1.25rem; padding: 1.05rem 1.15rem; border-radius: 16px;
            background: linear-gradient(135deg, rgba(57,217,138,.08), rgba(76,154,255,.09));
            border: 1px solid rgba(76,154,255,.19);
        }}
        .dashboard-overview > p {{
            max-width: 1050px; margin: 0 0 .85rem; color: {COLORS['text']};
            font-size: 1.02rem; line-height: 1.6;
        }}
        .dashboard-overview-grid {{
            display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .65rem;
        }}
        .dashboard-overview-grid div {{
            display: flex; flex-direction: column; gap: .18rem; padding: .65rem .75rem;
            border-radius: 10px; background: rgba(8,19,31,.45);
        }}
        .dashboard-overview-grid strong {{ color: {COLORS['green']}; font-size: .88rem; }}
        .dashboard-overview-grid span {{ color: {COLORS['muted']}; font-size: .82rem; line-height: 1.4; }}
        .configuration-instructions {{
            color: {COLORS['muted']}; font-size: .92rem; line-height: 1.5;
            margin: -.2rem 0 .75rem;
        }}
        .configuration-defaults {{
            margin: .15rem 0 .85rem; padding: .55rem .7rem; border-radius: 9px;
            color: {COLORS['muted']}; background: rgba(76,154,255,.07);
            border-left: 3px solid {COLORS['blue']}; font-size: .85rem;
        }}
        .configuration-defaults strong {{ color: {COLORS['text']}; }}
        .config-chip {{
            display: inline-block; margin: .2rem .35rem .2rem 0; padding: .3rem .65rem;
            border-radius: 999px; background: rgba(57,217,138,.10);
            border: 1px solid rgba(57,217,138,.28); color: #bff5da;
            font-size: .78rem; font-weight: 650;
        }}
        [data-testid="stMetric"] {{
            background: linear-gradient(145deg, {COLORS['surface']} 0%, {COLORS['surface_alt']} 100%);
            border: 1px solid rgba(76,154,255,.18); border-top: 4px solid {COLORS['green']};
            border-radius: 18px; padding: 1.15rem 1.2rem;
            box-shadow: 0 10px 30px rgba(0,0,0,.18);
        }}
        [data-testid="stMetricLabel"] {{ color: {COLORS['muted']}; }}
        [data-testid="stMetricValue"] {{ color: {COLORS['text']}; }}
        div[data-testid="stDataFrame"] {{
            border: 1px solid rgba(76,154,255,.16); border-radius: 12px; overflow: hidden;
        }}
        .club-badge {{
            width: 76px; height: 76px; object-fit: contain; padding: 8px;
            border-radius: 18px; background: #f8fafc; border: 1px solid rgba(76,154,255,.20);
            box-shadow: 0 8px 22px rgba(0,0,0,.18);
        }}
        .status-operational {{ color: {COLORS['green']}; font-weight: 700; }}
        .status-roadmap {{ color: {COLORS['amber']}; font-weight: 700; }}
        button[kind="primary"] {{ font-weight: 750; }}
        [data-testid="stTabs"] [data-baseweb="tab-list"] {{
            gap: .35rem; background: {COLORS['surface']}; padding: .45rem; border-radius: 14px;
            box-shadow: 0 6px 22px rgba(0,0,0,.16); position: static;
        }}
        [data-testid="stTabs"] [data-baseweb="tab"] {{
            border-radius: 10px; padding: .65rem 1rem; font-weight: 700;
        }}
        .st-key-active_page {{
            margin: 0 0 1.1rem; padding: .42rem; border-radius: 14px;
            background: {COLORS['surface']}; border: 1px solid rgba(76,154,255,.16);
            box-shadow: 0 6px 22px rgba(0,0,0,.16);
        }}
        .st-key-active_page [data-testid="stSegmentedControl"] button {{
            min-height: 2.75rem; font-weight: 760;
        }}
        .league-grid {{
            display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: .65rem; margin: .55rem 0 1.15rem;
        }}
        .league-card {{
            display: flex; min-height: 108px; flex-direction: column; align-items: center;
            justify-content: center; gap: .32rem; padding: .6rem; text-align: center;
            border-radius: 13px; background: {COLORS['surface']};
            border: 1px solid rgba(76,154,255,.18);
        }}
        .league-card img {{
            width: 68px; height: 44px; object-fit: contain; padding: .25rem;
            border-radius: 8px; background: #f8fafc;
        }}
        .league-card strong {{ color: {COLORS['text']}; font-size: .82rem; }}
        .league-card span {{ font-size: .65rem; font-weight: 750; }}
        .league-ready {{ color: {COLORS['green']}; }}
        .league-roadmap {{ color: {COLORS['amber']}; }}
        .league-logo-fallback {{
            display: grid; place-items: center; width: 68px; height: 44px;
            border-radius: 8px; background: {COLORS['surface_alt']};
            color: {COLORS['muted']}; font-size: .58rem;
        }}
        .configuration-summary {{ display: flex; flex-direction: column; }}
        .summary-row {{
            display: flex; flex-direction: column; gap: .2rem; padding: .72rem 0;
            border-bottom: 1px solid rgba(158,177,195,.15);
        }}
        .summary-row span {{
            color: {COLORS['muted']}; font-size: .69rem; font-weight: 750;
            letter-spacing: .055em; text-transform: uppercase;
        }}
        .summary-row strong {{ color: {COLORS['text']}; font-size: .89rem; line-height: 1.35; }}
        .summary-status {{
            margin-top: .9rem; padding: .65rem .75rem; border-radius: 10px;
            text-align: center; font-size: .78rem; font-weight: 800;
        }}
        .summary-ready {{ color: {COLORS['green']}; background: rgba(57,217,138,.10); }}
        .summary-pending {{ color: {COLORS['amber']}; background: rgba(255,184,77,.10); }}
        .st-key-run_model_action button {{
            min-height: 3.8rem; margin-top: .85rem; border-radius: 12px;
            font-size: 1.05rem; font-weight: 850;
            box-shadow: 0 10px 24px rgba(57,217,138,.18);
        }}
        .st-key-view_league_forecast button {{
            min-height: 3.35rem; border-radius: 12px; font-size: .98rem;
            font-weight: 850; box-shadow: 0 10px 24px rgba(57,217,138,.16);
        }}
        .training-framework {{
            margin: .9rem 0 1.2rem; padding: 1rem 1.1rem; border-radius: 16px;
            background: linear-gradient(135deg, rgba(76,154,255,.10), rgba(57,217,138,.07));
            border: 1px solid rgba(76,154,255,.22);
        }}
        .training-framework-heading {{ display: flex; flex-direction: column; gap: .2rem; margin-bottom: .8rem; }}
        .training-framework-heading span {{
            color: {COLORS['green']}; font-size: .76rem; font-weight: 850;
            letter-spacing: .09em; text-transform: uppercase;
        }}
        .training-framework-heading strong {{ color: {COLORS['text']}; font-size: 1.12rem; }}
        .training-framework-grid {{
            display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .55rem;
        }}
        .training-framework-grid div {{
            display: flex; flex-direction: column; gap: .2rem; padding: .65rem .7rem;
            border-radius: 10px; background: rgba(8,19,31,.5);
        }}
        .training-framework-grid span {{ color: {COLORS['muted']}; font-size: .76rem; }}
        .training-framework-grid strong {{ color: {COLORS['text']}; font-size: .9rem; line-height: 1.4; }}
        .training-framework p {{ color: {COLORS['muted']}; font-size: .82rem; margin: .7rem 0 0; }}
        .diagnostic-guidance {{
            margin: .55rem 0 1rem; padding: .9rem 1rem; border-radius: 13px;
            background: rgba(76,154,255,.08); border-left: 3px solid {COLORS['blue']};
        }}
        .diagnostic-guidance > strong {{ color: {COLORS['text']}; font-size: .98rem; }}
        .diagnostic-guidance p {{ color: {COLORS['muted']}; margin: .25rem 0 .45rem; font-size: .86rem; }}
        .diagnostic-guidance ul {{ color: #c8d7e5; margin: .2rem 0 0; padding-left: 1.15rem; }}
        .diagnostic-guidance li {{ margin: .2rem 0; font-size: .82rem; line-height: 1.4; }}
        @media (max-width: 900px) {{
            .dashboard-overview-grid {{ grid-template-columns: 1fr; }}
            .league-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
            .training-framework-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
        }}
        .league-hero {{
            display: flex; align-items: center; gap: 1.1rem; background: #37003c;
            border-radius: 20px; padding: 1.2rem 1.5rem; color: white; margin: .8rem 0 1rem;
        }}
        .league-hero img {{
            width: 125px; height: 72px; object-fit: contain; filter: brightness(0) invert(1);
        }}
        .league-hero h2 {{ color: white; margin: 0; }}
        .league-hero p {{ color: #eaddeb; margin: .2rem 0 0; }}
        .forecast-table-wrap {{
            background: {COLORS['surface']}; color: {COLORS['text']};
            border-radius: 22px; padding: .7rem 1.4rem;
            border: 1px solid rgba(76,154,255,.18); overflow-x: auto;
        }}
        .forecast-table {{
            width: 100%; min-width: 880px; border-collapse: collapse; color: {COLORS['text']};
        }}
        .forecast-table th {{
            color: {COLORS['muted']}; font-size: .78rem; font-weight: 750;
            text-align: left; padding: .9rem .75rem; white-space: nowrap;
        }}
        .forecast-table td {{
            min-height: 64px; padding: .75rem; border-top: 1px solid rgba(158,177,195,.18);
            vertical-align: middle; white-space: nowrap;
        }}
        .forecast-table tbody tr:hover {{ background: rgba(76,154,255,.07); }}
        .forecast-team {{ display: flex; align-items: center; gap: .8rem; font-weight: 720; }}
        .forecast-team img {{ width: 38px; height: 38px; object-fit: contain; }}
        .forecast-rank {{ font-size: 1.05rem; font-weight: 800; color: {COLORS['green']}; }}
        .forecast-points {{ font-size: 1.05rem; font-weight: 800; }}
        .input-card {{
            background: {COLORS['surface']}; border: 1px solid rgba(76,154,255,.18); border-radius: 16px;
            padding: 1rem 1.1rem; min-height: 180px; box-shadow: 0 8px 22px rgba(0,0,0,.14);
        }}
        .input-card h4 {{ margin: 0 0 .65rem; color: {COLORS['green']}; }}
        .input-line {{
            display: flex; justify-content: space-between; gap: 1rem; padding: .35rem 0;
            border-bottom: 1px solid rgba(158,177,195,.15);
        }}
        .input-line:last-child {{ border-bottom: 0; }}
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
        hoverlabel={"bgcolor": COLORS["surface"], "font_color": COLORS["text"]},
        dragmode=False,
    )
    figure.update_xaxes(
        gridcolor=COLORS["grid"], zerolinecolor=COLORS["grid"], fixedrange=True
    )
    figure.update_yaxes(
        gridcolor=COLORS["grid"], zerolinecolor=COLORS["grid"], fixedrange=True
    )
    if height is not None:
        figure.update_layout(height=height)
    return figure
