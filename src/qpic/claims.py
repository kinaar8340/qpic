"""Claim labels for QPIC.

Follow ``qga``: Theorem, Model, Hypothesis, Software fact. Do not promote a label.

Theorem
    Cube with inscribed radius 1 has circumscribed radius √3.
    The Hurwitz unit group has 24 elements.
    The Hopf map sends S³ to S².

Software fact
    The pic radial formula and the pic winding formula with the library defaults.
    ``W_G_LOCK`` is a rounded print of that winding, not the acceptance target.
    ``encode_shard`` / ``decode_shard`` do not recover the original bytes.

Hypothesis
    ``350/π`` as a physical signature. qga OP5 does not treat it as a theorem.
    Nodes recompute one shared number. This package does not claim physics forces it.

Model
    ``config.BRAIDING_WINDOW``. The full ``[0, 1)`` interval is a temporary
    prototype choice, not a topological constraint from pic.
    ``config.FIBER_STEP``. A child steps xi1 by that value over ring size.
    The genesis fiber base below.
    Keeping the genesis winding parameters, and fork choice by longest chain.
    Linking continuity: after genesis, recomputed linking must equal the
    parent's stored linking. Genesis linking stays ``None``.
    The payload phase ramp ``exp(i * l * theta)`` in ``encode_payload_oam``.
    It is applied before ``encode_shard`` and is not read by ``validate``.
    Flux composition is not implemented here.
"""

from __future__ import annotations

THEOREM = "theorem"
MODEL = "model"
HYPOTHESIS = "hypothesis"
SOFTWARE_FACT = "software_fact"

# Model. Closed zero-point fiber base for genesis. Not a theorem.
GENESIS_ETA = 0.5
GENESIS_XI1 = 0.0
