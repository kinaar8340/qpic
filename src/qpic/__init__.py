"""Quaternionic Persistent Identity Chain, reference prototype.

Consensus recomputes invariants. This package does not sign, hash, or open sockets.
A validated chain can be stored as JSON. Peers gossip blocks in process.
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
