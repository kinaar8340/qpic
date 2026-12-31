"""Invariant wrappers.

Radial differential, geometric winding, and braiding phase follow pic v10.2
``ShellCube`` and ``TwistedHelicalConduit`` (same formulas in qvpic). Quaternion
products and the linking integral come from ``flux_hopf_lib``.

Hypothesis: ``350/π`` is not claimed as a physical law. Equality with
``wg_from_base(350)`` is the software fact of the pic defaults
(``max_depth=56``, ``twist_rate=12.5``).
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import NDArray

from flux_hopf_lib.constants import DEFAULT_MAX_DEPTH, DEFAULT_TWIST_RATE, PI
from flux_hopf_lib.hopf.fibration import linking_number_pair, sample_fiber
from flux_hopf_lib.hopf.invariants import wg_from_base
from flux_hopf_lib.quaternion import q_conj, q_mult, q_normalize

import qpic.config as config

Array = NDArray[np.floating]

# Theorem: inscribed radius 1, circumscribed radius √3.
INNER_SCALE = 1.0
OUTER_SCALE = math.sqrt(3.0)

# Software fact of pic ``F.normalize(..., eps=1e-6)``.
_NORMALIZE_EPS = 1e-6

# Acceptance of the reported shell norm at four decimal places (1.0000).
_SHELL_ABS_TOL = 5e-5

# Software fact shared with winding continuity.
_WINDING_ABS_TOL = 1e-9


def shell_differential(
    inner: Array,
    outer: Array,
    *,
    inner_scale: float = INNER_SCALE,
    outer_scale: float = OUTER_SCALE,
) -> Array:
    """Pic ShellCube radial differential.

    ``diff = outer * outer_scale - inner * inner_scale``, then divide by
    ``max(||diff||, 1e-6)`` on the last axis. Theorem scales are the defaults.
    A caller that passes another scale is a test-only probe of this formula.
    """
    inner_arr = np.asarray(inner, dtype=float)
    outer_arr = np.asarray(outer, dtype=float)
    diff = outer_arr * outer_scale - inner_arr * inner_scale
    norm = np.linalg.norm(diff, axis=-1, keepdims=True)
    return diff / np.maximum(norm, _NORMALIZE_EPS)


def shell_norm(differential: Array) -> float:
    """Mean per-row norm of a radial differential.

    Software fact: pic reports ``shell_feats.norm(dim=-1).mean()``, so several
    unit rows still read 1.0000.
    """
    rows = np.linalg.norm(np.asarray(differential, dtype=float), axis=-1)
    if rows.size == 0:
        return float("nan")
    return float(np.mean(rows))


def radial_ok(inner: Array, outer: Array) -> bool:
    """True when the public scales yield shell norm 1.0000.

    The public path always uses inscribed 1 and circumscribed √3. A zero
    differential is rejected: division by ``1e-6`` leaves norm 0. Non-finite
    embeddings are rejected.
    """
    inner_arr = np.asarray(inner, dtype=float)
    outer_arr = np.asarray(outer, dtype=float)
    if inner_arr.shape != outer_arr.shape or inner_arr.size == 0:
        return False
    if not np.isfinite(inner_arr).all() or not np.isfinite(outer_arr).all():
        return False
    diff = shell_differential(inner_arr, outer_arr)
    norm = shell_norm(diff)
    return math.isfinite(norm) and abs(norm - 1.0) < _SHELL_ABS_TOL


def geometric_winding(
    max_depth: float = DEFAULT_MAX_DEPTH,
    twist_rate: float = DEFAULT_TWIST_RATE,
) -> float:
    """Pic geometric winding ``(max_depth * twist_rate) / (2π)``.

    With the library defaults this equals ``wg_from_base(350)``. That match is
    a software fact. Calling the number a physical signature is a Hypothesis.
    """
    return float((max_depth * twist_rate) / (2.0 * PI))


def winding_continuous(current: float, prior: float) -> bool:
    """True when both windings match each other and the pic default.

    Software fact: with those defaults the value equals ``wg_from_base(350)``.
    Model: acceptance keeps that shared value (see ``claims``). This is not a
    derivation that physics must use ``350/π``. A different twist rate fails.
    """
    if not math.isfinite(current) or not math.isfinite(prior):
        return False
    target = wg_from_base(350.0)
    return (
        abs(current - prior) <= _WINDING_ABS_TOL
        and abs(current - target) <= _WINDING_ABS_TOL
        and abs(prior - target) <= _WINDING_ABS_TOL
    )


def braiding_phase(curve_xyz: Array) -> float:
    """Pic ``_compute_linking_phase``, in ``[0, 1)``.

    Quaternion multiply and normalize are ``flux_hopf_lib`` functions. The
    curve is ``(N, 3)``. Columns 0 and 1 play the role of the helix positions.
    """
    pos = np.asarray(curve_xyz, dtype=float)
    if pos.ndim != 2 or pos.shape[1] < 2 or pos.shape[0] == 0:
        return float("nan")
    if not np.isfinite(pos).all():
        return float("nan")
    x = pos[:, 0]
    y = pos[:, 1]
    q = np.stack([np.cos(x), np.sin(x), np.zeros_like(x), np.sin(y)], axis=-1)
    q = q_normalize(q)
    link = q_mult(q, q_mult(q, q_conj(q)))
    phase = float(np.mean(link[..., 3]))
    if not math.isfinite(phase):
        return float("nan")
    return float((phase + 1.0) % 1.0)


def braiding_ok(phase: float) -> bool:
    """True when ``phase`` is finite and inside ``config.BRAIDING_WINDOW``.

    Model. The default ``[0, 1)`` interval is a temporary prototype choice,
    not a topological constraint from pic.
    """
    if not math.isfinite(phase):
        return False
    lo, hi = config.BRAIDING_WINDOW
    return lo <= phase < hi


def fiber_curve(eta: float, xi1: float, n_points: int) -> Array:
    """Stereographic Hopf fiber from ``sample_fiber``. Validation resamples."""
    fiber = sample_fiber(float(eta), float(xi1), n_points=int(n_points))
    return np.asarray(fiber["curve_xyz"], dtype=float)


def linking_with_prior(curve_a: Array, curve_b: Array) -> float:
    """Gauss linking integral via ``linking_number_pair``.

    Genesis has no prior. The chain stores that as ``None``, not as zero.
    This function does not invent a linking theorem.
    """
    return float(linking_number_pair(np.asarray(curve_a, dtype=float), np.asarray(curve_b, dtype=float)))
