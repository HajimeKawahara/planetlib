"""Limiting cases of the instantaneous foreground signal."""

import sympy as sp

from mceg import load_contract, to_sympy
from tools.planetlib import ROOT


def equations(family):
    catalog = load_contract(ROOT / f"catalog/radiation/{family}.yaml")
    return {e.id.rsplit(".", 1)[-1]: to_sympy(e.sympy) for e in catalog.equations}


lens = equations("self_lensing")
radius = lens["einstein_radius"]
signal = lens["signal"].rhs
b, R1, R2, D = sp.symbols("b R1 R2 D")
d = sp.Function("d")


def test_positive_einstein_scale_and_square_root_separation():
    G, M, Z, c = sp.symbols("G M Z c")
    # Synthetic SI values with 4 GM/c^2 = 4 m.
    scale = radius.rhs.subs({G: sp.Rational(1, 10), M: 1000, c: 10})
    assert scale.subs(Z, 9) == 6
    assert scale.subs(Z, 36) == 12


def test_uniform_interior_cancellation_and_sign():
    x, k = sp.symbols("x k")
    uniform = signal.replace(d, sp.Lambda((x, k), k**2))
    interior = uniform.subs({radius.lhs: 1, R1: 100, D: 1})
    assert sp.simplify(interior.subs(R2, sp.sqrt(2))) == 0
    assert interior.subs(R2, 0) == sp.Rational(1, 5000)
    assert interior.subs(R2, 2) == -sp.Rational(1, 5000)


def test_two_distinct_kernel_samples_share_one_baseline():
    baseline = equations("eclipse_dilution")["baseline"].rhs
    # Nonuniform disk with tabulated blocked fractions at the same separation.
    half = sp.Rational(1, 2)
    pulse = signal.subs({b: half, radius.lhs: 1, R2: 2, R1: 100, D: baseline})
    pulse = pulse.subs({d(half, sp.Rational(1, 100)): sp.Rational(9, 100000),
                        d(half, sp.Rational(1, 50)): sp.Rational(37, 100000)})
    diluted = pulse.subs({sp.Symbol("f"): sp.Rational(1, 4), sp.Symbol("ell"): sp.Rational(3, 5)})
    assert diluted == -sp.Rational(19, 200000)
