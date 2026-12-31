"""Invariant checks against the pic formulas and flux_hopf_lib."""

import math

import numpy as np
import pytest
from flux_hopf_lib.hopf.invariants import wg_from_base

from qpic.invariants import (
    braiding_ok,
    braiding_phase,
    fiber_curve,
    geometric_winding,
    linking_with_prior,
    radial_ok,
    shell_differential,
    shell_norm,
    winding_continuous,
)


def test_equal_rows_have_unit_shell_norm():
    rows = np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]])
    diff = shell_differential(rows, rows)
    assert shell_norm(diff) == pytest.approx(1.0, abs=5e-5)
    assert radial_ok(rows, rows)


def test_zero_differential_is_rejected():
    zeros = np.zeros((2, 4))
    assert radial_ok(zeros, zeros) is False


def test_non_finite_embedding_is_rejected():
    bad = np.array([[math.nan, 0.0, 0.0, 0.0]])
    assert radial_ok(bad, bad) is False


def test_wrong_outer_scale_changes_the_differential():
    inner = np.array([[1.0, 0.0, 0.0, 0.0]])
    outer = np.array([[0.0, 1.0, 0.0, 0.0]])
    canonical = shell_differential(inner, outer)
    tampered = shell_differential(inner, outer, outer_scale=2.0)
    assert not np.allclose(canonical, tampered)


def test_default_winding_matches_wg_from_base():
    assert geometric_winding() == pytest.approx(wg_from_base(350.0), abs=1e-9)


def test_twist_of_one_is_not_continuous():
    broken = geometric_winding(twist_rate=1.0)
    assert winding_continuous(broken, geometric_winding()) is False


def test_sampled_fiber_braiding_is_inside_the_window():
    phase = braiding_phase(fiber_curve(0.5, 0.0, 64))
    assert braiding_ok(phase)


def test_self_linking_is_finite():
    curve = fiber_curve(0.5, 0.0, 64)
    assert math.isfinite(linking_with_prior(curve, curve))


def test_claim_labels_stay_in_place():
    from pathlib import Path

    import qpic.claims as claims
    import qpic.config as config

    assert claims.THEOREM == "theorem"
    assert claims.MODEL == "model"
    assert claims.HYPOTHESIS == "hypothesis"
    assert claims.SOFTWARE_FACT == "software_fact"
    claim_text = Path(claims.__file__).read_text(encoding="utf-8")
    assert "config.BRAIDING_WINDOW" in claim_text
    assert "config.FIBER_STEP" in claim_text
    assert "Model" in claim_text
    config_text = Path(config.__file__).read_text(encoding="utf-8")
    assert "Model" in config_text
    assert "BRAIDING_WINDOW" in config_text
    assert "FIBER_STEP" in config_text
