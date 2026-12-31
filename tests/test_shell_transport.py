"""Check consequences of the catalog definitions independently of any atmospheric fit."""

import pytest
import sympy as sp

from mceg import load_contract, to_sympy
from tools.planetlib import ROOT


def equations(name):
    record = load_contract(ROOT / "catalog" / (name + ".yaml"))
    return {e.id.rsplit(".", 1)[1]: to_sympy(e.sympy) for e in record.equations}


def test_directed_mean_from_transfer_equation():
    eq = equations("radiation/shell_mean_intensity")
    i, d, j, chi = sp.symbols("i d j chi")
    length = sp.Function("L")(i)
    incoming = sp.Function("incoming")(i, d)
    depth = eq["depth"].rhs
    u = sp.Symbol("u", positive=True)
    weights = [eq[k] for k in ("attenuation", "emission_weight")]
    assert [e.rhs.subs(sp.Function("tau")(i), 0).doit() for e in weights] == [1, sp.Rational(1, 2)]
    sub = {e.lhs: e.rhs.subs(sp.Function("tau")(i), u).doit() for e in weights}
    sub[sp.Function("tau")(i)] = u
    mean = eq["path_mean"].rhs.subs(sub)
    outgoing = eq["exit"].rhs.subs(sub)
    assert sp.simplify(sp.diff(mean, j) - eq["local_response"].rhs.subs(sub)) == 0
    # The integral of dI/ds over the visit equals the exit minus entrance intensity.
    assert sp.simplify(outgoing - incoming - (j * length - u * mean)) == 0
    for value in (mean, outgoing):
        assert sp.simplify(value.subs({u: depth, j: incoming * chi}) - incoming) == 0
    assert sp.simplify(sp.limit(mean, u, 0) - incoming - j * length / 2) == 0


def test_visit_weighting_both_directions_and_multiplicity():
    eq = equations("radiation/shell_mean_intensity")
    length, area, mean, local = map(sp.Function, ("L", "W", "mean", "local"))
    values = {length(1): 3, area(1): 2, length(2): 1, area(2): 4,
              mean(1, 1): 2, mean(1, -1): 4, mean(2, 1): 7, mean(2, -1): 9,
              local(1): 2, local(2): 7}

    def evaluate(key):
        return eq[key].rhs.subs(sp.Symbol("N"), 2).doit().subs(values)

    values[sp.Symbol("V")] = evaluate("volume")
    assert values[sp.Symbol("V")] == 10
    assert evaluate("shell_mean") == 5
    assert evaluate("shell_response") == 4


def test_signed_crossings_and_ordered_length():
    eq = equations("radiation/zoned_shell_geometry")
    z, b, p, d, c, radius, start, end = sp.symbols("z b p d c R za zb")
    ray = {b: 3, p: 0, d: 1}
    outer = sorted(sp.solve(eq["sphere"].subs(ray).subs(radius, 5), z))
    assert outer == [-4, 4]
    assert sp.solve(eq["sphere"].subs(ray).subs(radius, 3), z) == [0]
    cone = eq["cone"].subs(eq["radius"].lhs, eq["radius"].rhs).subs(ray)
    # Squaring the cone would incorrectly accept the reflection as well.
    edge = sp.Rational(1, 2)
    cut, = sp.solve(cone.subs(c, edge), z)
    assert cut > 0 and cone.subs({c: edge, z: -cut}) == sp.false
    assert cone.subs({c: -edge, z: -cut}) == sp.true
    assert sp.solve(cone.subs(c, 0), z) == [0]
    points = [outer[0], -cut, 0, cut, outer[1]]
    lengths = [eq["length"].rhs.subs({start: a, end: b}) for a, b in zip(points, points[1:])]
    assert all(v > 0 for v in lengths) and sum(lengths) == 8


