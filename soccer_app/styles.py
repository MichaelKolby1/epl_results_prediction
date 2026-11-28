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
        .stApp *, .stApp *::before, .stApp *::after {{ box-sizing: border-box; }}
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
            width: 100%; padding-top: 3.25rem; padding-bottom: 3rem;
        }}
        h1, h2, h3 {{ letter-spacing: -0.025em; color: {COLORS['text']}; }}
        h1, h2, h3, h4, p, span, strong {{ overflow-wrap: anywhere; }}
        img {{ max-width: 100%; }}
        .app-eyebrow {{
            color: {COLORS['green']}; font-size: .78rem; font-weight: 800;
            letter-spacing: .14em; text-transform: uppercase; margin-bottom: .35rem;
        }}
        .app-subtitle {{
            color: {COLORS['muted']}; font-size: 1.02rem; margin-top: -.5rem; margin-bottom: .55rem;
        }}
        .dashboard-overview {{
            margin: .65rem 0 1rem; padding: .85rem 1rem; border-radius: 14px;
            background: linear-gradient(135deg, rgba(57,217,138,.08), rgba(76,154,255,.09));
            border: 1px solid rgba(76,154,255,.19);
        }}
        .dashboard-overview > p {{
            max-width: 1050px; margin: 0 0 .65rem; color: {COLORS['text']};
            font-size: 1rem; line-height: 1.5;
        }}
        .dashboard-overview-grid {{
            display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .65rem;
        }}
        .dashboard-overview-grid div {{
            display: flex; flex-direction: column; gap: .15rem; padding: .5rem .65rem;
            border-radius: 10px; background: rgba(8,19,31,.45);
        }}
        .dashboard-overview-grid strong {{ color: {COLORS['green']}; font-size: .88rem; }}
        .dashboard-overview-grid span {{ color: {COLORS['muted']}; font-size: .82rem; line-height: 1.4; }}
        .configuration-instructions {{
            color: {COLORS['muted']}; font-size: .92rem; line-height: 1.5;
            margin: -.2rem 0 .55rem;
        }}
        .configuration-guide {{
            margin: .2rem 0 .65rem; padding: .7rem .8rem; border-radius: 11px;
            background: rgba(57,217,138,.07); border: 1px solid rgba(57,217,138,.18);
        }}
        .configuration-guide strong {{ color: {COLORS['text']}; font-size: .9rem; }}
        .configuration-guide ol {{
            display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: .25rem 1.25rem; margin: .45rem 0 0; padding-left: 1.2rem;
            color: {COLORS['muted']};
        }}
        .configuration-guide li {{ font-size: .82rem; line-height: 1.4; padding-left: .1rem; }}
        .configuration-guide b {{ color: {COLORS['text']}; }}
        .configuration-defaults {{
            margin: .1rem 0 .65rem; padding: .45rem .65rem; border-radius: 9px;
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
            border-radius: 15px; padding: .9rem 1rem;
            box-shadow: 0 8px 24px rgba(0,0,0,.16);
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
            overflow-x: auto; overscroll-behavior-inline: contain; scrollbar-width: thin;
        }}
        [data-testid="stTabs"] [data-baseweb="tab"] {{
            flex: 0 0 auto; border-radius: 10px; padding: .65rem 1rem; font-weight: 700;
            white-space: nowrap;
        }}
        .st-key-active_page {{
            margin: 0 0 .8rem; padding: .35rem; border-radius: 13px;
            background: {COLORS['surface']}; border: 1px solid rgba(76,154,255,.16);
            box-shadow: 0 6px 22px rgba(0,0,0,.16);
        }}
        .st-key-active_page [data-testid="stSegmentedControl"] button {{
            min-height: 2.5rem; font-weight: 760;
        }}
        .st-key-active_page [data-testid="stSegmentedControl"] {{
            max-width: 100%; overflow-x: auto; overscroll-behavior-inline: contain;
            scrollbar-width: thin;
        }}
        [data-testid="stSegmentedControl"] {{
            max-width: 100%; overflow-x: auto; overscroll-behavior-inline: contain;
            scrollbar-width: thin;
        }}
        [data-testid="stSegmentedControl"] button {{ flex: 0 0 auto; white-space: nowrap; }}
        .st-key-active_page [data-testid="stSegmentedControl"] button {{
            flex: 0 0 auto; white-space: nowrap;
        }}
        [data-testid="stPlotlyChart"], [data-testid="stDataFrame"],
        [data-testid="stTable"], [data-testid="stSelectbox"],
        [data-testid="stMultiSelect"] {{ min-width: 0; max-width: 100%; }}
        [data-testid="stPlotlyChart"] > div {{ max-width: 100%; }}
        [data-testid="stHorizontalBlock"] {{ min-width: 0; }}
        [data-testid="column"] {{ min-width: 0; }}
        .league-grid {{
            display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: .55rem; margin: .4rem 0 .9rem;
        }}
        .league-card {{
            display: flex; min-height: 92px; flex-direction: column; align-items: center;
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
            display: flex; flex-direction: column; gap: .15rem; padding: .55rem 0;
            border-bottom: 1px solid rgba(158,177,195,.15);
        }}
        .summary-row span {{
            color: {COLORS['muted']}; font-size: .69rem; font-weight: 750;
            letter-spacing: .055em; text-transform: uppercase;
        }}
        .summary-row strong {{ color: {COLORS['text']}; font-size: .89rem; line-height: 1.35; }}
        .summary-status {{
            margin-top: .65rem; padding: .55rem .7rem; border-radius: 10px;
            text-align: center; font-size: .78rem; font-weight: 800;
        }}
        .summary-ready {{ color: {COLORS['green']}; background: rgba(57,217,138,.10); }}
        .summary-pending {{ color: {COLORS['amber']}; background: rgba(255,184,77,.10); }}
        .st-key-run_model_action button {{
            min-height: 3.35rem; margin-top: .65rem; border-radius: 12px;
            font-size: 1.05rem; font-weight: 850;
            box-shadow: 0 10px 24px rgba(57,217,138,.18);
        }}
        .st-key-view_league_forecast button {{
            min-height: 3.35rem; border-radius: 12px; font-size: .98rem;
            font-weight: 850; box-shadow: 0 10px 24px rgba(57,217,138,.16);
        }}
        .training-framework {{
            margin: .65rem 0 .9rem; padding: .8rem .9rem; border-radius: 14px;
            background: linear-gradient(135deg, rgba(76,154,255,.10), rgba(57,217,138,.07));
            border: 1px solid rgba(76,154,255,.22);
        }}
        .training-framework-heading {{ display: flex; flex-direction: column; gap: .15rem; margin-bottom: .6rem; }}
        .training-framework-heading span {{
            color: {COLORS['green']}; font-size: .76rem; font-weight: 850;
            letter-spacing: .09em; text-transform: uppercase;
        }}
        .training-framework-heading strong {{ color: {COLORS['text']}; font-size: 1.12rem; }}
        .training-framework-grid {{
            display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .55rem;
        }}
        .training-framework-grid div {{
            display: flex; flex-direction: column; gap: .15rem; padding: .55rem .65rem;
            border-radius: 10px; background: rgba(8,19,31,.5);
        }}
        .training-framework-grid span {{ color: {COLORS['muted']}; font-size: .76rem; }}
        .training-framework-grid strong {{ color: {COLORS['text']}; font-size: .9rem; line-height: 1.4; }}
        .training-framework p {{ color: {COLORS['muted']}; font-size: .82rem; margin: .5rem 0 0; }}
        .diagnostic-guidance {{
            margin: .45rem 0 .75rem; padding: .7rem .85rem; border-radius: 12px;
            background: rgba(76,154,255,.08); border-left: 3px solid {COLORS['blue']};
        }}
        .diagnostic-guidance > strong {{ color: {COLORS['text']}; font-size: .98rem; }}
        .diagnostic-guidance p {{ color: {COLORS['muted']}; margin: .25rem 0 .45rem; font-size: .86rem; }}
        .diagnostic-guidance ul {{ color: #c8d7e5; margin: .2rem 0 0; padding-left: 1.15rem; }}
        .diagnostic-guidance li {{ margin: .2rem 0; font-size: .82rem; line-height: 1.4; }}
        @media (max-width: 1100px) {{
            .block-container {{ padding-left: 1.5rem; padding-right: 1.5rem; }}
            .st-key-active_page [data-testid="stSegmentedControl"] button {{ min-width: 10.5rem; }}
        }}
        @media (max-width: 900px) {{
            .dashboard-overview-grid {{ grid-template-columns: 1fr; }}
            .configuration-guide ol {{ grid-template-columns: 1fr; }}
            .league-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
            .training-framework-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
        }}
        .league-hero {{
            display: flex; align-items: center; gap: 1.1rem; background: #37003c;
            border-radius: 18px; padding: .9rem 1.2rem; color: white; margin: .6rem 0 .8rem;
        }}
        .league-hero img {{
            width: 125px; height: 72px; object-fit: contain; filter: brightness(0) invert(1);
        }}
        .league-hero h2 {{ color: white; margin: 0; }}
        .league-hero p {{ color: #eaddeb; margin: .2rem 0 0; }}
        .forecast-table-wrap {{
            background: {COLORS['surface']}; color: {COLORS['text']};
            border-radius: 18px; padding: .55rem 1.05rem;
            border: 1px solid rgba(76,154,255,.18); overflow-x: auto;
        }}
        .forecast-table {{
            width: 100%; min-width: 880px; border-collapse: collapse; color: {COLORS['text']};
        }}
        .forecast-table th {{
            color: {COLORS['muted']}; font-size: .78rem; font-weight: 750;
            text-align: left; padding: .7rem .65rem; white-space: nowrap;
        }}
        .forecast-table td {{
            min-height: 56px; padding: .6rem .65rem; border-top: 1px solid rgba(158,177,195,.18);
            vertical-align: middle; white-space: nowrap;
        }}
        .forecast-table tbody tr:hover {{ background: rgba(76,154,255,.07); }}
        .forecast-team {{ display: flex; align-items: center; gap: .8rem; font-weight: 720; }}
        .forecast-team img {{ width: 38px; height: 38px; object-fit: contain; }}
        .forecast-rank {{ font-size: 1.05rem; font-weight: 800; color: {COLORS['green']}; }}
        .forecast-points {{ font-size: 1.05rem; font-weight: 800; }}
        .input-card {{
            background: {COLORS['surface']}; border: 1px solid rgba(76,154,255,.18); border-radius: 16px;
            padding: .85rem .95rem; min-height: 155px; box-shadow: 0 8px 22px rgba(0,0,0,.14);
        }}
        .input-card h4 {{ margin: 0 0 .65rem; color: {COLORS['green']}; }}
        .input-line {{
            display: flex; justify-content: space-between; gap: 1rem; padding: .35rem 0;
            border-bottom: 1px solid rgba(158,177,195,.15);
        }}
        .input-line:last-child {{ border-bottom: 0; }}
        .configuration-title-hero {{
            position: relative;
            min-height: 210px; margin: 0 0 .75rem; padding: 1.65rem 1.9rem;
            display: flex; align-items: center; overflow: hidden;
            width: 100%; box-sizing: border-box;
            border-radius: 18px; border: 1px solid rgba(76,154,255,.18);
            background: #08131f;
            box-shadow: 0 10px 26px rgba(0,0,0,.16);
        }}
        .configuration-title-hero::before {{
            content: ""; position: absolute; inset: -3px;
            background-image: linear-gradient(90deg, rgba(8,19,31,.98) 0%, rgba(8,19,31,.75) 47%, rgba(8,19,31,.12) 100%), var(--configuration-art);
            background-size: cover; background-position: center; background-repeat: no-repeat;
        }}
        .configuration-title-hero > div {{ position: relative; z-index: 1; max-width: 720px; }}
        .configuration-title-hero span {{
            color: {COLORS['green']}; font-size: .78rem; font-weight: 800;
            letter-spacing: .14em; text-transform: uppercase;
        }}
        .configuration-title-hero h1 {{
            margin: .35rem 0 .55rem; color: {COLORS['text']};
            font-size: clamp(2rem, 4vw, 3.2rem); line-height: 1.05;
        }}
        .configuration-title-hero p {{
            margin: 0; max-width: 620px; color: #c8d7e5; font-size: 1rem;
        }}
        .team-club-header {{
            position: relative; min-height: 132px; margin: .65rem 0 .9rem;
            display: flex; align-items: center; gap: 1.35rem; overflow: hidden;
            padding: 1.05rem 1.25rem; box-sizing: border-box;
            border-radius: 20px; border: 1px solid rgba(76,154,255,.2);
            background:
                radial-gradient(circle at 90% 15%, rgba(61,214,148,.12), transparent 31%),
                linear-gradient(135deg, #0c1b2b 0%, #10243a 58%, #0b1928 100%);
            box-shadow: 0 12px 30px rgba(0,0,0,.18);
        }}
        .team-club-crest-frame {{
            position: relative; z-index: 1; width: 98px; height: 98px; flex: 0 0 98px;
            display: grid; place-items: center; box-sizing: border-box; padding: .8rem;
            border-radius: 22px; border: 1px solid rgba(255,255,255,.7);
            background: #f8fafc; box-shadow: 0 12px 28px rgba(0,0,0,.28);
        }}
        .team-club-crest {{ width: 100%; height: 100%; object-fit: contain; }}
        .team-club-copy {{ position: relative; z-index: 1; min-width: 0; }}
        .team-club-eyebrow {{
            display: block; margin-bottom: .25rem; color: {COLORS['green']};
            font-size: .76rem; font-weight: 800; letter-spacing: .13em;
            text-transform: uppercase;
        }}
        .team-club-copy h2 {{
            margin: 0; color: {COLORS['text']}; font-size: clamp(2rem, 4vw, 2.65rem);
            line-height: 1.05; letter-spacing: -.025em;
        }}
        .team-result-subheader {{
            display: inline-flex; align-items: center; gap: .7rem; margin-top: .7rem;
            padding: .45rem .72rem; border-radius: 999px;
            border: 1px solid rgba(158,177,195,.2); background: rgba(5,14,24,.48);
            color: #c8d7e5; font-size: .88rem; font-weight: 650;
        }}
        .team-result-subheader i {{
            width: 4px; height: 4px; flex: 0 0 4px; border-radius: 50%;
            background: {COLORS['green']};
        }}
        @media (max-width: 800px) {{
            .configuration-title-hero {{
                min-height: 195px; padding: 1.2rem;
            }}
            .team-club-header {{ min-height: 130px; padding: 1rem; gap: .9rem; }}
            .team-club-crest-frame {{ width: 82px; height: 82px; flex-basis: 82px; padding: .55rem; }}
            .team-result-subheader {{ align-items: flex-start; flex-direction: column; gap: .15rem; border-radius: 12px; }}
            .team-result-subheader i {{ display: none; }}
        }}
        @media (max-width: 700px) {{
            .stApp::before {{ inset: 4.25rem .5rem 1rem; border-radius: 18px; }}
            .block-container {{ padding: 3.2rem .8rem 2.25rem; }}
            [data-testid="stHorizontalBlock"] {{ flex-wrap: wrap !important; gap: .75rem !important; }}
            [data-testid="stHorizontalBlock"] > [data-testid="column"] {{
                flex: 1 1 100% !important; width: 100% !important;
            }}
            [data-testid="stMetric"] {{ padding: .9rem 1rem; border-radius: 14px; }}
            [data-testid="stMetricValue"] {{ font-size: clamp(1.5rem, 8vw, 2rem); }}
            [data-testid="stTabs"] [data-baseweb="tab-list"] {{ border-radius: 11px; padding: .35rem; }}
            [data-testid="stTabs"] [data-baseweb="tab"] {{ padding: .55rem .8rem; }}
            .st-key-active_page {{ margin-bottom: .6rem; padding: .32rem; border-radius: 11px; }}
            .st-key-active_page [data-testid="stSegmentedControl"] button {{ min-width: 9.5rem; min-height: 2.55rem; }}
            .dashboard-overview, .training-framework, .diagnostic-guidance {{ padding: .75rem; }}
            .league-hero {{ align-items: flex-start; flex-direction: column; padding: 1rem; border-radius: 16px; }}
            .league-hero img {{ width: 100px; height: 56px; }}
            .forecast-table-wrap {{ padding: .5rem .65rem; border-radius: 16px; }}
            .input-card {{ min-height: 0; padding: .8rem; }}
            .configuration-title-hero {{ min-height: 190px; padding: 1.05rem; border-radius: 15px; }}
            .configuration-title-hero::before {{ background-position: 60% center; }}
            .configuration-title-hero h1 {{ font-size: clamp(1.75rem, 8vw, 2.25rem); }}
            .configuration-title-hero p {{ font-size: .94rem; line-height: 1.5; }}
            .team-club-copy h2 {{ font-size: clamp(1.7rem, 8vw, 2.15rem); }}
            .team-result-subheader {{ max-width: 100%; font-size: .82rem; }}
        }}
        @media (max-width: 480px) {{
            .league-grid, .training-framework-grid {{ grid-template-columns: 1fr; }}
            .team-club-header {{ align-items: flex-start; min-height: 0; }}
            .team-club-crest-frame {{ width: 72px; height: 72px; flex-basis: 72px; border-radius: 16px; }}
            .team-result-subheader {{ width: 100%; }}
            .forecast-table {{ min-width: 760px; }}
            .forecast-table th, .forecast-table td {{ padding-left: .55rem; padding-right: .55rem; }}
            .input-line {{ align-items: flex-start; flex-direction: column; gap: .2rem; }}
        }}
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
        gridcolor=COLORS["grid"],
        zerolinecolor=COLORS["grid"],
        fixedrange=True,
        automargin=True,
    )
    figure.update_yaxes(
        gridcolor=COLORS["grid"],
        zerolinecolor=COLORS["grid"],
        fixedrange=True,
        automargin=True,
    )
    if height is not None:
        figure.update_layout(height=height)
    return figure
