"""Ridge CV and permutation inference on the untouched TCGA test subjects.

Run from the repository root: python -m benchmarks.worked_example
"""

import csv
from itertools import product
import json
from pathlib import Path

from threadpoolctl import threadpool_limits

from benchmarks.methods import paired_corr
from benchmarks.real_data import load_tcga
from statsmodels.multivariate.cancorr import CanCorr, select_cancorr_penalty

ROOT = Path(__file__).resolve().parents[1]


@threadpool_limits.wrap(limits=1)
def main():
    """Tune on 150 training subjects and evaluate once on the published 70."""
    data = load_tcga()
    settings = json.loads((ROOT / "benchmarks/proposal.json").read_text())
    selected = select_cancorr_penalty(
        data.y,
        data.x,
        list(product(settings["penalty_values"], repeat=2)),
        cv=settings["cv"],
        standardize=True,
        rng=settings["seed"] + 3000,
    )
    model = selected.model
    d = settings["real_components"]
    train = paired_corr(*[z[:, :d] for z in model.transform(data.x, data.y)])
    u, v = [z[:, :d] for z in model.transform(*data.test)]
    test = paired_corr(u, v)
    ordinary = CanCorr(v, u)
    result = ordinary.permutation_test(n_resamples=9999, rng=20261216)
    out = ROOT / "reports/worked_example"
    out.mkdir(parents=True, exist_ok=True)
    with (out / "tcga.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "component",
                "alpha_x",
                "alpha_y",
                "train_correlation",
                "test_correlation",
                "projected_cca_root",
                "pvalue_closed",
            ]
        )
        for k in range(d):
            writer.writerow(
                [
                    k + 1,
                    *selected.penalty,
                    train[k],
                    test[k],
                    result.cancorr[k],
                    result.pvalues[k],
                ]
            )
    print(f"Selected penalties: {selected.penalty}")
    print(f"Test pair correlations: {test.round(4)}")
    print(result.summary())
    print(f"Saved {out / 'tcga.csv'}")


if __name__ == "__main__":
    main()
