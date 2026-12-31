"""JSON storage for a validated chain.

No torch and no pickle. Arrays are lists. Load recomputes linking, then
rejects the file unless every layer validates from genesis.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from flux_hopf_lib.quaternion import Quaternion

from qpic.block import Block
from qpic.chain import RING_SIZES, Chain
from qpic.invariants import fiber_curve, linking_with_prior

_BLOCK_FIELDS = (
    "index",
    "shards",
    "eta",
    "xi1",
    "n_points",
    "parent_index",
    "max_depth",
    "twist_rate",
    "inner",
    "outer",
)


def save(chain: Chain, path: Path) -> None:
    """Write ``chain`` if it still validates from genesis."""
    if not chain.is_valid():
        raise ValueError("refusing to save a chain that does not validate")
    payload = {"blocks": [_block_to_json(block) for block in chain.blocks]}
    Path(path).write_text(json.dumps(payload), encoding="utf-8")


def load(path: Path) -> Chain:
    """Read a chain and re-validate every layer from genesis.

    Raises ``ValueError`` when the file is unreadable or any layer fails.
    """
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeError) as exc:
        raise ValueError("stored chain could not be read") from exc
    if not isinstance(data, dict) or not isinstance(data.get("blocks"), list):
        raise ValueError("stored chain has no block list")
    if len(data["blocks"]) == 0:
        raise ValueError("stored chain is empty")
    try:
        blocks = [_block_from_json(item) for item in data["blocks"]]
        _attach_linking(blocks)
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("stored chain could not be restored") from exc
    chain = Chain(blocks=blocks)
    if not chain.is_valid():
        raise ValueError("stored chain failed re-validation")
    return chain


def _block_to_json(block: Block) -> dict[str, object]:
    return {
        "index": block.index,
        "shards": [shard.as_array().tolist() for shard in block.shards],
        "eta": block.eta,
        "xi1": block.xi1,
        "n_points": block.n_points,
        "parent_index": block.parent_index,
        "max_depth": block.max_depth,
        "twist_rate": block.twist_rate,
        "inner": np.asarray(block.inner, dtype=float).tolist(),
        "outer": np.asarray(block.outer, dtype=float).tolist(),
    }


def _block_from_json(raw: object) -> Block:
    if not isinstance(raw, dict):
        raise ValueError("block is not an object")
    missing = [name for name in _BLOCK_FIELDS if name not in raw]
    if missing:
        raise ValueError("block is missing fields")
    index = _as_int(raw["index"])
    n_points = _as_int(raw["n_points"])
    parent = raw["parent_index"]
    parent_index = None if parent is None else _as_int(parent)
    shards = _shards(raw["shards"])
    return Block(
        index=index,
        ring_size=RING_SIZES[index % len(RING_SIZES)],
        shards=shards,
        eta=_as_float(raw["eta"]),
        xi1=_as_float(raw["xi1"]),
        n_points=n_points,
        parent_index=parent_index,
        linking=None,
        max_depth=_as_float(raw["max_depth"]),
        twist_rate=_as_float(raw["twist_rate"]),
        inner=np.asarray(raw["inner"], dtype=float),
        outer=np.asarray(raw["outer"], dtype=float),
    )


def _attach_linking(blocks: list[Block]) -> None:
    """Genesis linking stays ``None``. Later layers store a fresh integral."""
    blocks[0].linking = None
    for parent, block in zip(blocks, blocks[1:]):
        block.linking = linking_with_prior(
            fiber_curve(parent.eta, parent.xi1, parent.n_points),
            fiber_curve(block.eta, block.xi1, block.n_points),
        )


def _shards(raw: object) -> tuple[Quaternion, ...]:
    if not isinstance(raw, list) or len(raw) == 0:
        raise ValueError("shards are missing")
    shards: list[Quaternion] = []
    for row in raw:
        if not isinstance(row, list) or len(row) != 4:
            raise ValueError("shard must have four components")
        w, x, y, z = (_as_float(part) for part in row)
        shards.append(Quaternion(w, x, y, z))
    return tuple(shards)


def _as_int(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("expected an integer")
    return value


def _as_float(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("expected a number")
    return float(value)
