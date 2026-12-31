"""Quaternionic Persistent Identity Chain, reference prototype.

Consensus recomputes invariants. This package does not sign, hash, or network.
A validated chain can be stored as JSON.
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
