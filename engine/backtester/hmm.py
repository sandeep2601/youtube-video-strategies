"""Hidden Markov labels that only use the past.

A three-state Gaussian model is refitted at regular intervals on all returns up to that day. Between refits the latest
model reads each new day with a forward pass, so no label ever depends on a later price. (A single fit over the whole
history, or a Viterbi path, would let the future decide what the past is called.)
"""

from __future__ import annotations

from collections import OrderedDict

import numpy as np

STATES = 3
ITERATIONS = 50
_cache: OrderedDict[tuple, np.ndarray] = OrderedDict()


def hidden_labels(close: np.ndarray, min_train: int = 252, every: int = 21) -> np.ndarray:
    """0 bear, 1 sideways, 2 bull for each close, by the average return of the state; -1 before the first fit."""
    close = np.asarray(close, dtype=float)
    key = (close.tobytes(), min_train, every)
    if key not in _cache:
        _cache[key] = _labels(close, min_train, every)
        if len(_cache) > 32:
            _cache.popitem(last=False)
    return _cache[key]


def _labels(close: np.ndarray, min_train: int, every: int) -> np.ndarray:
    out = np.full(len(close), -1, dtype=np.int64)
    x = (close[1:] / close[:-1] - 1) * 100 if len(close) > 1 else np.empty(0)
    if len(x) < min_train:
        return out
    ends = np.arange(min_train, len(x) + 1, every)  # fit k uses the returns before ends[k]
    first, trans, mean, var = _fit(x, ends)
    alpha, _ = _forward(x, first, trans, mean, var)
    t = np.arange(min_train - 1, len(x))
    fit = (t + 1 - min_train) // every
    state = alpha[t, fit].argmax(axis=1)
    rank = mean.argsort(axis=1).argsort(axis=1)
    out[t + 1] = rank[fit, state]
    return out


def _density(x: np.ndarray, mean: np.ndarray, var: np.ndarray) -> np.ndarray:
    d = np.exp(-((x[:, None, None] - mean) ** 2) / (2 * var)) / np.sqrt(2 * np.pi * var)
    return np.maximum(d, 1e-12)  # a day far outside every state must not stop the pass


def _forward(x, first, trans, mean, var):
    """Probability of each state given the returns so far, shaped (day, fit, state), and the scaling factors."""
    b = _density(x, mean, var)
    alpha, scale = np.empty_like(b), np.empty(b.shape[:2])
    a = first * b[0]
    for t in range(len(x)):
        if t:
            a = np.matmul(a[:, None, :], trans)[:, 0] * b[t]
        scale[t] = a.sum(axis=1)
        a = a / scale[t][:, None]
        alpha[t] = a
    return alpha, scale


def _fit(x: np.ndarray, ends: np.ndarray):
    """Baum-Welch for every refit at once. Fit k treats days from ends[k] on as if they did not exist."""
    k, n = len(ends), len(x)
    mean, var = np.empty((k, STATES)), np.empty((k, STATES))
    for i, e in enumerate(ends):
        mean[i] = [part.mean() for part in np.array_split(np.sort(x[:e]), STATES)]
        var[i] = x[:e].var() + 1e-6
    first = np.full((k, STATES), 1 / STATES)
    trans = np.tile(np.full((STATES, STATES), 0.05) + np.eye(STATES) * 0.85, (k, 1, 1))
    floor = var * 1e-3
    used = np.arange(n)[:, None] < ends  # (day, fit)
    linked = np.arange(1, n)[:, None] < ends  # the move from day t to t + 1 is inside the fit
    for _ in range(ITERATIONS):
        alpha, scale = _forward(x, first, trans, mean, var)
        b = _density(x, mean, var)
        beta = np.ones((n, k, STATES))
        for t in range(n - 2, -1, -1):
            nxt = b[t + 1] * beta[t + 1] / scale[t + 1][:, None]
            beta[t] = np.where(linked[t][:, None], np.matmul(trans, nxt[:, :, None])[:, :, 0], 1.0)
        gamma = alpha * beta * used[:, :, None]
        ahead = b[1:] * beta[1:] / scale[1:, :, None] * linked[:, :, None]
        moves = np.einsum("tki,tkj->kij", alpha[:-1], ahead) * trans + 1e-6
        weight = gamma.sum(axis=0) + 1e-9
        first = gamma[0] / gamma[0].sum(axis=1, keepdims=True)
        trans = moves / moves.sum(axis=2, keepdims=True)
        mean = np.einsum("tki,t->ki", gamma, x) / weight
        var = np.maximum(np.einsum("tki,tki->ki", gamma, (x[:, None, None] - mean) ** 2) / weight, floor)
    return first, trans, mean, var
