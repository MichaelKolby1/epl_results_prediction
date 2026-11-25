# Transfer data snapshot

This directory contains season-level transfer CSVs for the five major European
leagues used by the dashboard architecture. Each league folder contains `2015.csv`
through `2025.csv`; the filename is the season start year, so `2025.csv` represents
the 2025/26 season.

| Dashboard league key | Source folder |
|---|---|
| `premier_league` | `premier_league` |
| `la_liga` | `laliga` |
| `bundesliga` | `bundesliga` |
| `serie_a` | `serie_a` |
| `ligue_1` | `ligue_1` |

Source: [eordo/transfermarkt-data](https://github.com/eordo/transfermarkt-data),
downloaded November 25, 2026. The source repository describes these files as
Transfermarkt data collected by its maintainer. Transfermarkt remains the original
data source; this project is not affiliated with or endorsed by Transfermarkt.

The Premier League research notebooks continue to use only the
`premier_league` files and the original predictor specification. The other league
folders support experimental dashboard expansion and do not alter the EPL analysis.
