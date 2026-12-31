"""In-process gossip and tip exchange. No disk and no sockets."""

import numpy as np

from qpic.block import propose
from qpic.peer import Peer
from qpic.node import Node


def test_gossip_delivers_a_valid_layer():
    origin = Node()
    peer = Node()
    Peer([origin, peer])
    block = propose(origin.canonical(), b"one!")
    assert origin.receive(block)
    assert peer.canonical().height == origin.canonical().height == 2


def test_sync_adopts_a_longer_chain():
    origin = Node()
    peer = Node()
    Peer([origin, peer])
    chain = origin.canonical()
    assert chain.append(propose(chain, b"one!"))
    assert chain.append(propose(chain, b"two!"))
    assert peer.canonical().height == 1
    origin.sync()
    assert peer.canonical().height == origin.canonical().height == 3
    assert peer.canonical().tip.index == origin.canonical().tip.index
    assert peer.canonical().is_valid()


def test_gossip_rejects_a_broken_block():
    origin = Node()
    peer = Node()
    group = Peer([origin, peer])
    block = propose(origin.canonical(), b"bad!")
    block.inner = np.zeros_like(block.inner)
    block.outer = np.zeros_like(block.outer)
    group.gossip_block(block)
    assert origin.canonical().height == 1
    assert peer.canonical().height == 1
    assert all(node.canonical().height == 1 for node in group.nodes)