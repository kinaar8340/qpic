"""Chain append, rejection, linking continuity, and genesis."""

import math

import numpy as np
import pytest
from flux_hopf_lib.hopf.invariants import wg_from_base

from qpic.block import propose, validate
from qpic.chain import RING_SIZES, Chain
from qpic.invariants import (
    braiding_phase,
    fiber_curve,
    geometric_winding,
    linking_with_prior,
    radial_ok,
    shell_differential,
    shell_norm,
)


def _cone() -> Chain:
    chain = Chain.genesis()
    for i in range(7):
        assert chain.append(propose(chain, f"layer-{i}".encode()))
    return chain


def test_one_cone_preserves_norm_and_winding():
    chain = _cone()
    assert chain.height == 8
    assert [block.ring_size for block in chain.blocks] == list(RING_SIZES)
    target = geometric_winding()
    for block in chain.blocks:
        assert shell_norm(shell_differential(block.inner, block.outer)) == pytest.approx(1.0, abs=5e-5)
        assert geometric_winding(block.max_depth, block.twist_rate) == pytest.approx(target, abs=1e-9)


def test_linking_matches_parent_after_genesis():
    chain = _cone()
    assert chain.blocks[0].linking is None
    assert all(block.linking is not None for block in chain.blocks[1:])
    assert math.isfinite(chain.blocks[1].linking)
    for parent, child in zip(chain.blocks[1:], chain.blocks[2:]):
        recomputed = linking_with_prior(
            fiber_curve(parent.eta, parent.xi1, parent.n_points),
            fiber_curve(child.eta, child.xi1, child.n_points),
        )
        assert recomputed == pytest.approx(parent.linking, abs=1e-9)
        assert child.linking == pytest.approx(recomputed, abs=1e-9)


def test_linking_that_differs_from_the_parent_is_rejected():
    chain = Chain.genesis()
    assert chain.append(propose(chain, b"aaaa"))
    assert chain.append(propose(chain, b"bbbb"))
    nxt = propose(chain, b"cccc")
    chain.tip.linking = 1.0
    height = chain.height
    assert chain.append(nxt) is False
    assert chain.height == height


def test_zero_embeddings_are_rejected():
    chain = Chain.genesis()
    block = propose(chain, b"boom")
    block.inner = np.zeros_like(block.inner)
    block.outer = np.zeros_like(block.outer)
    assert radial_ok(block.inner, block.outer) is False
    assert chain.append(block) is False
    assert chain.height == 1


def test_discontinuous_winding_is_rejected():
    chain = Chain.genesis()
    block = propose(chain, b"twist")
    block.twist_rate = 1.0
    assert chain.append(block) is False
    assert chain.height == 1


def test_nondefault_braiding_window_is_rejected(monkeypatch: pytest.MonkeyPatch):
    chain = Chain.genesis()
    block = propose(chain, b"window")
    phase = braiding_phase(fiber_curve(block.eta, block.xi1, block.n_points))
    monkeypatch.setattr("qpic.config.BRAIDING_WINDOW", (phase + 0.2, phase + 0.4))
    assert validate(chain.tip, block) is False
    assert chain.append(block) is False
    assert chain.height == 1


def test_nondefault_fiber_step_is_rejected(monkeypatch: pytest.MonkeyPatch):
    chain = Chain.genesis()
    block = propose(chain, b"step!!")
    assert validate(chain.tip, block)
    monkeypatch.setattr("qpic.config.FIBER_STEP", 1.0)
    assert validate(chain.tip, block) is False
    assert chain.append(block) is False
    assert chain.height == 1


def test_genesis_continuity():
    chain = Chain.genesis()
    genesis = chain.tip
    assert genesis.parent_index is None
    assert genesis.linking is None
    assert shell_norm(shell_differential(genesis.inner, genesis.outer)) == pytest.approx(1.0, abs=5e-5)
    assert geometric_winding(genesis.max_depth, genesis.twist_rate) == pytest.approx(wg_from_base(350.0), abs=1e-9)
    block = propose(chain, b"next")
    assert block.parent_index == 0
    assert block.ring_size == RING_SIZES[1]
    assert validate(genesis, block)
    assert chain.append(block)
    assert chain.blocks[1].parent_index == 0
