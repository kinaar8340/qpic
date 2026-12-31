"""In-memory node. Fork choice is the longest chain that still validates.

Model: the canonical chain is the longest continuous invariant chain. Ties
keep the chain that was extended first. No signatures and no disk.
"""

from __future__ import annotations

from qpic.block import Block, validate
from qpic.chain import Chain
from qpic.claims import CHILD_XI1_STEP


class Node:
    """Holds every continuous fork that has been accepted."""

    def __init__(self) -> None:
        self.chains: list[Chain] = [Chain.genesis()]

    def receive(self, block: Block) -> bool:
        """Append ``block`` onto every matching tip, or fork from an ancestor.

        A match is the parent index plus the parent fiber ``(eta, xi1)`` the
        block was built from. Returns whether any chain grew.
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
        return grew

    def canonical(self) -> Chain:
        """Longest chain that still validates from genesis. Ties keep the earlier one."""
        valid = [chain for chain in self.chains if _valid_from_genesis(chain)]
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
    expected_xi1 = parent.xi1 + CHILD_XI1_STEP / block.ring_size
    return abs(block.xi1 - expected_xi1) <= 1e-9


def _valid_from_genesis(chain: Chain) -> bool:
    if not chain.blocks or not validate(None, chain.blocks[0]):
        return False
    for parent, block in zip(chain.blocks, chain.blocks[1:]):
        if not validate(parent, block):
            return False
    return True
