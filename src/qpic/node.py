"""Node with optional JSON storage of the canonical chain.

Model: the canonical chain is the longest continuous invariant chain. Ties
keep the chain that was extended first. No signatures. When ``storage_path``
is set, a successful append rewrites that file with the canonical chain.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

import qpic.config as config
from qpic.block import Block
from qpic.chain import Chain

if TYPE_CHECKING:
    from qpic.peer import Peer


class Node:
    """Holds every continuous fork that has been accepted."""

    def __init__(self, storage_path: Path | None = None) -> None:
        self.storage_path = None if storage_path is None else Path(storage_path)
        self.peers: list[Node] = []
        self._peer_group: Peer | None = None
        if self.storage_path is not None and self.storage_path.is_file():
            self.chains = [Chain.load(self.storage_path)]
        else:
            self.chains = [Chain.genesis()]

    def receive(self, block: Block) -> bool:
        """Append ``block`` onto every matching tip, or fork from an ancestor.

        A match is the parent index plus the parent fiber ``(eta, xi1)`` the
        block was built from. Returns whether any chain grew. A set storage
        path is rewritten with the canonical chain after a successful append.
        When that append makes the canonical chain longer, the new tip is
        gossiped to the in-process peer group.
        """
        if self._has_block(block):
            return False
        height_before = self.canonical().height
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
        if grew and self.canonical().height > height_before:
            self._gossip_tip()
        return grew

    def sync(self) -> None:
        """Run one tip exchange with the in-process peer group."""
        group = self._peer_group
        if group is not None:
            group.exchange_tips()

    def _gossip_tip(self) -> None:
        group = self._peer_group
        if group is None:
            return
        group.gossip_block(self.canonical().tip, origin=self)

    def _has_block(self, block: Block) -> bool:
        for chain in self.chains:
            found = chain.block_at(block.index)
            if found is not None and _same_block(found, block):
                return True
        return False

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


def _same_block(left: Block, right: Block) -> bool:
    if (left.index, left.parent_index, left.ring_size, left.n_points) != (
        right.index,
        right.parent_index,
        right.ring_size,
        right.n_points,
    ):
        return False
    if abs(left.eta - right.eta) > 1e-9 or abs(left.xi1 - right.xi1) > 1e-9:
        return False
    if len(left.shards) != len(right.shards):
        return False
    for left_shard, right_shard in zip(left.shards, right.shards):
        if not np.allclose(left_shard.as_array(), right_shard.as_array(), atol=1e-9):
            return False
    return np.allclose(left.inner, right.inner, atol=1e-9) and np.allclose(
        left.outer, right.outer, atol=1e-9
    )


def _built_from(parent: Block, block: Block) -> bool:
    if block.parent_index != parent.index:
        return False
    if abs(block.eta - parent.eta) > 1e-9:
        return False
    expected_xi1 = parent.xi1 + config.FIBER_STEP / block.ring_size
    return abs(block.xi1 - expected_xi1) <= 1e-9
