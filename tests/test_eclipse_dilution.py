"""Flux accounting for a complete secondary eclipse in a single band."""

import sympy as sp

from mceg import load_contract, to_sympy
from tools.planetlib import ROOT


def depth():
    catalog = load_contract(ROOT / "catalog/radiation/eclipse_dilution.yaml")
    equations = {e.id.rsplit(".", 1)[-1]: to_sympy(e.sympy) for e in catalog.equations}
    baseline = equations["baseline"]
    return equations["depth"].rhs.subs(baseline.lhs, baseline.rhs)


def test_direct_flux_loss_and_limits():
    primary, companion, extra = sp.symbols("primary companion extra", positive=True)
    f, ell = sp.symbols("f ell")
    loss = depth()
    out = primary + companion + extra
    observed = loss.subs({f: companion/primary, ell: extra/(primary + companion)})
    assert sp.simplify(observed - (1 - (primary + extra)/out)) == 0
    assert loss.subs(f, 0) == 0
    assert loss.subs({f: 1, ell: 0}) == sp.Rational(1, 2)
    assert sp.limit(loss, ell, sp.oo) == 0


def test_from_binned_planet_to_star_ratio():
    catalog = load_contract(ROOT / "catalog/radiation/eclipse.yaml")
    ratio = next(e for e in catalog.equations
                 if e.id == "planetlib.radiation.eclipse.binned_ratio" and e.revision == "1")
    w, star, planet = map(sp.Function, ("w", "Fs", "Fp"))
    value = to_sympy(ratio.sympy).rhs.subs({sp.Symbol("n"): 1, sp.Symbol("A"): sp.Rational(1, 4)})
    value = value.doit().subs({w(1): 2, star(1): 8, planet(1): 4})
    # Eight primary photons, one companion photon and three contaminating photons.
    assert depth().subs({sp.Symbol("f"): value, sp.Symbol("ell"): sp.Rational(1, 3)}) == sp.Rational(1, 12)
