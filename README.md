# Ridge CCA and canonical rank permutation tests in statsmodels

Industrial-track submission by David Khachikov, Iaroslav Shcheniaev and
Ilia Naryzhnyi (Innopolis University).

This repository includes ridge estimation in `CanCorr`, K-fold penalty selection
with `select_cancorr_penalty`, and ordered canonical rank permutation tests for
ordinary CCA. It also contains unit tests, reference comparisons, synthetic
benchmarks and examples using Nutrimouse and TCGA data.

## Docker

The image installs the local package, Python 3.13, R baselines and GNU Octave.
Build it and run the unit tests:

```sh
docker build -t statsmodels-cca .
docker run --rm statsmodels-cca
```

To run the worked example, full estimation benchmark and real-data significance:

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

The estimation benchmark includes synthetic data and both real datasets.
Local environments, downloaded data and results are excluded from the image build.

## Manual installation

Use CPython 3.13. On Ubuntu/Debian, install the build tools, R and Octave:

```sh
sudo apt-get install build-essential python3-dev r-base r-base-dev gfortran octave \
  libcurl4-openssl-dev libssl-dev libxml2-dev
```

Run all commands from the repository root:

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
export SETUPTOOLS_SCM_PRETEND_VERSION=0.16.0.dev0+submission
python -m pip install --no-build-isolation -e . -Ccompile-args=-j2
Rscript benchmarks/install_r_dependencies.R

export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
```

Keep the version variable set when using the editable installation; it allows
installation without Git metadata. R supplies the data reader and reference
baselines; Octave runs the original PermCCA comparisons.

## Tests

```sh
python -m pytest -q statsmodels/multivariate/tests/test_cancorr.py \
  statsmodels/multivariate/tests/test_cancorr_ridge.py \
  statsmodels/multivariate/tests/test_cancorr_cv.py \
  statsmodels/multivariate/tests/test_cancorr_permutation.py submission_tests
```

The unit tests cover R reference values, zero-penalty compatibility, fold-local
preprocessing, permutation tests and experiment exports. They require no downloads,
R process or Octave process.

## Data and worked example

```sh
python -m benchmarks.download_data
python -m benchmarks.worked_example
```

The downloader verifies checksums in `data/sources.json`. Sources:

- [Nutrimouse, R CCA package](https://cran.r-project.org/package=CCA):
  40 mice, 120 gene features and 21 lipid features.
- [TCGA breast, mixOmics](https://github.com/mixOmicsTeam/mixOmics/blob/54ada5c074a34a3466d2f30c54c54e43753170d3/data/breast.TCGA.rda):
  150 training and 70 test subjects, 200 mRNA and 184 miRNA features.
- [Original PermCCA](https://github.com/andersonwinkler/PermCCA/tree/5046146c4882a68896cac95f92132e62c5628669):
  reference code for permutation testing.

The worked example selects ridge penalties on TCGA training data, evaluates the
held-out subjects and tests canonical rank in the frozen projected spaces.
Results are saved to `reports/worked_example/tcga.csv`.

## Estimation experiments

```sh
python -m benchmarks.run_experiments
```

Baselines: original CanCorr, ridge with CV and fixed penalties, scikit-learn CCA
and PLSCanonical, CCA-Zoo RidgeCCA, R CCA::cc/rcc and R PMA::CCA.
Settings are in `benchmarks/proposal.json`:

- Synthetic dimensions `(n,p,q)`: `(500,20,20)`, `(50,100,100)`, `(200,500,200)`;
  zero, one or two population correlations; five datasets per configuration.
- Real data: five outer and five inner folds, with TCGA's published test set held
  outside tuning.
- Ridge penalty grid: `{0.001, 0.01, 0.1, 1, 10}` in each view.

Tables and plots appear in `reports/implementation/`:

| Results | Files |
| --- | --- |
| Synthetic recovery | `synthetic_summary.csv`, `synthetic_correlations.png` |
| Real-data correlations | `real_summary.csv`, `real_holdout.csv`, `real_correlations.png` |
| Reference accuracy and timings | `correctness.csv`, `runtime.csv` |
| Penalty selection | `penalty_grid.csv`, `penalty_choices.csv`, `penalty_cv_real.png` |
| Full results and settings | `proposal_results.json` |

Summaries report mean and sample SD over datasets or outer folds. Use `--resume`
to continue an interrupted run, or `--smoke` for one small synthetic case.
Regenerate tables and plots without refitting with:

```sh
python -m benchmarks.export_results
```

## Inference experiments

After the estimation benchmark, run real-data significance checks:

```sh
python -m benchmarks.real_inference
```

This reuses the saved splits and selected penalties, and writes tables and a plot
to `reports/real_inference/`.

For type-I error, power and original PermCCA comparisons:

```sh
python -m benchmarks.inference --workers 6
python -m pytest -q research/test_permcca_reference.py
```

Settings in `benchmarks/inference.json` specify 500 repetitions and 499
permutations. Outputs go to `reports/inference/`. Use `--resume` after interruption
and reduce `--workers` if needed. The separate small-sample diagnostic is:

```sh
python -m research.check_permutation_size --workers 6
```

It writes tables and figures to `reports/permutation_diagnostics/`. These commands
also run inside the Docker image.

API documentation: [multivariate.rst](docs/source/multivariate.rst).
Example notebooks: [ridge CCA](examples/notebooks/ridge_cancorr.ipynb) and
[permutation tests](examples/notebooks/cancorr_permutation.ipynb).
