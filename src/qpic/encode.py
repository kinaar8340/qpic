"""Payload shards.

Software fact: this is the vqc_proto quaternion codec. ``orbital_braille``
re-exports ``flux_hopf_lib.quaternion.encode_shard`` and ``decode_shard``.
Byte identity is not guaranteed. Decoding is not part of consensus.
"""

from __future__ import annotations

import numpy as np
from flux_hopf_lib.quaternion import Quaternion, decode_shard, encode_shard

_CHUNK = 4


def encode_payload(data: bytes) -> list[Quaternion]:
    """Split payload into 4-byte chunks and map each with ``encode_shard``.

    The last chunk is padded by the library. Empty input yields one shard of
    the library's zero-padded chunk.
    """
    raw = bytes(data)
    if len(raw) == 0:
        return [encode_shard(b"")]
    return [encode_shard(raw[i : i + _CHUNK]) for i in range(0, len(raw), _CHUNK)]


def encode_payload_oam(data: bytes, l: int = 1) -> list[Quaternion]:
    """Modulate payload bytes, then use the same ``encode_shard`` chunks.

    Model. The ramp is ``exp(i * l * theta)`` with ``theta = 2π k / N`` across
    the byte stream. ``encode_shard`` receives the real part, so ``l=0``
    matches ``encode_payload``. The ramp is not a physical OAM mode and
    ``validate`` does not read it.
    """
    raw = bytes(data)
    if len(raw) == 0 or l == 0:
        return encode_payload(raw)
    samples = np.frombuffer(raw, dtype=np.uint8).astype(float)
    theta = 2.0 * np.pi * np.arange(samples.size, dtype=float) / samples.size
    modulated = samples * np.exp(1j * float(l) * theta)
    values = np.real(modulated)
    shards: list[Quaternion] = []
    for start in range(0, values.size, _CHUNK):
        shards.append(encode_shard(values[start : start + _CHUNK]))
    return shards


def decode_payload(shards: list[Quaternion] | tuple[Quaternion, ...], n_bytes: int) -> bytes:
    """Optional inverse proxy. ``validate`` does not call this."""
    if n_bytes < 0:
        raise ValueError("n_bytes must be non-negative")
    parts: list[bytes] = []
    remaining = n_bytes
    for shard in shards:
        if remaining <= 0:
            break
        take = min(_CHUNK, remaining)
        recovered = decode_shard(shard, n_bytes=take)
        parts.append(bytes(int(b) for b in recovered.tolist()))
        remaining -= take
    return b"".join(parts)
