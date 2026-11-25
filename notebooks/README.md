# Notebook Setup and Run Guide

These notebooks reproduce the Premier League data preparation, exploratory analysis,
regularized regression evaluation, statistical diagnostics, and additional nonlinear
modeling tests. The recommended setup is a standalone bundle containing the notebooks,
their data workbooks, and the prepared modeling output.

## Standalone notebook bundle

You do not need to clone or install the rest of the Python project. Preserve this complete
working-directory structure so every notebook can locate its expected inputs:

```text
soccer-forecasting-notebook-bundle/
|-- notebooks/
|   |-- additional_models/
|   |-- data_prep_and_eda/
|   |-- primary_models/
|   |-- README.md
|   `-- requirements.txt
|-- data/
|   |-- raw/
|   |   |-- epl_match_data.xlsx
|   |   `-- epl_transfer_data.xlsx
|   `-- transfer_data/
|       `-- premier_league/
|           |-- 2015.csv
|           |-- ...
|           `-- 2025.csv
`-- outputs/
    `-- epl_merged_data.xlsx
```

Download the complete `notebooks/` directory while preserving its three notebook
subfolders. Then download the prepared match and merged workbooks:

- [`outputs/epl_merged_data.xlsx`](https://github.com/MichaelKolby1/epl_results_prediction/blob/main/outputs/epl_merged_data.xlsx)
- [`data/raw/epl_match_data.xlsx`](https://github.com/MichaelKolby1/epl_results_prediction/blob/main/data/raw/epl_match_data.xlsx)

Download the Premier League `2015.csv` through `2025.csv` files from the
[`premier_league` folder in eordo/transfermarkt-data](https://github.com/eordo/transfermarkt-data/tree/master/premier_league)
and place them in `data/transfer_data/premier_league/`. Run
`data_prep_and_eda/transfer_data_download.ipynb` once to create
`data/raw/epl_transfer_data.xlsx`. The notebook treats each filename as the season start
year; for example, `2025.csv` contains the 2025/26 season.

Alternatively, include the repository's prepared
[`data/raw/epl_transfer_data.xlsx`](https://github.com/MichaelKolby1/epl_results_prediction/blob/main/data/raw/epl_transfer_data.xlsx)
in the bundle and skip the transfer-data reconstruction. Keeping both the annual CSVs
and prepared workbook produces a self-contained, fully reproducible bundle.

Place the inputs exactly as shown. All preparation, EDA, and modeling notebooks search
the current directory and its parents for those standard locations, so duplicate files
are not needed inside `notebooks/`.

On each GitHub file page, use the **Download raw file** button. A repository ZIP can also
be downloaded through **Code > Download ZIP**. The `notebooks/`, `data/raw/`,
`data/transfer_data/premier_league/`, and `outputs/` files can then be copied into the
standalone structure above without using Git.

No `src/`, `soccer_app/`, tests, editable package installation, or cloned Git repository
is required for this standalone notebook workspace.

## Install the notebook environment

Python 3.10 or newer is recommended. Open a terminal in the
`soccer-forecasting-notebook-bundle/` directory, create and activate a virtual
environment, and install the notebook requirements.

### Windows PowerShell

```powershell
python -m venv .venv-notebooks
.\.venv-notebooks\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r notebooks\requirements.txt
python -m ipykernel install --user --name epl-notebooks --display-name "EPL Notebooks"
Set-Location notebooks
python -m jupyter lab
```

### macOS or Linux

```bash
python3 -m venv .venv-notebooks
source .venv-notebooks/bin/activate
python -m pip install --upgrade pip
python -m pip install -r notebooks/requirements.txt
python -m ipykernel install --user --name epl-notebooks --display-name "EPL Notebooks"
cd notebooks
python -m jupyter lab
```

In JupyterLab, select the **EPL Notebooks** kernel before running a notebook.

If the terminal is already inside the downloaded `notebooks/` directory, use
`python -m pip install -r requirements.txt` and `python -m jupyter lab`; do not include
the additional `notebooks/` path or run `Set-Location notebooks` again.

## Recommended run order

The standalone bundle already contains the prepared raw and merged workbooks. Run the
analysis and modeling notebooks in this order:

1. **`data_prep_and_eda/milestone1_EDA.ipynb`**

   Performs preliminary exploration of early-season points and missing transfer data.
   It reads the prepared match and transfer workbooks from `data/raw/`.

2. **`data_prep_and_eda/milestone2_EDA.ipynb`**

   Examines promoted versus returning clubs, early performance, summer spending, and
   final points. It reads `outputs/epl_merged_data.xlsx` and creates report-ready tables,
   figures, and a short Markdown findings section.

3. **`primary_models/baseline.ipynb`**

   Establishes the simple forecast benchmarks that the fitted models should improve on.
   Run this before interpreting the regularized regressions.

4. **`primary_models/primary.ipynb`**

   Runs the principal all-team Elastic Net, Ridge, and Lasso evaluation using the selected
   current-season, previous-season, promotion, and transfer predictors. This is the main
   modeling notebook and should be treated as the primary result.

5. **`primary_models/regression_diagnostics.ipynb`**

   Reproduces the regularized specifications and evaluates out-of-fold residual form,
   normality, predictor correlation, seasonal patterns, and within-club dependence.

6. **`primary_models/exclude_prior_season.ipynb`**

   Tests how the regularized models perform using current-season and transfer information
   without previous-season performance predictors.

7. **`primary_models/exclude_promoted.ipynb`**

    Repeats the regularized evaluation after excluding promoted clubs to assess whether
    those teams materially affect the reported performance.

8. **`additional_models/gradient_boosting.ipynb`**

    Tests a nonlinear tree-based alternative using the same season-aware evaluation
    structure. Use it as an advanced benchmark, not as the primary model.

9. **`additional_models/mlp.ipynb`**

    Tests a multilayer perceptron as a second nonlinear benchmark. Run it last because it
    is more computationally intensive and is intended to assess whether nonlinear
    relationships materially improve forecasting.

### Optional data-rebuild notebooks

- **`data_prep_and_eda/file_merge.ipynb`** combines the two prepared workbooks in
  `data/raw/`, engineers the model predictors, and writes
  `outputs/epl_merged_data.xlsx`. Run it only when the merged workbook needs to be
  regenerated.
- **`data_prep_and_eda/match_data_download.ipynb`** recollects match and final-season
  data from Understat and requires internet access.
- **`data_prep_and_eda/transfer_data_download.ipynb`** reconstructs the prepared transfer
  workbook from `data/transfer_data/premier_league/2015.csv` through `2025.csv` and writes
  `data/raw/epl_transfer_data.xlsx`. Run it before `file_merge.ipynb` when reproducing the
  prepared transfer workbook from the original annual CSVs.

## Data and execution notes

- The modeling notebooks search upward from the active working directory for
  `outputs/epl_merged_data.xlsx`. This is why the standalone bundle must retain an
  `outputs/` directory beside `notebooks/`.
- `file_merge.ipynb` reads `data/raw/` beside `notebooks/` and writes the merged workbook
  directly to `outputs/`.
- The transfer notebook writes to `data/raw/epl_transfer_data.xlsx`; preserve a copy of
  the supplied workbook if you want to compare it with the reconstructed file.
- Run each notebook from top to bottom using **Run > Run All Cells**. Restart the kernel
  before a clean reproduction so variables from another notebook do not carry over.
- The final three seasons are the test period. Do not use their results to revise the
  predictor set or tune model hyperparameters.
- The nonlinear notebooks can take longer because they evaluate parameter grids across
  season-grouped validation folds.
