import numpy as np
import pytest

from research.geo_pub.scores import fit_knn, fit_vim
from research.geo_pub.stats import auroc, rejection_counts, exact_interval


def test_knn_distance_matches_bruteforce_and_ranks_far_points_higher():
    rng = np.random.default_rng(0)
    train = rng.normal(size=(40, 6)) + 5
    scorer = fit_knn(train, 3)
    near, far = train[:5] + 0.01, -train[:5]
    unit = lambda v: v / np.linalg.norm(v, axis=1, keepdims=True)
    brute = np.sort(np.linalg.norm(unit(near)[:, None] - unit(train)[None], axis=2), axis=1)[:, 2]
    assert np.allclose(scorer.score(near), brute, atol=1e-7)
    assert scorer.score(far).min() > scorer.score(near).max()
    assert np.all(scorer.score(train, exclude_self=True) >= scorer.score(train) - 1e-12)
    with pytest.raises(ValueError):
        fit_knn(train, 40)


def test_vim_scores_off_subspace_points_higher():
    rng = np.random.default_rng(1)
    basis = np.linalg.qr(rng.normal(size=(8, 8)))[0]
    train = rng.normal(size=(200, 3)) @ basis[:, :3].T * 3 + rng.normal(size=(200, 8)) * 0.01
    weight, bias = rng.normal(size=(4, 8)), np.zeros(4)
    scorer = fit_vim(train, train @ weight.T, weight, bias, 3)
    inside = rng.normal(size=(20, 3)) @ basis[:, :3].T * 3
    outside = inside + 5 * basis[:, 5]
    same_logits = inside @ weight.T
    assert np.all(scorer.score(outside, same_logits) > scorer.score(inside, same_logits))
    assert scorer.alpha > 0


def test_auroc_rank_formula_and_ties():
    assert auroc(np.array([0., 1.]), np.array([2., 3.])) == 1.0
    assert auroc(np.array([1., 1.]), np.array([1., 1.])) == 0.5
    assert auroc(np.array([0., 2.]), np.array([1., 1.])) == 0.5


def test_rejection_is_strictly_above_threshold():
    assert rejection_counts(np.array([1., 2., 3.]), 2.0) == (1, 3)


def test_exact_interval_contains_estimate_and_handles_zero():
    low, high = exact_interval(0, 16)
    assert low == 0.0 and 0.15 < high < 0.25
    low, high = exact_interval(8, 16)
    assert low < 0.5 < high
