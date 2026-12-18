# Ridge CCA and canonical rank permutation tests in statsmodels

Industrial-track code submission by David Khachikov, Iaroslav Shcheniaev and
Ilia Naryzhnyi (Innopolis University).

This branch contains the installable statsmodels source with our additions:

- Ridge estimation in `CanCorr`, including wide and collinear data.
- Training-fold-only K-fold selection with `select_cancorr_penalty`.
- Ordered canonical rank permutation tests for ordinary CCA.
- Numerical reference tests, public-data examples, synthetic experiments,
  baseline comparisons, timing measurements, CSV tables and figures.

The implementation is in `statsmodels/multivariate/cancorr.py`. It is unchanged
from the PR-ready `main` snapshot `ef2c3abea`. The additional directories
`benchmarks/`, `research/` and `submission_tests/` provide experiment reproduction;
`research/` contains only the original PermCCA comparison and calibration scripts.

## Docker

The image installs Python 3.13, the local statsmodels package, R baselines and
Octave from scratch. Local datasets, environments and results are excluded from
the build context.

```sh
docker build -t statsmodels-cca .
docker run --rm statsmodels-cca
```

The default command runs the unit tests. To reproduce estimation and real-data
significance, retain the container until its generated results have been copied:

```sh
docker run --name cca-results statsmodels-cca sh -ec '
  python -m benchmarks.download_data
  python -m benchmarks.worked_example
  python -m benchmarks.run_experiments
  python -m benchmarks.real_inference
'
docker cp cca-results:/app/reports ./
docker rm cca-results
```

The full estimation command includes synthetic data, Nutrimouse and TCGA. The
separate power/calibration commands are in Section 6 and can also be run inside
the image. The manual installation steps below are an alternative to Docker.

## 1. Install

Use **CPython 3.13** for the pinned experiment environment. A C compiler and Python
development headers are required to build statsmodels. On Ubuntu/Debian:

```sh
sudo apt-get install build-essential python3-dev r-base r-base-dev gfortran octave \
  libcurl4-openssl-dev libssl-dev libxml2-dev
```

R is used to read the public data and run the independent R baselines. GNU Octave
runs the original PermCCA reference in the full inference experiment. Neither is
a dependency of the Python estimator itself.

From the extracted directory, create and activate a virtual environment:

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
export SETUPTOOLS_SCM_PRETEND_VERSION=0.16.0.dev0+submission
python -m pip install --no-build-isolation -e . -Ccompile-args=-j2
Rscript benchmarks/install_r_dependencies.R
```

The version environment variable allows installation from an archive without a
`.git` directory. Set it again when running the editable installation in a new shell. It identifies this submission snapshot, not an upstream release.
The Python package is installed from this directory; installing `statsmodels`
from PyPI alone would not install these methods. On Windows activate with
`.venv\Scripts\activate` and set the version variable using PowerShell
`$env:SETUPTOOLS_SCM_PRETEND_VERSION="0.16.0.dev0+submission"`.

Run all commands below from this same directory, with the environment active.
For repeatable numerical experiments and comparable timings, use one BLAS thread:

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
```

## 2. Run the automated tests

```sh
python -m pytest -q statsmodels/multivariate/tests/test_cancorr.py \
  statsmodels/multivariate/tests/test_cancorr_ridge.py \
  statsmodels/multivariate/tests/test_cancorr_cv.py \
  statsmodels/multivariate/tests/test_cancorr_permutation.py submission_tests
```

These tests check numerical agreement with committed R fixtures, zero-penalty
compatibility, regularized covariance constraints, fold-local preprocessing,
permutation references, synthetic population roots and result exports. The small
reference CSV files under `statsmodels/multivariate/tests/results/` are unit-test
fixtures, not generated benchmark results. Unit tests require no data download,
R process or Octave process.

## 3. Download the experiment inputs

```sh
python -m benchmarks.download_data
```

This verifies SHA-256 checksums in `data/sources.json`, downloads the pinned TCGA
object and the two independent reference implementations, and exports Nutrimouse
from R CCA 1.2.2. No Git history or second statsmodels checkout is required.
Downloaded data and reference caches are ignored by Git and excluded from the
submission. Public sources:

