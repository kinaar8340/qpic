"""In-process peer gossip. No sockets and no wire format.

A ``Peer`` group holds ``Node`` objects. ``gossip_block`` delivers one block
to the other nodes. ``exchange_tips`` offers each canonical chain, identified
by its tip. A node adopts that chain only when it is longer and still
validates from genesis.
"""

from __future__ import annotations

from qpic.block import Block
from qpic.chain import Chain
from qpic.node import Node


class Peer:
    """In-memory group of nodes. References only."""

    def __init__(self, nodes: list[Node]) -> None:
        self.nodes = list(nodes)
        for node in self.nodes:
            node.peers = [other for other in self.nodes if other is not node]
            node._peer_group = self

    def gossip_block(self, block: Block, *, origin: Node | None = None) -> None:
        """Call ``receive`` on every node except the origin."""
        for node in self.nodes:
            if node is origin:
                continue
            node.receive(block)

    def exchange_tips(self) -> None:
        """Offer each canonical tip. Shorter nodes adopt a longer valid chain."""
        offered = [(node, node.canonical()) for node in self.nodes]
        if not offered:
            return
        _best, best_chain = max(offered, key=lambda item: item[1].height)
        if not best_chain.is_valid():
            return
        for node, chain in offered:
            if best_chain.height > chain.height:
                node.chains.append(Chain(blocks=list(best_chain.blocks)))
