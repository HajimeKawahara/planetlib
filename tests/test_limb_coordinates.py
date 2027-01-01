"""Check the triangular map against the existing quadratic intensity law."""

import sympy as sp

from mceg import load_contract, to_sympy
from tools.planetlib import ROOT


def coefficients():
    catalog = load_contract(ROOT / "catalog/radiation/limb_coordinates.yaml")
    equations = (to_sympy(e.sympy) for e in catalog.equations)
    return {eq.lhs.name: eq.rhs for eq in equations}


def test_inverse_and_area_in_the_interior():
    q1, q2 = sp.symbols("q1 q2")
    values = coefficients()
    u1, u2 = values["u1"], values["u2"]
    assert sp.simplify((u1 + u2)**2 - q1) == 0
    assert sp.simplify(u1 / (2 * (u1 + u2)) - q2) == 0
    assert sp.simplify(sp.Matrix([u1, u2]).jacobian([q1, q2]).det()) == -1


def test_quadratic_profiles_at_the_edges_and_interior():
    catalog = load_contract(ROOT / "catalog/spectroscopy/observation.yaml")
    law = next(e for e in catalog.equations
               if e.id == "planetlib.spectroscopy.observation.limb_darkening" and e.revision == "1")
    values = coefficients()
    mu, u1, u2 = sp.symbols("mu u1 u2", real=True)
    profile = to_sympy(law.sympy).rhs.subs({u1: values["u1"], u2: values["u2"]})
    q1, q2 = sp.symbols("q1 q2")
    assert sp.simplify(profile.subs(q1, 0)) == 1
    assert sp.expand(profile.subs({q1: 1, q2: 0})) == 2*mu - mu**2
    assert sp.expand(profile.subs({q1: 1, q2: 1})) == mu**2
    assert sp.expand(profile.subs({q1: sp.Rational(1, 4), q2: sp.Rational(1, 2)})) == (1 + mu)/2
