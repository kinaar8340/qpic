"""Blocks, proposals, and recomputed validation.

Stored linking is an audit trail. ``validate`` resamples the fibers and
accepts the number only when it matches that integral and, after the first
link, the parent's stored linking.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np
from numpy.typing import NDArray

from flux_hopf_lib.constants import DEFAULT_MAX_DEPTH, DEFAULT_TWIST_RATE
from flux_hopf_lib.hopf.invariants import wg_from_base
from flux_hopf_lib.quaternion import Quaternion

import qpic.config as config
from qpic.claims import GENESIS_ETA, GENESIS_XI1
from qpic.encode import encode_payload, encode_payload_oam
from qpic.invariants import (
    braiding_ok,
    braiding_phase,
    fiber_curve,
    geometric_winding,
    linking_with_prior,
    radial_ok,
    winding_continuous,
)

# Software fact of this prototype: every fiber is resampled at this count.
N_POINTS = 64

# Discrete Gauss values from the same sampler agree well inside this band.
# A linking of order 1 does not.
_LINKING_ABS_TOL = 1e-9

_SHARD_NORM_TOL = 1e-6

if TYPE_CHECKING:
    from qpic.chain import Chain


@dataclass
class Block:
    """One ShellCube layer in the 24→3 schedule."""

    index: int
    ring_size: int
    shards: tuple[Quaternion, ...]
    eta: float
    xi1: float
    n_points: int
    parent_index: int | None
    linking: float | None
    max_depth: float
    twist_rate: float
    inner: NDArray[np.floating]
    outer: NDArray[np.floating]


def child_fiber_base(parent_eta: float, parent_xi1: float, ring_size: int) -> tuple[float, float]:
    """Model. Child base is ``(parent.eta, parent.xi1 + FIBER_STEP / ring_size)``.

    ``GENESIS_ETA``, ``GENESIS_XI1``, and ``config.FIBER_STEP`` name that choice.
    """
    return (float(parent_eta), float(parent_xi1) + config.FIBER_STEP / float(ring_size))


def propose(chain: Chain, payload: bytes, oam_l: int | None = None) -> Block:
    """Build the next layer. Do not append it.

    Model: the fiber base is the genesis pair on the genesis block, and
    ``child_fiber_base`` on every later block. Ring size follows
    ``RingConeChain.RING_SIZES`` at the new index. Genesis is index 0 and is
    not proposed; the first proposed block is index 1, size 21.

    When ``oam_l`` is set, shards come from ``encode_payload_oam``. That ramp
    is outside consensus. ``validate`` does not read it.
    """
    from qpic.chain import RING_SIZES

    parent = chain.tip
    index = parent.index + 1
    ring_size = RING_SIZES[index % len(RING_SIZES)]
    if oam_l is None:
        shards = tuple(encode_payload(payload))
    else:
        shards = tuple(encode_payload_oam(payload, l=oam_l))
    emb = _shard_rows(shards)
    eta, xi1 = child_fiber_base(parent.eta, parent.xi1, ring_size)
    parent_curve = fiber_curve(parent.eta, parent.xi1, N_POINTS)
    child_curve = fiber_curve(eta, xi1, N_POINTS)
    linking = linking_with_prior(parent_curve, child_curve)
    return Block(
        index=index,
        ring_size=ring_size,
        shards=shards,
        eta=eta,
        xi1=xi1,
        n_points=N_POINTS,
        parent_index=parent.index,
        linking=linking,
        max_depth=parent.max_depth,
        twist_rate=parent.twist_rate,
        inner=emb,
        outer=emb.copy(),
    )


def validate(parent: Block | None, block: Block) -> bool:
    """Recompute invariants. Reject the block when any check fails.

    Decoding is not called. Genesis is the only block with ``parent is None``
    and ``linking is None``. Linking continuity is Model: later layers must
    match the parent's stored linking. That rule is not a theorem about the
    Gauss integral.
    """
    from qpic.chain import RING_SIZES

    if block.n_points != N_POINTS:
        return False
    if block.ring_size != RING_SIZES[block.index % len(RING_SIZES)]:
        return False
    if not _shards_ok(block.shards):
        return False
    if not radial_ok(block.inner, block.outer):
        return False

    winding = geometric_winding(block.max_depth, block.twist_rate)
    if parent is None:
        return _validate_genesis(block, winding)

    if block.parent_index != parent.index or block.index != parent.index + 1:
        return False
    if parent.n_points != N_POINTS:
        return False
    eta, xi1 = child_fiber_base(parent.eta, parent.xi1, block.ring_size)
    if abs(block.eta - eta) > _LINKING_ABS_TOL or abs(block.xi1 - xi1) > _LINKING_ABS_TOL:
        return False
    prior = geometric_winding(parent.max_depth, parent.twist_rate)
    if not winding_continuous(winding, prior):
        return False
    if not _braiding_ok(block):
        return False
    return _linking_ok(parent, block)


def _validate_genesis(block: Block, winding: float) -> bool:
    if block.index != 0 or block.parent_index is not None or block.linking is not None:
        return False
    if abs(block.eta - GENESIS_ETA) > _LINKING_ABS_TOL or abs(block.xi1 - GENESIS_XI1) > _LINKING_ABS_TOL:
        return False
    target = wg_from_base(350.0)
    if not winding_continuous(winding, target):
        return False
    return _braiding_ok(block)


def _braiding_ok(block: Block) -> bool:
    curve = fiber_curve(block.eta, block.xi1, block.n_points)
    return braiding_ok(braiding_phase(curve))


def _linking_ok(parent: Block, block: Block) -> bool:
    """Finite recomputed linking, equal to the recorded value.

    Model. When the parent is genesis, that finite value becomes the chain
    linking. Later layers must match the parent's stored linking. ``None`` is
    legal only on genesis, which does not call this function. The rule is not
    a theorem about the Gauss integral.
    """
    if block.linking is None or (parent.linking is None and parent.index != 0):
        return False
    parent_curve = fiber_curve(parent.eta, parent.xi1, parent.n_points)
    child_curve = fiber_curve(block.eta, block.xi1, block.n_points)
    recomputed = linking_with_prior(parent_curve, child_curve)
    if not _close_linking(block.linking, recomputed):
        return False
    if parent.linking is None:
        return parent.index == 0 and math.isfinite(recomputed)
    return _close_linking(parent.linking, recomputed)


def _close_linking(recorded: float, recomputed: float) -> bool:
    if not math.isfinite(recorded) or not math.isfinite(recomputed):
        return False
    return abs(recorded - recomputed) <= _LINKING_ABS_TOL


def _shards_ok(shards: tuple[Quaternion, ...]) -> bool:
    if len(shards) == 0:
        return False
    for shard in shards:
        coords = shard.as_array()
        if not np.isfinite(coords).all():
            return False
        if abs(shard.norm() - 1.0) > _SHARD_NORM_TOL:
            return False
    return True


def _shard_rows(shards: tuple[Quaternion, ...]) -> NDArray[np.floating]:
    return np.stack([shard.as_array() for shard in shards], axis=0)


def genesis_winding_parameters() -> tuple[float, float]:
    """Pic defaults used by the genesis block."""
    return (DEFAULT_MAX_DEPTH, DEFAULT_TWIST_RATE)
