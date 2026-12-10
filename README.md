# Soccer Forecasting Dashboard - European Football Forecasting & Analytics

[Open the live European Football Forecasting dashboard](https://european-football-forecasting.streamlit.app/)

> **Opening the dashboard:** The app is hosted on Streamlit Community Cloud, which
> automatically puts apps to sleep after 12 hours without traffic to conserve shared
> resources. If Streamlit reports that the app is sleeping, select **Yes, get this app
> back up!** and allow a moment for it to restart. This is expected hosting behavior,
> not an issue with the forecasting dashboard. See Streamlit's
> [app-hibernation documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app#app-hibernation).

The Soccer Forecasting Dashboard is an end-to-end football forecasting project developed for ISyE 4031
Regression and Forecasting. It combines reproducible data preparation, exploratory
analysis, regularized regression research, nonlinear benchmark models, statistical
diagnostics, and an interactive Streamlit dashboard for presenting model results.

The validated implementation forecasts English Premier League final points and expected
finishing positions from early current-season performance, previous-season performance,
promotion status, and summer transfer activity. La Liga, Bundesliga, Serie A, and Ligue 1
are represented in the interface as experimental leagues. Their 2015/16-2025/26 transfer
snapshots and historical club assets are staged, but they remain disabled until equivalent
match snapshots and fitted models are validated.

## Current Project Status

- Premier League modeling and dashboard pipeline operational.
- Annual transfer CSVs and club assets staged for all five major European leagues.
- Elastic Net, Ridge, and Lasso implemented with standardized predictors.
- Default model configuration: Elastic Net with 10 current-season matches and 10
  previous-season matches.
- Default predictor set combines current performance, previous performance, promotion
  status, and summer transfer activity.
- Development period: 2016/17-2022/23.
- Test period: 2023/24-2025/26.
- Seven leave-one-season-out development folds with MSE-based hyperparameter selection.
- Baseline, predictor-scope, promoted-team, gradient boosting, MLP, and regression
  diagnostic notebooks retained for research reproducibility.
- Dashboard supports configurable seasons, match windows, algorithms, and predictors.

## Dashboard Workflow

The dashboard opens on Model Configuration. Users select a league, forecast season,
regularized regression algorithm, match windows, and predictor set before running a
model. Results pages remain unavailable until a valid model has been generated.

After a successful run, the same configuration cannot be run again unless a model input
changes. The configuration remains available across page navigation, and a
**View League Forecast** action provides the recommended next step.

The dashboard contains five top-level pages:

1. **Model Configuration** - league and season selection, Elastic Net/Ridge/Lasso,
   current and previous match windows, predefined or manually adjusted predictors, and a
   live configuration summary.
2. **League Forecast** - evaluation metrics, season selection, predicted standings with
   club marks, and actual-versus-predicted final-points views.
3. **Team Explorer** - club and season selection, full-sample prediction history,
   understandable model inputs, and predictor contributions for the selected forecast.
4. **Model Comparison** - active-versus-reference metrics, predictor-set benchmarks,
   regularization comparisons, forecast detail, standardized coefficients, and a
   highlighted shared evaluation design.
5. **Statistical Diagnostics** - out-of-fold residual form, normality, dependence, and
   predictor-correlation checks with contextual methodology guidance in each tab.

The interface uses a dark football-inspired design, state-controlled navigation, local
league and club assets, and cached model results keyed by the selected configuration.

## Modeling Approach

The primary models predict remaining-season points:

```text
Remaining_Points = EOS_Total_Points - Curr_Points
Predicted_Final_Points = Curr_Points + Predicted_Remaining_Points
```

Elastic Net, Ridge, and Lasso are evaluated with the same grouped validation structure.
Scaling is fitted inside each fold, and the test seasons are not used for predictor or
hyperparameter selection. The application reports MSE, MAE, RMSE, R-squared, and
forecast-error bands where relevant.

Gradient boosting and a multilayer perceptron are retained as advanced nonlinear
benchmarks. They help assess whether nonlinear relationships materially improve the
forecast, but they are not the primary dashboard models.

## Final Project Deliverables

The completed course deliverables are stored together under `project_deliverables/`:

- [Final project report](project_deliverables/Final%20Report.pdf)
- [Final project presentation](project_deliverables/Project%20Presentation.pptx)

## Repository Layout

```text
epl_results_prediction/
|-- soccer_app/                  Streamlit dashboard and local visual assets
|   |-- views/                   Forecast, team, comparison, and diagnostics views
|   |-- configuration.py        Landing page and model configuration workflow
|   |-- requirements.txt        Lean dashboard demo environment
|   |-- services.py             Cached data and model services
|   `-- streamlit_app.py         Application entry point and page navigation
|-- src/
|   |-- soccer_data/             Reusable collection and feature-building pipeline
|   `-- soccer_models/           Training, forecasting, and diagnostic utilities
|-- notebooks/
|   |-- data_prep_and_eda/       Data collection, merge, and exploratory analysis
|   |-- primary_models/          Baseline, regularized models, tests, and diagnostics
|   |-- additional_models/       Gradient boosting and MLP benchmarks
|   |-- README.md                Notebook installation and execution guide
|   `-- requirements.txt         Notebook-only environment
|-- data/                        Raw/reference workbooks and league transfer CSVs
|-- outputs/                     Generated merged datasets
|-- project_deliverables/        Final project report and presentation
|-- tests/                       Pipeline and modeling regression tests
|-- requirements.txt             Complete repository environment
`-- pyproject.toml               Package metadata and dependency groups
```

## Installation

Python 3.10 or newer is required.

### Complete Repository Environment

Install every dependency needed for the data pipeline, notebooks, tests, and dashboard:

```powershell
git clone https://github.com/MichaelKolby1/epl_results_prediction.git
cd epl_results_prediction
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On macOS or Linux, activate the environment with `source .venv/bin/activate`.

### Component-Specific Environments

Install the lean dashboard demo environment:

```powershell
python -m pip install -r soccer_app\requirements.txt
```

Install only the notebook dependencies:

```powershell
python -m pip install -r notebooks\requirements.txt
```

Optional dependency groups are also available for `notebooks`, `download`, and `test`.
For example:

```powershell
python -m pip install -e ".[notebooks,test]"
```

## Launch the Dashboard

From the repository root:

```powershell
streamlit run soccer_app/streamlit_app.py
```

The first request for a configuration fits and caches the corresponding dataset and
model. Later requests reuse cached results when the complete training configuration is
unchanged. Cached datasets and models are bounded to 24 configurations and expire after
six hours to prevent unrestricted memory growth in a shared runtime.

## Run the Notebooks

The notebook-only installation and complete execution order are documented in
[`notebooks/README.md`](notebooks/README.md). To launch JupyterLab with the working
directory expected by the data-preparation notebooks:

```powershell
Set-Location notebooks
python -m jupyter lab
```

The supplied `outputs/epl_merged_data.xlsx` allows users interested only in modeling to
skip the data-collection and merge notebooks.

## Data Pipeline

The `soccer_data` package combines Understat match data with Transfermarkt-derived
transfer records. It supports configurable current and previous match windows, source
seasons, league identifiers, transfer-league labels, and club-name mappings.

Rebuild the validated 10/10 Premier League dataset:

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

Dynamic match-window configurations rebuild club-season features from the bundled raw
workbooks. The supplied merged workbook supports the validated default configuration.

## Testing

Run the automated regression suite from the repository root:

```powershell
python -m pytest -q
```

The tests cover data merging, configurable match windows, season-grouped folds, predictor
sets, reference Elastic Net performance, feature-contribution reconstruction,
redundancy warnings, league gating, local visual assets, and an end-to-end Streamlit
workflow that runs the default model and opens every results page.

## Known Limitations

- Only the Premier League pipeline is currently validated and operational.
- Transfer fees and valuations may be missing or revised in upstream data.
- Validation is grouped by season but is not a strictly forward-chaining time-series
  design.
- Saved configurations and fitted model caches are session-scoped or process-scoped;
  they are not stored in a shared database.

## Visual Assets and Data Sources

League and historical club marks are organized by competition under
`soccer_app/assets/`. The SVG files were obtained from the public
`JoseArroyave/football-logos` repository, and its MIT license is retained in each asset
directory. The marks remain the property of their respective owners and do not imply
endorsement.

- Match and performance statistics: [Understat](https://understat.com/), accessed through
  `understatapi` or the prepared workbook.
- Transfer records: [eordo/transfermarkt-data](https://github.com/eordo/transfermarkt-data),
  organized by league and season and derived from Transfermarkt.

## AI Use Disclosure

Generative AI tools were used to assist with code development, debugging, documentation,
and dashboard design. The project team reviewed and validated the resulting code,
analysis, modeling decisions, and final deliverables.
