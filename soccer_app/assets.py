"""Local league and club image assets used by the dashboard."""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path


ASSET_ROOT = Path(__file__).resolve().parent / "assets"
PREMIER_LEAGUE_ASSETS = ASSET_ROOT / "premier_league"
LEAGUE_ASSET_FOLDERS = {
    "premier_league": "premier_league",
    "la_liga": "la_liga",
    "bundesliga": "bundesliga",
    "serie_a": "serie_a",
    "ligue_1": "ligue_1",
}

CLUB_CREST_FILES = {
    "Arsenal": "Arsenal.svg",
    "Aston Villa": "Aston_Villa.svg",
    "Bournemouth": "Bournemouth.svg",
    "Brentford": "Brentford.svg",
    "Brighton": "Brighton.svg",
    "Burnley": "Burnley.svg",
    "Cardiff": "Cardiff_City.svg",
    "Chelsea": "Chelsea.svg",
    "Crystal Palace": "Crystal_Palace.svg",
    "Everton": "Everton.svg",
    "Fulham": "Fulham.svg",
    "Huddersfield": "Huddersfield_Town.svg",
    "Hull": "Hull_City.svg",
    "Ipswich": "Ipswich.svg",
    "Leeds": "Leeds_United.svg",
    "Leicester": "Leicester.svg",
    "Liverpool": "Liverpool_FC.svg",
    "Luton": "Luton_Town.svg",
    "Manchester City": "Manchester_City.svg",
    "Manchester United": "Manchester_United.svg",
    "Middlesbrough": "Middlesbrough.svg",
    "Newcastle United": "Newcastle_United.svg",
    "Norwich": "Norwich_City.svg",
    "Nottingham Forest": "Nottingham_Forest.svg",
    "Sheffield United": "Sheffield_United.svg",
    "Southampton": "Southampton.svg",
    "Stoke": "Stoke_City.svg",
    "Sunderland": "Sunderland.svg",
    "Swansea": "Swansea_City.svg",
    "Tottenham": "Tottenham.svg",
    "Watford": "Watford.svg",
    "West Bromwich Albion": "West_Bromwich_Albion.svg",
    "West Ham": "West_Ham.svg",
    "Wolverhampton Wanderers": "Wolverhampton_Wanderers.svg",
}


def league_logo_path(league_key: str) -> Path | None:
    folder = LEAGUE_ASSET_FOLDERS.get(league_key)
    if folder is None:
        return None
    path = ASSET_ROOT / folder / "league_logo.svg"
    return path if path.exists() else None


def club_crest_path(team: str, league_key: str = "premier_league") -> Path | None:
    if league_key != "premier_league":
        return None
    filename = CLUB_CREST_FILES.get(team)
    if filename is None:
        return None
    path = PREMIER_LEAGUE_ASSETS / "clubs" / filename
    return path if path.exists() else None


@lru_cache(maxsize=None)
def image_data_uri(path: Path) -> str:
    mime_type = "image/svg+xml" if path.suffix.lower() == ".svg" else "image/png"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"
