"""Conventions and limits of the primary-oriented two-body orbit."""

import sympy as sp

from mceg import load_contract, to_sympy
from tools.planetlib import ROOT


catalog = load_contract(ROOT / "catalog/dynamics/binary_orbit.yaml")
eq = {e.id.rsplit(".", 1)[-1]: to_sympy(e.sympy) for e in catalog.equations}
t, t0, t1, t2, T, P, L0, h, k, b, incl, node = sp.symbols("t t0 t1 t2 T P L0 h k b incl node")
F, X, Y, Z = map(sp.Function, ("F", "X", "Y", "Z"))


def test_relative_scale_and_barycenter():
    G, M1, M2, a, B = sp.symbols("G M1 M2 a B")
    scale = eq["relative_scale"].subs({M1: 3, M2: 5, G: 1, P: 2*sp.pi})
    assert sp.simplify(scale.subs(a, 2)) is sp.true
    primary = eq["primary_scale"].rhs.subs(B, eq["mass_fraction"].rhs)
    companion = eq["companion_scale"].rhs.subs(B, eq["mass_fraction"].rhs)
    assert sp.simplify(M1*primary + M2*companion) == 0
    assert sp.simplify(primary - companion) == a


def test_eccentric_orbit_at_pericenter_and_quarter_anomaly():
    # e = 3/5, cos(omega) = 3/5, sin(omega) = 4/5.
    omega = sp.atan(sp.Rational(4, 3))
    params = {h: sp.Rational(9, 25), k: sp.Rational(12, 25), t: 0, t0: 0}
    x, y = (eq[key].rhs.subs(b, eq["shape"].rhs) for key in ("plane_x", "plane_y"))
    for anomaly, mean, north, east in [
        (0, 0, 6, 8),
        (sp.pi/2, sp.pi/2 - sp.Rational(3, 5), -25, 0),
    ]:
        values = {F(t): omega + anomaly, L0: omega + mean}
        assert sp.simplify(eq["kepler"].subs(values).subs(params)) is sp.true
        assert sp.simplify(25*x.subs(values).subs(params)) == north
        assert sp.simplify(25*y.subs(values).subs(params)) == east


def test_sky_rotation_is_orthogonal_with_node_east_of_north():
    north, east, away = (eq[k].rhs for k in ("north", "east", "away"))
    assert sp.trigsimp(north**2 + east**2 + away**2 - X(t)**2 - Y(t)**2) == 0
    point = {node: sp.pi/2, incl: sp.pi/2, X(t): 2, Y(t): 3}
    assert [x.subs(point) for x in (north, east, away)] == [0, 2, 3]


def test_emission_times_have_opposite_delay_signs():
    a1, a2, c = sp.symbols("a1 a2 c")
    epoch = {T: 10, a1: 1, a2: -2, c: 100}
    first = eq["primary_time"].rhs.subs(epoch).subs(Z(t1), 1)
    second = eq["companion_time"].rhs.subs(epoch).subs(Z(t2), sp.Rational(1, 2))
    assert first == sp.Rational(999, 100)
    assert second == sp.Rational(1001, 100)


def test_circular_velocity_uses_emission_epoch():
    a1, C, gamma = sp.symbols("a1 C gamma")
    circular = {h: 0, k: 0, L0: 0, t0: 0, P: 4}
    phase = eq["kepler"].subs(circular)
    assert phase.lhs == F(t)
    y = eq["plane_y"].rhs.subs(b, eq["shape"].rhs).subs(circular).subs(F(t), phase.rhs)
    z = eq["away"].rhs.subs(Y(t), y)
    rv = eq["radial_velocity"].rhs.subs(Z(t), z).doit()
    assert rv.subs(incl, 0) == gamma
    edge_on = rv.subs({incl: sp.pi/2, T: 1})
    assert sp.simplify(edge_on.subs(t1, 0) - gamma) == sp.pi*C*a1/2
    assert edge_on.subs(t1, 1) == gamma
