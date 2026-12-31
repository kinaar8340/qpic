"""VQC shard codec. Decode is not required for acceptance."""

import numpy as np
import pytest
from flux_hopf_lib.quaternion import decode_shard, encode_shard

from qpic.block import propose, validate
from qpic.chain import Chain
from qpic.encode import encode_payload, encode_payload_oam
from qpic.node import Node
from qpic.peer import Peer


def test_short_payload_is_one_unit_shard():
    shards = encode_payload(b"VQC!")
    direct = encode_shard(b"VQC!")
    assert len(shards) == 1
    assert shards[0].as_array() == pytest.approx(np.asarray(direct.as_array(), dtype=float))
    assert abs(shards[0].norm() - 1.0) < 1e-6


def test_decode_shard_stays_in_byte_range():
    recovered = decode_shard(encode_shard(b"VQC!"), n_bytes=4)
    assert recovered.shape == (4,)
    assert int(recovered.min()) >= 0
    assert int(recovered.max()) <= 255


def test_oam_shards_are_unit_norm():
    shards = encode_payload_oam(b"VQC!", l=1)
    assert len(shards) >= 1
    for shard in shards:
        assert abs(shard.norm() - 1.0) < 1e-6


def test_oam_charge_zero_matches_plain_encode():
    plain = encode_payload(b"VQC!")
    oam = encode_payload_oam(b"VQC!", l=0)
    assert len(oam) == len(plain)
    for left, right in zip(oam, plain):
        assert left.as_array() == pytest.approx(np.asarray(right.as_array(), dtype=float))


def test_oam_proposal_validates_and_is_gossiped():
    origin = Node()
    peer = Node()
    Peer([origin, peer])
    block = propose(origin.canonical(), b"VQC!", oam_l=1)
    assert validate(origin.canonical().tip, block)
    assert origin.receive(block)
    assert peer.canonical().height == origin.canonical().height == 2
    assert abs(peer.canonical().tip.shards[0].norm() - 1.0) < 1e-6


def test_validate_accepts_payload_without_decode():
    chain = Chain.genesis()
    block = propose(chain, b"VQC!")
    assert chain.append(block)
    assert abs(block.shards[0].norm() - 1.0) < 1e-6
    assert chain.height == 2