def test_midpoint_zone_edges_poles_and_vacuum():
    eq = equations("radiation/zoned_shell_geometry")
    z, b, p, d, mid, start, end = sp.symbols("z b p d mid za zb")
    lo, hi, inner, outer = sp.symbols("clo chi rlo rhi")
    r, mu = sp.Function("r"), sp.Function("mu")
    test = eq["membership"].subs(mu(mid), eq["cosine"].rhs.subs(z, mid))
    test = test.subs(r(mid), eq["radius"].rhs.subs(z, mid)).subs(mid, eq["midpoint"].rhs)
    test = test.subs({p: 0, d: 1, inner: 1, lo: 0, hi: 1})
    assert test.subs({b: 2, start: -1, end: 1, outer: 3}) == sp.true
    assert test.subs({b: 2, start: -1, end: 1, outer: 2}) == sp.false
    assert test.subs({b: 0, start: 1, end: 2, outer: 2}) == sp.true


def test_integrated_heat_and_partial_coverage():
    eq = equations("atmosphere/conservative_deposition")
    i, k, n = sp.symbols("i k N")
    lo, hi, a, b, flux, width = map(sp.Function, ("lo", "hi", "a", "b", "F", "W"))
    cell = eq["allocation"].rhs.subs(width(i, k), eq["overlap"].rhs)
    cell = cell.subs(n, 2).doit().subs({a(1): 1, b(1): 4, flux(1): 6,
                                      a(2): 4, b(2): 6, flux(2): 10})

    def heat(left, right):
        return cell.subs({lo(i): left, hi(i): right})

    assert heat(1, 6) == heat(1, 2) + heat(2, 5) + heat(5, 6) == 16
    assert heat(2, 5) == 9
    assert heat(6, 8) == 0


@pytest.mark.parametrize("p1,p2,rho1,rho2,expected", [
    (2, 1, 2, 1, sp.Rational(1, 6)),       # The crossing would be supersonic.
    (sp.Rational(11, 6), 1, 2, 1, 0),       # Sonic endpoint.
    (sp.Rational(3, 2), 1, 3, 1, 0),        # Interior crossing.
    (3, 2, 1, 1, 1),                       # Identical densities.
    (1, 1, 2, 1, 0),                       # Rest.
    (2, 1, 1, 2, 1),                       # No crossing at any speed.
])
def test_stress_floor_is_symmetric(p1, p2, rho1, rho2, expected):
    eq = equations("atmosphere/normal_stress")
    x, cap, gamma = sp.symbols("x cap gamma")
    floor = eq["floor"].rhs
    for value in (0, cap):
        floor = floor.subs(eq["jump"].lhs.subs(x, value), eq["jump"].rhs.subs(x, value))
    floor = floor.subs(cap, eq["sonic_cap"].rhs).subs(gamma, sp.Rational(5, 3))
    for side in ((p1, p2, rho1, rho2), (p2, p1, rho2, rho1)):
        assert floor.subs(dict(zip(sp.symbols("p1 p2 rho1 rho2"), side))) == expected


def test_axisymmetric_mass_divergence():
    eq = equations("atmosphere/meridional_circulation")
    r, mu = sp.symbols("r mu")
    rho = sp.Function("rho")(r)
    radial = eq["radial"].rhs.subs(eq["amplitude"].lhs, eq["amplitude"].rhs)
    polar = eq["polar"].rhs
    radial_term = sp.diff(r**2 * rho * radial, r).subs(
        sp.diff(eq["flux"].lhs, r), sp.diff(eq["flux"].rhs, r))
    angular_term = r * sp.diff(sp.sqrt(1 - mu**2) * rho * polar, mu)
    assert sp.simplify(radial_term - angular_term) == 0


def test_sealed_boundaries_and_constant_shift_invariance():
    eq = equations("atmosphere/meridional_circulation")
    r, t, ri, ro, shift, bias = sp.symbols("r t ri ro shift bias")
    u, rho, speed = map(sp.Function, ("u", "rho", "U"))
    trial = {ri: 1, ro: 3, u(t): bias + t, rho(t): t**-2}
    offset = eq["offset"].rhs.subs(trial).doit()
    centered = eq["centering"].rhs.subs({shift: offset, r: t}).subs(trial)
    assert bias not in sp.simplify(centered).free_symbols
    flux = eq["flux"].rhs.subs(speed(t), centered).subs(trial)
    assert sp.simplify(flux.subs(r, 1).doit()) == 0
    assert flux.subs(r, 3).doit() == 0
    assert sp.simplify(flux.subs(r, 2).doit()) != 0
