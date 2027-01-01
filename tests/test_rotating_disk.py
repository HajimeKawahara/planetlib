"""Limits and sign conventions of the per-element Doppler sum."""

import sympy as sp

from mceg import load_contract, to_sympy
from tools.planetlib import ROOT


catalog = load_contract(ROOT / "catalog/spectroscopy/rotating_disk.yaml")
eq = {e.id.rsplit(".", 1)[-1]: to_sympy(e.sympy) for e in catalog.equations if e.revision == "1"}
j, t, lam, n, period, inc, veq, c = sp.symbols("j t lam n P inc veq c")
theta, phi, area, intensity = map(sp.Function, ("theta", "phi", "area", "I"))
pi = sp.pi


def expand(name, *dependencies):
    expr = eq[name].rhs
    for key in dependencies:
        expr = expr.subs(eq[key].lhs, eq[key].rhs)
    return expr


cosine = expand("visibility", "projection", "longitude")
speed = expand("velocity", "longitude")
disk = expand("disk_sum", "rest_wavelength", "doppler_factor", "velocity",
              "visibility", "projection", "longitude")


def test_phase_origin_rotation_sense_and_limb():
    equator = {phi(j): 0, theta(j): pi/2, inc: pi/2}
    weight, velocity = [e.subs(equator) for e in (cosine, speed)]
    assert [weight.subs(t, k*period/4) for k in range(5)] == [1, 0, 0, 0, 1]
    assert velocity.subs(t, period/4) == veq
    assert velocity.subs(t, 3*period/4) == -veq


def test_mirrored_elements_and_redshift():
    east = {t: 0, theta(j): pi/2, inc: pi/2, phi(j): pi/3}
    west = {**east, phi(j): -pi/3}
    assert cosine.subs(east) == cosine.subs(west) == sp.Rational(1, 2)
    assert speed.subs(east) == -speed.subs(west)
    factor = eq["doppler_factor"]
    v = sp.Function("v")(j, t)
    assert factor.rhs.subs(v, 3*c/5) == 2
    assert factor.rhs.subs(v, -3*c/5) == sp.Rational(1, 2)
    assert eq["rest_wavelength"].rhs.subs(factor.lhs, 2) == lam/2


def test_pole_on_view_has_no_phase_or_shift():
    assert speed.subs(inc, 0) == 0
    assert not cosine.subs(inc, 0).has(t)
    assert cosine.subs({inc: 0, theta(j): pi/3}) == sp.Rational(1, 2)
    assert cosine.subs({inc: 0, theta(j): 2*pi/3}) == 0
    assert expand("rest_wavelength", "doppler_factor", "velocity").subs(inc, 0) == lam


def test_each_visible_spectrum_uses_its_own_angle_shift_and_area():
    # The second element recedes at 3c/5. The third is on the far side.
    result = disk.subs({t: 0, inc: pi/2, veq: 2*sp.sqrt(3)*c/5, n: 3}).doit()
    result = result.subs({
        theta(1): pi/2, phi(1): 0, area(1): pi,
        theta(2): pi/2, phi(2): pi/3, area(2): pi/2,
        theta(3): pi/2, phi(3): pi, area(3): 5*pi/2,
    })
    assert result == pi*intensity(1, lam, 1) + pi/4*intensity(2, lam/2, sp.Rational(1, 2))


def test_uniform_intensity_retains_projected_area():
    # A midpoint in each hemisphere in the cosine coordinate integrates projected area exactly.
    result = disk.subs({inc: 0, n: 2}).doit()
    result = result.subs({theta(1): pi/3, theta(2): 2*pi/3, area(1): 2*pi, area(2): 2*pi})
    assert result == pi*intensity(1, lam, sp.Rational(1, 2))
