"""Node with optional JSON storage of the canonical chain.

Model: the canonical chain is the longest continuous invariant chain. Ties
keep the chain that was extended first. No signatures. When ``storage_path``
is set, a successful append rewrites that file with the canonical chain.
"""

from __future__ import annotations

from pathlib import Path

import qpic.config as config
from qpic.block import Block
from qpic.chain import Chain


class Node:
    """Holds every continuous fork that has been accepted."""

    def __init__(self, storage_path: Path | None = None) -> None:
        self.storage_path = None if storage_path is None else Path(storage_path)
        if self.storage_path is not None and self.storage_path.is_file():
            self.chains = [Chain.load(self.storage_path)]
        else:
            self.chains = [Chain.genesis()]

    def receive(self, block: Block) -> bool:
        """Append ``block`` onto every matching tip, or fork from an ancestor.

        A match is the parent index plus the parent fiber ``(eta, xi1)`` the
        block was built from. Returns whether any chain grew. A set storage
        path is rewritten with the canonical chain after a successful append.
        """
        grew = False
        tips = [(chain, chain.tip) for chain in self.chains]
        for chain, tip in tips:
            if _built_from(tip, block) and chain.append(block):
                grew = True
        for chain, tip in tips:
            if block.parent_index is None or tip.index == block.parent_index:
                continue
            parent = chain.block_at(block.parent_index)
            if parent is None or not _built_from(parent, block):
                continue
            forked = chain.up_to(parent.index)
            if forked.append(block):
                self.chains.append(forked)
                grew = True
        if grew and self.storage_path is not None:
            self.canonical().save(self.storage_path)
        return grew

    def canonical(self) -> Chain:
        """Longest chain that still validates from genesis. Ties keep the earlier one."""
        valid = [chain for chain in self.chains if chain.is_valid()]
        if not valid:
            raise RuntimeError("node has no valid chain")
        best = valid[0]
        for chain in valid[1:]:
            if chain.height > best.height:
                best = chain
        return best


def _built_from(parent: Block, block: Block) -> bool:
    if block.parent_index != parent.index:
        return False
    if abs(block.eta - parent.eta) > 1e-9:
        return False
    expected_xi1 = parent.xi1 + config.FIBER_STEP / block.ring_size
    return abs(block.xi1 - expected_xi1) <= 1e-9
