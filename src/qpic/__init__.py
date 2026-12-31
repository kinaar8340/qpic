"""Quaternionic Persistent Identity Chain, reference prototype.

Consensus recomputes invariants. This package does not sign, hash, network, or persist.
"""

from qpic.claims import HYPOTHESIS, MODEL, SOFTWARE_FACT, THEOREM

__version__ = "0.1.0"

__all__ = [
    "HYPOTHESIS",
    "MODEL",
    "SOFTWARE_FACT",
    "THEOREM",
    "__version__",
]
