"""Model parameters for this prototype.

These values are Model choices, not theorems. They are not a topological
constraint from pic. Changing them changes which layers validate.
"""

from __future__ import annotations

import math

# Model. The full [0, 1) interval is a temporary prototype choice, not a
# topological constraint from pic.
BRAIDING_WINDOW: tuple[float, float] = (0.0, 1.0)

# Model. A child steps xi1 by FIBER_STEP / ring_size. Not a theorem.
FIBER_STEP: float = 2 * math.pi