- [Nutrimouse, R CCA package](https://cran.r-project.org/package=CCA): 40 mice,
  120 gene features and 21 lipid features.
- [Paired TCGA breast data, mixOmics](https://github.com/mixOmicsTeam/mixOmics/blob/54ada5c074a34a3466d2f30c54c54e43753170d3/data/breast.TCGA.rda):
  150 training and 70 test subjects, with 200 mRNA and 184 miRNA features.
- [Original PermCCA](https://github.com/andersonwinkler/PermCCA/tree/5046146c4882a68896cac95f92132e62c5628669):
  the reference implementation used in the validation scripts.

Downloads require internet access; reruns verify cached files. The TCGA assays
are the published normalized and filtered subset; upstream preprocessing is
inherited. Subtype labels are not used.

## 4. Run the worked real-data example

```sh
python -m benchmarks.worked_example
```

This selects penalties by five-fold CV on TCGA's 150 training subjects, fits the
ridge projections, and evaluates the untouched 70 test subjects. It then fits
ordinary CCA to the frozen three-dimensional test projections and runs 9,999
permutations. The hypotheses concern rank within the projected spaces, not the
significance of individual ridge score pairs.

The console prints the selected penalties, correlations and test summary.
`reports/worked_example/tcga.csv` contains the results. The recorded experiment
selected `(1, 1)` and obtained test pair correlations approximately
`0.9503, 0.6811, 0.8812`. Their order follows the training ridge objective.

The original runnable notebooks are also included:
`examples/notebooks/ridge_cancorr.ipynb` and
`examples/notebooks/cancorr_permutation.ipynb`.

## 5. Reproduce the estimation results, tables and figures

```sh
python -m benchmarks.run_experiments
```

This runs all baselines: original CanCorr, our ridge with CV and fixed `(1, 1)`,
scikit-learn CCA and PLSCanonical, CCA-Zoo RidgeCCA, R CCA::cc/rcc and R PMA::CCA.
All tuned ridge implementations use the same folds and mapped penalty grid;
PMA solves a different sparse objective with its own grid.

Settings are in `benchmarks/proposal.json`:

- `(n,p,q) = (500,20,20), (50,100,100), (200,500,200)`; `n` is subjects and
  `p,q` are the feature counts of the paired views.
- No population association, one correlation `0.8`, or two `0.8, 0.5`.
- Five independent synthetic datasets per case; population covariance evaluates
  the learned projections without a separate synthetic test sample.
- Five outer and five inner folds for real data. Nutrimouse has no separate
  holdout. TCGA retains its published 70-subject test split outside all tuning.
- The penalty grid is `{0.001, 0.01, 0.1, 1, 10}` in each view.

Outputs are generated automatically in `reports/implementation/`, including:

| Output | Meaning |
| --- | --- |
| `synthetic_summary.csv`, `synthetic_correlations.png` | Population recovery, mean and sample SD over datasets |
| `real_summary.csv`, `real_correlations.png` | Outer-test correlations, mean and sample SD over folds |
| `real_holdout.csv` | Single published TCGA holdout; no across-split SD |
| `correctness.csv` | Root, score-correlation and subspace agreement with R |
| `runtime.csv` | Fit and penalty-selection/refit timings |
| `penalty_grid.csv`, `penalty_choices.csv` | Every candidate score and the selected penalties |
| `penalty_cv_real.png` | Fold-specific real-data tuning surfaces |
| `proposal_results.json` | Detailed results, settings, seeds, splits and source hashes |

Use `python -m benchmarks.run_experiments --resume` after interruption. Checkpoints
are reused only when settings and source hashes match. To regenerate CSV tables
and plots from a completed JSON without refitting:

```sh
python -m benchmarks.export_results
```

For a short installation check, `python -m benchmarks.run_experiments --smoke`
runs one small synthetic case with all baselines and writes a separate
`smoke_results.json`; it is not the full experiment.

## 6. Reproduce inference validation and real-data significance

```sh
python -m benchmarks.inference --workers 6
python -m benchmarks.real_inference
```

The first command uses `benchmarks/inference.json`: 500 independent repetitions,
499 permutations, independent training/inference halves, full-null and partial-null
cases, and power curves. Its original PermCCA comparisons require Octave. A separate integration check is
`python -m pytest -q research/test_permcca_reference.py` after downloading the inputs.
Outputs are in `reports/inference/`: `inference_summary.csv`,
`inference_fwer.csv`, `inference_controls.csv`, `permcca_summary.csv`, `power.png`
and `test_comparison.png`. This is the longest experiment; reduce `--workers`
if needed and use `--resume` after interruption.

The second command reuses the saved real-data splits and selected penalties from
Section 5, verifies the fitted score correlations, and generates
`reports/real_inference/real_inference_summary.csv` and `real_inference.png`.
It does not retune on inference data. Ordered adjustment is applied within each
fold; Nutrimouse folds are then combined with a Bonferroni minimum.

The separate small-sample/permutation-count diagnostic is:

```sh
python -m research.check_permutation_size --workers 6
```

It writes `reports/permutation_diagnostics/summary.csv` and diagnostic figures.
These are stress tests, including `n=8`, rather than the proposal's estimation
regimes. Seeds are fixed independently of worker scheduling. Numerical results
are repeatable in the pinned environment; timing values and final floating-point
bits can differ across hardware and numerical libraries.

## Interpretation and limitations

Positive ridge penalties support `p>n` estimation; the ordinary permutation test
requires full-rank inference views and more inference subjects than their combined
number of variables. Apply ridge projections to independent inference rows and
fit ordinary CCA to those scores, as in the worked example. Training or CV rows
cannot also serve as independent inference rows.

For ordered roots the null in row `k` is `rho_k = ... = rho_m = 0`, allowing
preceding correlations to be nonzero. Later-root tests have no general
finite-sample level guarantee here. An extreme `n=8` case has inflated false
positives in both this implementation and original PermCCA; more permutations
do not correct it. Nutrimouse's inference folds are also very small. Clustered
rows, repeated measures and nuisance adjustment are outside this implementation.

CV adapts penalties but does not uniformly improve on fixed ridge. Reported
`mean ± SD` is sample spread, not a confidence interval; outer training folds
overlap. Inference rejection-rate intervals are exact binomial 95% intervals.
Training Pearson correlations, penalized roots, held-out pair correlations and
projected ordinary-CCA roots describe different quantities.

For API documentation and algorithm details, see `docs/source/multivariate.rst`
and the docstrings in `statsmodels/multivariate/cancorr.py`. Upstream statsmodels
is distributed under the BSD license in `LICENSE.txt`; third-party reference
notices are in `LICENSES/`. No generated benchmark results, raw datasets,
virtual environments, caches or model binaries should be included when archiving
this branch. Small committed statistical test fixtures must be retained.

## Preparing the submission archive

Archive the committed branch, so downloaded files and generated results are not
included. Replace `TeamName` with the actual team name:

```sh
git archive --format=zip --prefix=TeamName_Code/ \
  --output=../TeamName_Code.zip submission/industrial-track
```

This exports source, requirements, documentation and tests. It excludes Git
metadata, agent instructions, CI configuration, downloaded data and caches.
