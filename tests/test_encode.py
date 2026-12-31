"""VQC shard codec. Decode is not required for acceptance."""

import numpy as np
import pytest
from flux_hopf_lib.quaternion import decode_shard, encode_shard

from qpic.block import propose
from qpic.chain import Chain
from qpic.encode import encode_payload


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


def test_validate_accepts_payload_without_decode():
    chain = Chain.genesis()
    block = propose(chain, b"VQC!")
    assert chain.append(block)
    assert abs(block.shards[0].norm() - 1.0) < 1e-6
    assert chain.height == 2
