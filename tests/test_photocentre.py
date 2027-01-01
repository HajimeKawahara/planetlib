"""Astrometric light weights, scan convention and the common-time limit."""

import sympy as sp

from mceg import load_contract, to_sympy
from tools.planetlib import ROOT


def equations(path):
    catalog = load_contract(ROOT / "catalog" / path)
    return {e.id.rsplit(".", 1)[-1]: to_sympy(e.sympy) for e in catalog.equations if e.revision == "1"}


scan = equations("astrometry/photocentre.yaml")
orbit = equations("dynamics/binary_orbit.yaml")
f, beta, p, pf, theta, AU = sp.symbols("f beta p pf theta AU")
N1, E1, N2, E2, s1, s2 = sp.symbols("N1 E1 N2 E2 s1 s2")
weight = scan["light_fraction"].rhs
shift = scan["orbital_shift"].rhs.subs(beta, weight)
sky = shift.subs({s1: scan["primary_projection"].rhs, s2: scan["companion_projection"].rhs})


def test_dark_companion_and_annual_parallax():
    mean = scan["annual_motion"].rhs.subs(scan["orbital_shift"].lhs, sky)
    dark = mean.subs({f: 0, p: 5, pf: -1, N1: 2, E1: -3, AU: 1})
    assert dark.subs(theta, 0) == 5
    assert dark.subs(theta, sp.pi/2) == -20


def test_interchange_preserves_the_photocentre():
    exchanged = sky.xreplace({N1: N2, N2: N1, E1: E2, E2: E1, f: 1/f})
    assert sp.simplify(sky - exchanged) == 0


def test_common_time_scale_from_signed_binary_displacements():
    u = sp.Symbol("u")
    scale = scan["signed_scale"].rhs.subs(beta, weight)
    common = sky.subs({theta: 0, N1: orbit["primary_scale"].rhs*u,
                       N2: orbit["companion_scale"].rhs*u})
    assert sp.simplify(common - scale*u) == 0
    mass = orbit["mass_fraction"]
    matched = scale.subs(mass.lhs, mass.rhs).subs(f, sp.Symbol("M2")/sp.Symbol("M1"))
    assert sp.simplify(matched) == 0
    assert scale.subs({sp.Symbol("B"): sp.Rational(1, 4), f: 1,
                       sp.Symbol("a"): 2, AU: 1, p: 10}) == -5


def test_equal_weights_at_distinct_emission_times_need_both_positions():
    # Equal masses and light, but slightly different orbital phases at emission.
    offsets = {s1: 1, s2: -sp.Rational(999, 1000)}
    assert shift.subs(offsets).subs({f: 1, p: 10}) == sp.Rational(1, 200)
