"""Fork choice and rejection at the node."""

import numpy as np

from qpic.block import propose
from qpic.chain import Chain
from qpic.node import Node


def test_valid_proposal_extends_the_canonical_chain():
    node = Node()
    block = propose(node.chains[0], b"one!")
    assert node.receive(block)
    assert node.canonical().height == 2


def test_longest_fork_wins():
    node = Node()
    first = propose(node.chains[0], b"one!")
    assert node.receive(first)
    second = propose(Chain.genesis(), b"two!")
    assert node.receive(second)
    assert sorted(chain.height for chain in node.chains) == [2, 2]
    grandchild = propose(node.chains[0], b"three")
    assert node.receive(grandchild)
    assert node.canonical().height == 3


def test_broken_radial_block_extends_nothing():
    node = Node()
    block = propose(node.chains[0], b"bad!")
    block.inner = np.zeros_like(block.inner)
    block.outer = np.zeros_like(block.outer)
    assert node.receive(block) is False
    assert all(chain.height == 1 for chain in node.chains)
    assert node.canonical().height == 1
