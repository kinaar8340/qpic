"""Append-only chain of ShellCube layers.

``RING_SIZES`` is the pic / qvpic ``RingConeChain`` schedule (v10.2). The
double cone in that module repeats the schedule once, for 216 cubes. This
chain grows by appending one ring at a time. It does not import the torch module.

Model: the genesis fiber is ``(GENESIS_ETA, GENESIS_XI1)``. Those coordinates
are a prototype choice, not a theorem. Each child steps ``xi1`` by
``config.FIBER_STEP / ring_size``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from flux_hopf_lib.quaternion import Quaternion

from qpic.block import N_POINTS, Block, genesis_winding_parameters, validate
from qpic.claims import GENESIS_ETA, GENESIS_XI1

# Software fact of RingConeChain.RING_SIZES in pic/src/conduit.py (v10.2).
RING_SIZES = (24, 21, 18, 15, 12, 9, 6, 3)
NUM_RINGS = len(RING_SIZES)
FULL_DOUBLE_CONE = 2 * NUM_RINGS


@dataclass
class Chain:
    """Genesis plus accepted layers. ``height`` is the number of blocks."""

    blocks: list[Block] = field(default_factory=list)

    @classmethod
    def genesis(cls) -> Chain:
        """Closed zero-point ShellCube. Linking is ``None`` only here."""
        max_depth, twist_rate = genesis_winding_parameters()
        identity = Quaternion.identity()
        inner = np.array([[1.0, 0.0, 0.0, 0.0]], dtype=float)
        block = Block(
            index=0,
            ring_size=RING_SIZES[0],
            shards=(identity,),
            eta=GENESIS_ETA,
            xi1=GENESIS_XI1,
            n_points=N_POINTS,
            parent_index=None,
            linking=None,
            max_depth=max_depth,
            twist_rate=twist_rate,
            inner=inner,
            outer=inner.copy(),
        )
        if not validate(None, block):
            raise RuntimeError("genesis block failed validation")
        return cls(blocks=[block])

    @property
    def height(self) -> int:
        return len(self.blocks)

    @property
    def tip(self) -> Block:
        return self.blocks[-1]

    def block_at(self, index: int) -> Block | None:
        if index < 0 or index >= len(self.blocks):
            return None
        block = self.blocks[index]
        if block.index != index:
            return None
        return block

    def up_to(self, index: int) -> Chain:
        """Copy the prefix that ends at ``index``. Blocks themselves are shared."""
        if self.block_at(index) is None:
            raise ValueError(f"no block at index {index}")
        return Chain(blocks=list(self.blocks[: index + 1]))

    def append(self, block: Block) -> bool:
        """Append only when ``validate`` accepts the block against the tip."""
        if not self.blocks:
            return False
        if not validate(self.tip, block):
            return False
        self.blocks.append(block)
        return True

    def is_valid(self) -> bool:
        """True when every layer recomputes cleanly from genesis."""
        if not self.blocks or not validate(None, self.blocks[0]):
            return False
        for parent, block in zip(self.blocks, self.blocks[1:]):
            if not validate(parent, block):
                return False
        return True

    def save(self, path: Path) -> None:
        """Write this chain as JSON. See ``qpic.storage.save``."""
        from qpic.storage import save as save_chain

        save_chain(self, path)

    @classmethod
    def load(cls, path: Path) -> Chain:
        """Load a chain that re-validates from genesis. See ``qpic.storage.load``."""
        from qpic.storage import load as load_chain

        return load_chain(path)
