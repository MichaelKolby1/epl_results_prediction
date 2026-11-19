# European Football Forecasting & Analytics

This repository contains the research workflow and the first functional draft of **PitchIQ**, an interactive football forecasting and model-analysis application. The verified implementation predicts English Premier League end-of-season points from early current-season performance, previous-season performance, and summer transfer activity.

The project began as an ISyE 4031 Regression and Forecasting study. Its original Elastic Net, Ridge, and Lasso experiments, academic notebooks, data pipeline, and statistical diagnostics remain preserved alongside the application.

## Current capabilities

- Reproducible match and transfer-data preparation through the existing `soccer_data` package.
- Configurable first-5-to-20 current-season and final-5-to-20 previous-season match windows.
- Experiment A, B, and C feature presets plus individual predictor selection.
- Elastic Net, Ridge, and Lasso with standardized predictors, season-grouped validation, and `GridSearchCV` tuning.
- Cached Premier League forecasts for the 2023/24–2025/26 test seasons.
- League tables, team exploration, feature contributions, model comparisons, and statistical diagnostics.
- Extensible league metadata for La Liga, Bundesliga, Serie A, and Ligue 1 without presenting unvalidated predictions.

## Application pages

1. **League Forecast** — season KPIs, forecast standings, actual-versus-predicted points, club errors, and error distributions.
2. **Team Explorer** — club history, algorithm comparisons, cutoff statistics, promotion status, and standardized feature contributions.
3. **Model Comparison** — permanent research reference, active custom configuration, original experiments, regularization comparisons, seasonal performance, promoted-team performance, and coefficients.
4. **Statistical Diagnostics** — out-of-fold residual plots, Q-Q plot, predictor correlations, seasonal and within-club dependence checks, histogram, and standardized coefficients.

## Modeling methodology

The application preserves the research design:

- Development seasons: 2016/17–2022/23.
- Test seasons: 2023/24–2025/26.
- Seven leave-one-season-out validation folds, each holding out a complete development season.
- MSE as the hyperparameter-selection criterion.
- `StandardScaler` fitted inside every training fold.
- Remaining-season points as the response:

  ```text
  Remaining_Points = EOS_Total_Points - Curr_Points
  Predicted_Final_Points = Curr_Points + Predicted_Remaining_Points
  ```

- Development-only hyperparameter selection; test results are not used to refit models.
- The validation design is season-grouped for consistency with the research project but is not strictly chronological.

The original 10/10-match Elastic Net Experiment C reference reproduces approximately:

| Metric | Value |
|---|---:|
| Test MSE | 82.026 |
| Test MAE | 7.523 |
| Test RMSE | 9.057 |
| Alpha | 0.825 |
| L1 ratio | 0.05 |

These values are calculated by the reusable model implementation and are not hardcoded application outputs.

## Installation

Python 3.10 or newer is required.

```powershell
git clone https://github.com/MichaelKolby1/epl_results_prediction.git
cd epl_results_prediction
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dashboard,test]"
```

Add the optional `download` dependency when collecting fresh Understat data:

```powershell
python -m pip install -e ".[dashboard,download,test]"
```

## Launch the application

From the repository root:

```powershell
streamlit run soccer_app/streamlit_app.py
```

The initial load tunes the original research model. Models and processed datasets are subsequently cached using configuration-dependent keys. Sidebar changes remain pending until **Run model** is selected.

## Repository layout

```text
epl_results_prediction/
├── soccer_app/                  # Streamlit presentation layer
│   ├── pages/                   # Four dashboard pages
│   ├── config.py                # Centralized branding
│   ├── services.py              # Streamlit data/model caches
│   ├── sidebar.py               # Persistent global configuration
│   └── streamlit_app.py         # Application entry point
├── src/
│   ├── soccer_data/             # Existing data collection and merge pipeline
│   └── soccer_models/           # Reusable configurations, tuning, forecasts, diagnostics
├── notebooks/
│   ├── data_prep_and_eda/       # Data preparation and exploratory research
│   ├── primary_models/          # Regularized regression and diagnostics
│   └── additional_models/       # Gradient boosting and MLP experiments
├── data/
│   ├── raw/                     # Bundled EPL source workbooks
│   └── reference/               # Verified reference output
├── outputs/                     # Generated merged datasets
├── tests/                       # Pipeline and modeling regression tests
├── .streamlit/config.toml       # Shared dark theme
└── pyproject.toml
```

## Data pipeline

The `soccer_data` package combines Understat match data with Transfermarkt-derived transfer records. It supports configurable source seasons, current/previous match windows, league identifiers, transfer-league labels, and club-name mappings.

Rebuild the original 10/10 EPL dataset:

```powershell
soccer-data-merge `
  --matches data/raw/epl_match_data.xlsx `
  --transfers data/raw/epl_transfer_data.xlsx `
  --league EPL `
  --transfer-league "Premier League" `
  --start-year 2015 `
  --end-year 2025 `
  --previous-matches 10 `
  --current-matches 10 `
  --output outputs/epl_merged_data.xlsx
```

Changing either match-window slider in the application rebuilds the team-season aggregates from the match-level workbook. The static 10/10 artifact is used for the verified research default.

## Testing

```powershell
python -m pytest -q
```

The tests verify the reference data merge, configurable match windows, season-grouped folds, research preset sizes, original Elastic Net metrics, contribution reconstruction, redundancy warnings, and league gating.

## Multi-league roadmap

The source architecture includes identifiers for the five major European leagues available through Understat and the referenced transfer-data repository. Only the Premier League is currently marked operational. Additional leagues require validated source overlap, club-name mappings, promoted-club handling, league-size history, and league-specific reference models before they can be enabled.

The application does not hardcode 20 clubs or 38 matches into its modeling core. Dashboard match totals are read from source data, and unsupported leagues are clearly marked as roadmap items rather than being assigned fabricated forecasts.

## Known limitations

- Official tie-break procedures are not modeled; displayed league positions rank points with club name as a deterministic fallback.
- No licensed club-crest asset set is bundled. The Team Explorer uses neutral generated badges.
- Transfer fees and valuations can be missing or revised upstream.
- The five non-EPL league pipelines are configured but not yet validated or exposed as operational.
- Saved custom configurations are session-scoped in this initial draft.
- Dynamic window training requires the bundled raw EPL match and transfer workbooks.

## Data sources

- Match and performance statistics: [Understat](https://understat.com/), accessed through `understatapi` or the prepared workbook.
- Transfer records: [eordo/transfermarkt-data](https://github.com/eordo/transfermarkt-data), organized by league and season and derived from Transfermarkt.

Check upstream reuse terms, retrieval dates, and source versions before redistributing third-party data or deploying the application publicly.
