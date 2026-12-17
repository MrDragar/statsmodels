"""Integration check against the downloaded original PermCCA using Octave."""

import numpy as np
from numpy.testing import assert_allclose


def test_original_permcca_runs_unmodified_with_identical_permutations(tmp_path):
    from research.check_permcca import compare_cases

    rng = np.random.default_rng(54)
    x, y = rng.normal(size=(12, 3)), rng.normal(size=(12, 3))
    y[:, :2] = 0.99999 * x[:, :2] + np.sqrt(1 - 0.99999**2) * y[:, :2]
    cases = [
        {
            "x": x,
            "y": y,
            "permutation_seed": 31,
            "n_resamples": 39,
            "label": "strong_previous",
            "variant": "raw",
        }
    ]
    rows = compare_cases(cases, tmp_path)
    assert len(rows) == 3
    assert max(row["root_abs_error"] for row in rows) < 1e-12
    assert_allclose(
        [row["pvalue_python"] for row in rows],
        [row["pvalue_permcca"] for row in rows],
        atol=1e-14,
    )
