"""JSON save and load re-validates every layer."""

import json

import pytest
from flux_hopf_lib.hopf.invariants import wg_from_base

from qpic.block import propose
from qpic.chain import Chain
from qpic.invariants import geometric_winding, shell_differential, shell_norm
from qpic.node import Node


def _three() -> Chain:
    chain = Chain.genesis()
    assert chain.append(propose(chain, b"one!"))
    assert chain.append(propose(chain, b"two!"))
    assert chain.height == 3
    return chain


def test_save_and_load_keep_tip_invariants(tmp_path):
    chain = _three()
    path = tmp_path / "chain.json"
    chain.save(path)
    loaded = Chain.load(path)
    assert loaded.height == chain.height
    assert loaded.tip.index == chain.tip.index
    assert loaded.tip.parent_index == chain.tip.parent_index
    assert loaded.tip.eta == pytest.approx(chain.tip.eta)
    assert loaded.tip.xi1 == pytest.approx(chain.tip.xi1)
    assert loaded.tip.linking == pytest.approx(chain.tip.linking)
    assert loaded.tip.ring_size == chain.tip.ring_size
    assert geometric_winding(loaded.tip.max_depth, loaded.tip.twist_rate) == pytest.approx(
        wg_from_base(350.0), abs=1e-9
    )
    assert shell_norm(shell_differential(loaded.tip.inner, loaded.tip.outer)) == pytest.approx(
        1.0, abs=5e-5
    )
    assert loaded.is_valid()


def test_tampered_json_is_rejected(tmp_path):
    chain = _three()
    path = tmp_path / "chain.json"
    chain.save(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["blocks"][1]["twist_rate"] = 1.0
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="re-validation"):
        Chain.load(path)


def test_node_rewrites_the_canonical_chain(tmp_path):
    path = tmp_path / "node.json"
    node = Node(storage_path=path)
    assert node.receive(propose(node.chains[0], b"one!"))
    assert node.receive(propose(node.canonical(), b"two!"))
    restored = Node(storage_path=path)
    assert restored.canonical().height == 3
    assert restored.canonical().tip.linking == pytest.approx(node.canonical().tip.linking)
