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
    The braiding window (see ``invariants.BRAIDING_WINDOW``).
    The full ``[0, 1)`` interval is a temporary prototype choice, not a
    topological constraint from pic.
    The genesis fiber base and the child fiber step below.
    Keeping the genesis winding parameters, and fork choice by longest chain.
    Flux composition is not implemented here.
"""

from __future__ import annotations

import math

THEOREM = "theorem"
MODEL = "model"
HYPOTHESIS = "hypothesis"
SOFTWARE_FACT = "software_fact"

# Model. Closed zero-point fiber base for genesis. Not a theorem.
GENESIS_ETA = 0.5
GENESIS_XI1 = 0.0

# Model. A child steps xi1 by CHILD_XI1_STEP / ring_size. Not a theorem.
CHILD_XI1_STEP = 2.0 * math.pi
