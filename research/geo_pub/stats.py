"""Independent NumPy/SciPy metric arithmetic for GEO-PUB/1 and FIOT-CNN/2.

Deliberately separate from ``geoml.openset_metrics`` so the audit can compare
two implementations. Unknown is the positive population; larger score means
more unknown-like; a sample is rejected when its score is strictly above the
frozen threshold.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import beta, rankdata


def auroc(known, unknown) -> float:
    """P(unknown score > known score) + 0.5 P(tie), by the rank-sum identity."""
    known, unknown = np.asarray(known, float), np.asarray(unknown, float)
    if not len(known) or not len(unknown):
        raise ValueError("both populations must be nonempty")
    ranks = rankdata(np.concatenate((known, unknown)))
    u = ranks[len(known):].sum() - len(unknown) * (len(unknown) + 1) / 2
    return float(u / (len(known) * len(unknown)))


def average_precision(known, unknown) -> float:
    """Step-integral average precision with tied scores entering together."""
    scores = np.concatenate((known, unknown))
    positive = np.r_[np.zeros(len(known), bool), np.ones(len(unknown), bool)]
    order = np.argsort(-scores, kind="stable")
    scores, positive = scores[order], positive[order]
    ends = np.flatnonzero(np.r_[scores[1:] != scores[:-1], True])
    tp = np.cumsum(positive)[ends]
    precision = tp / (ends + 1)
    recall = np.r_[0.0, tp / len(unknown)]
    return float(np.sum(np.diff(recall) * precision))


def fpr_at_tpr(known, unknown, target: float = 0.95) -> float:
    """Known fraction flagged at the loosest threshold that flags >= target of the unknowns."""
    known, unknown = np.asarray(known, float), np.asarray(unknown, float)
    need = int(np.ceil(target * len(unknown) - 1e-9))
    threshold = np.sort(unknown)[::-1][need - 1]
    return float(np.mean(known >= threshold))


def oscr(known, unknown, known_correct) -> float:
    """Area under correct-known acceptance vs unknown false acceptance (ties linear)."""
    scores = np.concatenate((known, unknown))
    is_unknown = np.r_[np.zeros(len(known), bool), np.ones(len(unknown), bool)]
    correct = np.r_[np.asarray(known_correct, bool), np.zeros(len(unknown), bool)]
    order = np.argsort(scores, kind="stable")
    ends = np.flatnonzero(np.r_[scores[order][1:] != scores[order][:-1], True])
    x = np.r_[0.0, np.cumsum(is_unknown[order])[ends] / len(unknown)]
    y = np.r_[0.0, np.cumsum(correct[order])[ends] / len(known)]
    return float(np.sum((x[1:] - x[:-1]) * (y[1:] + y[:-1]) * 0.5))


def rejection_counts(scores, threshold: float) -> tuple[int, int]:
    scores = np.asarray(scores, float)
    return int(np.sum(scores > threshold)), int(len(scores))


def exact_interval(k: int, n: int, level: float = 0.95) -> tuple[float, float]:
    """Clopper-Pearson interval for a binomial proportion (records treated as independent)."""
    if n < 1 or not 0 <= k <= n:
        raise ValueError("need 0 <= k <= n and n >= 1")
    a = (1 - level) / 2
    low = 0.0 if k == 0 else float(beta.ppf(a, k, n - k + 1))
    high = 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k))
    return low, high


def ece(probabilities, labels, n_bins: int = 15) -> float:
    """Top-label expected calibration error with equal-width bins (lo, hi]."""
    confidence, correct = probabilities.max(1), probabilities.argmax(1) == labels
    index = np.clip(np.ceil(confidence * n_bins).astype(int) - 1, 0, n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        sel = index == b
        if sel.any():
            total += sel.mean() * abs(correct[sel].mean() - confidence[sel].mean())
    return float(total)


def group_resamples(groups, n_boot: int, seed: int):
    """Yield row-index arrays that resample whole groups with replacement.

    The first yielded array is the identity (the point estimate). All rows of
    one group move together, so paired variants are never treated as i.i.d.
    """
    groups = np.asarray(groups)
    ids, inverse = np.unique(groups, return_inverse=True)
    order = np.argsort(inverse, kind="stable")
    bounds = np.r_[0, np.cumsum(np.bincount(inverse, minlength=len(ids)))]
    members = [order[bounds[i]:bounds[i + 1]] for i in range(len(ids))]
    yield np.arange(len(groups))
    rng = np.random.default_rng(seed)
    for _ in range(n_boot):
        pick = rng.integers(0, len(ids), len(ids))
        yield np.concatenate([members[i] for i in pick])


def percentile_interval(values, level: float = 0.95) -> list:
    values = np.asarray(values, float)
    values = values[np.isfinite(values)]
    if not len(values):
        return [None, None]
    a = 100 * (1 - level) / 2
    return [float(np.percentile(values, a)), float(np.percentile(values, 100 - a))]
