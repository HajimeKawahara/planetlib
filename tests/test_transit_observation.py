"""Exact limits of transit depths measured through a common photon response."""
import sympy as sp

from mceg import load_contract, to_sympy
from tools.planetlib import ROOT


def pixel(samples):
    """Compose the two incident fluxes with the detector relation from the catalog."""
    contract = load_contract(ROOT / "catalog/radiation/transit_observation.yaml")
    equations = {eq.id.rsplit(".", 1)[-1]: to_sympy(eq.sympy) for eq in contract.equations}
    fluxes = [equations[name] for name in ("stellar_disk", "blocked_light")]
    depth = equations["pixel_depth"].rhs.xreplace({eq.lhs: eq.rhs for eq in fluxes})
    return depth.subs(sp.Symbol("n"), samples).doit()


Q, S, d, w = map(sp.Function, ("Q", "S", "d", "w"))
f = sp.Symbol("f")


def test_one_sample_quiet_chord_and_zero_depth():
    depth = pixel(1)
    assert sp.simplify(depth.subs(f, 0) - d(1)) == 0
    assert sp.simplify(depth.subs(S(1), Q(1)) - d(1)) == 0
    assert depth.subs(d(1), 0) == 0
    # A black unocculted patch covers one fifth of the disk.
    assert depth.subs({f: sp.Rational(1, 5), S(1): 0, d(1): sp.Rational(1, 10)}) == sp.Rational(1, 8)


def test_uniform_illumination_retains_quiet_photon_weights():
    depth = pixel(2).subs({Q(1): 1, Q(2): 3, w(1): 2, w(2): 1})
    x, y = sp.symbols("x y")
    for quiet in (depth.subs(f, 0), depth.subs({S(1): 1, S(2): 3})):
        result = quiet.subs({d(1): x, d(2): y})
        assert sp.simplify(result - (2*x + 3*y)/5) == 0
        assert sp.simplify(result.subs(y, x) - x) == 0


def test_common_response_scale_and_in_transit_counts():
    scale = sp.Symbol("scale", positive=True)
    result = pixel(2).subs({
        Q(1): 8, Q(2): 12, S(1): 4, S(2): 4, f: sp.Rational(1, 4),
        d(1): sp.Rational(1, 8), d(2): sp.Rational(1, 4), w(1): scale, w(2): 2*scale,
    })
    # At unit scale the out-of-transit counts are 7 + 2*10 and the in-transit counts are 6 + 2*7.
    assert sp.simplify(result) == 1 - sp.Rational(20, 27)


def test_mixing_samples_in_one_pixel_differs_from_averaging_depths():
    depth = pixel(2).subs({
        Q(1): 10, Q(2): 10, S(1): 4, S(2): 9, f: sp.Rational(1, 5),
        d(1): sp.Rational(2790, 10**6), d(2): sp.Rational(2790, 10**6),
    })
    together = depth.subs({w(1): 1, w(2): 1})
    first = depth.subs({w(1): 1, w(2): 0})
    second = depth.subs({w(1): 0, w(2): 1})
    assert together * 10**6 == 3000
    assert (first + second) / 2 > together
