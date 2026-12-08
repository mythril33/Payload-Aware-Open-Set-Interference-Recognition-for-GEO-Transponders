"""Two additional post-hoc unknown scores, fitted on known training outputs only.

Larger values always mean more unknown-like. Neither score has a tuned
hyperparameter in GEO-PUB/1: ``k`` and the principal dimension are fixed in
``configs/geo_pub.json`` before any test inference.

* Deep k-nearest-neighbour distance (Sun et al., ICML 2022): Euclidean distance
  from the L2-normalized embedding to its k-th nearest L2-normalized training
  embedding. Non-parametric: no Gaussian class-conditional assumption.
* ViM, virtual-logit matching (Wang et al., CVPR 2022): the norm of the
  embedding component outside the training principal subspace, scaled to the
  training logit level, minus the log-sum-exp of the logits. The embedding
  origin is ``-pinv(W) b`` of the linear head.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def _matrix(values, name):
    x = np.asarray(values, dtype=np.float64)
    if x.ndim != 2 or not all(x.shape) or not np.isfinite(x).all():
        raise ValueError(f"{name} must be a nonempty finite [N, D] array")
    return x


def _logsumexp(z):
    m = z.max(axis=1)
    return m + np.log(np.exp(z - m[:, None]).sum(axis=1))


@dataclass(frozen=True)
class KnnScorer:
    reference: np.ndarray   # L2-normalized training embeddings
    k: int

    def score(self, embeddings, exclude_self: bool = False) -> np.ndarray:
        """k-th nearest training distance; ``exclude_self`` drops the zero self-match."""
        x = _normalize(_matrix(embeddings, "embeddings"))
        if x.shape[1] != self.reference.shape[1]:
            raise ValueError("embedding width does not match the fitted scorer")
        squared = np.maximum(2.0 - 2.0 * x @ self.reference.T, 0.0)
        rank = self.k + (1 if exclude_self else 0)
        return np.sqrt(np.partition(squared, rank - 1, axis=1)[:, rank - 1])


def _normalize(x):
    norm = np.linalg.norm(x, axis=1, keepdims=True)
    return x / np.maximum(norm, 1e-12)


def fit_knn(train_embeddings, k: int) -> KnnScorer:
    x = _matrix(train_embeddings, "training embeddings")
    if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k < len(x):
        raise ValueError("k must be an integer in [1, N)")
    return KnnScorer(_normalize(x), k)


@dataclass(frozen=True)
class VimScorer:
    origin: np.ndarray
    null_space: np.ndarray   # [D, D - principal_dim] orthonormal residual basis
    alpha: float

    def score(self, embeddings, logits) -> np.ndarray:
        x, z = _matrix(embeddings, "embeddings"), _matrix(logits, "logits")
        if x.shape[1] != len(self.origin) or len(x) != len(z):
            raise ValueError("embeddings/logits do not match the fitted scorer")
        residual = np.linalg.norm((x - self.origin) @ self.null_space, axis=1)
        return self.alpha * residual - _logsumexp(z)


def fit_vim(train_embeddings, train_logits, weight, bias, principal_dim: int) -> VimScorer:
    x, z = _matrix(train_embeddings, "training embeddings"), _matrix(train_logits, "training logits")
    w, b = _matrix(weight, "head weight"), np.asarray(bias, dtype=np.float64)
    d = x.shape[1]
    if w.shape != (z.shape[1], d) or b.shape != (z.shape[1],) or len(x) != len(z):
        raise ValueError("head parameters do not match embeddings/logits")
    if isinstance(principal_dim, bool) or not isinstance(principal_dim, int) or not 1 <= principal_dim < d:
        raise ValueError("principal_dim must be an integer in [1, D)")
    origin = -np.linalg.pinv(w) @ b
    centered = x - origin
    eigenvalues, eigenvectors = np.linalg.eigh(centered.T @ centered / len(x))
    null_space = eigenvectors[:, np.argsort(eigenvalues)[::-1][principal_dim:]]
    residual = np.linalg.norm(centered @ null_space, axis=1)
    total = float(residual.sum())
    if not np.isfinite(total) or total <= 0:
        raise ValueError("training embeddings have no residual energy outside the principal subspace")
    return VimScorer(origin, np.ascontiguousarray(null_space), float(z.max(axis=1).sum() / total))
