"""Local league and club image assets used by the dashboard."""

from __future__ import annotations

import base64
import csv
from functools import lru_cache
from pathlib import Path
import re
import unicodedata


ASSET_ROOT = Path(__file__).resolve().parent / "assets"
PREMIER_LEAGUE_ASSETS = ASSET_ROOT / "premier_league"
GENERATED_ASSETS = ASSET_ROOT / "generated"
LEAGUE_ASSET_FOLDERS = {
    "premier_league": "premier_league",
    "la_liga": "la_liga",
    "bundesliga": "bundesliga",
    "serie_a": "serie_a",
    "ligue_1": "ligue_1",
}

# Common Understat/dashboard labels whose wording differs materially from the
# Transfermarkt club label used in the downloaded transfer files.
CLUB_CREST_ALIASES = {
    "la_liga": {
        "Alaves": "Deportivo Alavés",
        "Athletic Club": "Athletic Bilbao",
        "Atletico Madrid": "Atlético de Madrid",
        "Betis": "Real Betis Balompié",
        "Celta Vigo": "Celta de Vigo",
        "Deportivo La Coruna": "Deportivo de La Coruña",
        "Espanyol": "RCD Espanyol Barcelona",
        "Las Palmas": "UD Las Palmas",
        "Mallorca": "RCD Mallorca",
        "Osasuna": "CA Osasuna",
        "Valladolid": "Real Valladolid CF",
    },
    "bundesliga": {
        "Augsburg": "FC Augsburg",
        "Bayer Leverkusen": "Bayer 04 Leverkusen",
        "Borussia M.Gladbach": "Borussia Mönchengladbach",
        "Darmstadt": "SV Darmstadt 98",
        "FC Cologne": "1.FC Köln",
        "Freiburg": "SC Freiburg",
        "Heidenheim": "1.FC Heidenheim 1846",
        "Hertha Berlin": "Hertha BSC",
        "Hoffenheim": "TSG 1899 Hoffenheim",
        "Ingolstadt": "FC Ingolstadt 04",
        "Mainz 05": "1.FSV Mainz 05",
        "Paderborn": "SC Paderborn 07",
        "Schalke 04": "FC Schalke 04",
        "Union Berlin": "1.FC Union Berlin",
        "Werder Bremen": "SV Werder Bremen",
        "Wolfsburg": "VfL Wolfsburg",
    },
    "serie_a": {
        "Atalanta": "Atalanta BC",
        "Bologna": "Bologna FC 1909",
        "Brescia": "Brescia Calcio (- 2025)",
        "Cagliari": "Cagliari Calcio",
        "Chievo": "Chievo Verona",
        "Cremonese": "US Cremonese",
        "Crotone": "FC Crotone",
        "Empoli": "FC Empoli",
        "Fiorentina": "ACF Fiorentina",
        "Genoa": "Genoa CFC",
        "Inter": "Inter Milan",
        "Juventus": "Juventus FC",
        "Lazio": "SS Lazio",
        "Lecce": "US Lecce",
        "Milan": "AC Milan",
        "Monza": "AC Monza",
        "Napoli": "SSC Napoli",
        "Parma Calcio 1913": "Parma Calcio 1913",
        "Pescara": "Delfino Pescara 1936",
        "Roma": "AS Roma",
        "Salernitana": "US Salernitana 1919",
        "Sampdoria": "UC Sampdoria",
        "Sassuolo": "US Sassuolo",
        "Torino": "Torino FC",
        "Udinese": "Udinese Calcio",
        "Verona": "Hellas Verona",
    },
    "ligue_1": {
        "Angers": "Angers SCO",
        "Auxerre": "AJ Auxerre",
        "Bordeaux": "FC Girondins Bordeaux",
        "Brest": "Stade Brestois 29",
        "Caen": "SM Caen",
        "Clermont Foot": "Clermont Foot 63",
        "Lille": "LOSC Lille",
        "Lorient": "FC Lorient",
        "Lyon": "Olympique Lyon",
        "Marseille": "Olympique Marseille",
        "Montpellier": "Montpellier HSC",
        "Nantes": "FC Nantes",
        "Nice": "OGC Nice",
        "Paris Saint Germain": "Paris Saint-Germain",
        "Reims": "Stade Reims",
        "Rennes": "Stade Rennais FC",
        "Strasbourg": "RC Strasbourg Alsace",
        "Toulouse": "FC Toulouse",
        "Troyes": "ESTAC Troyes",
    },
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


def _normalized_club_name(value: str) -> str:
    plain = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    tokens = re.findall(r"[a-z0-9]+", plain.lower())
    ignored = {
        "1",
        "04",
        "05",
        "07",
        "98",
        "1899",
        "1907",
        "1909",
        "1913",
        "1919",
        "1936",
        "ac",
        "acf",
        "afc",
        "as",
        "bc",
        "ca",
        "cd",
        "cf",
        "cfc",
        "fc",
        "fsv",
        "rc",
        "rcd",
        "sc",
        "sd",
        "sm",
        "spvgg",
        "ss",
        "ssc",
        "sv",
        "tsg",
        "uc",
        "ud",
        "us",
        "vfb",
        "vfl",
        "calcio",
        "club",
        "football",
        "sporting",
    }
    return "".join(token for token in tokens if token not in ignored)


@lru_cache(maxsize=None)
def _club_manifest() -> dict[str, dict[str, str]]:
    manifest_path = ASSET_ROOT / "club_crests.csv"
    manifest: dict[str, dict[str, str]] = {}
    with manifest_path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            manifest.setdefault(row["league_key"], {})[row["club"]] = row["filename"]
    return manifest


def club_crest_path(team: str, league_key: str = "premier_league") -> Path | None:
    if league_key == "premier_league":
        filename = CLUB_CREST_FILES.get(team)
        folder = PREMIER_LEAGUE_ASSETS
    else:
        league_manifest = _club_manifest().get(league_key, {})
        source_name = CLUB_CREST_ALIASES.get(league_key, {}).get(team, team)
        filename = league_manifest.get(source_name)
        if filename is None:
            normalized = _normalized_club_name(source_name)
            matches = [
                candidate
                for club, candidate in league_manifest.items()
                if _normalized_club_name(club) == normalized
            ]
            filename = matches[0] if len(matches) == 1 else None
        folder_name = LEAGUE_ASSET_FOLDERS.get(league_key)
        folder = ASSET_ROOT / folder_name if folder_name else ASSET_ROOT
    if filename is None:
        return None
    path = folder / "clubs" / filename
    return path if path.exists() else None


@lru_cache(maxsize=None)
def image_data_uri(path: Path) -> str:
    mime_type = {
        ".svg": "image/svg+xml",
        ".png": "image/png",
        ".webp": "image/webp",
    }.get(path.suffix.lower(), "application/octet-stream")
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def generated_asset_path(filename: str) -> Path | None:
    """Return a generated presentation asset stored with the application."""
    path = GENERATED_ASSETS / filename
    return path if path.exists() else None
