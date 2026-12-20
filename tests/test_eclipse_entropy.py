"""Conditional identities of the eclipse and group energy definitions."""

import sympy as sp

from mceg import load_contract, to_sympy
from tools.planetlib import ROOT


def equations(path):
    contract = load_contract(ROOT / "catalog" / path)
    return {eq.id.rsplit(".", 1)[-1]: to_sympy(eq.sympy) for eq in contract.equations}


ECLIPSE = equations("radiation/eclipse.yaml")
GROUP = equations("atmosphere/entropy_dynamics.yaml")


def test_ratio_of_weighted_sums_and_component_additivity():
    area = ECLIPSE["area_ratio"].rhs.subs(sp.Symbol("R"), sp.Rational(1, 2))
    ratio = ECLIPSE["binned_ratio"].rhs.subs({sp.Symbol("n"): 2, sp.Symbol("A"): area}).doit()
    w, star, planet = map(sp.Function, ("w", "Fs", "Fp"))
    x, y = sp.symbols("x y")
    ratio = ratio.subs({w(1): 1, w(2): 2, star(1): 2, star(2): 5, planet(1): x, planet(2): y})
    assert ratio.subs({x: 2, y: 5}) == sp.Rational(1, 4)
    assert ratio.subs({x: 2, y: 0}) == sp.Rational(1, 24)  # Mean of ratios would give 1/12.
    assert sp.simplify(ratio - ratio.subs(x, 0) - ratio.subs(y, 0)) == 0


def test_layer_response_holds_overlying_attenuation_and_bottom_fixed():
    a, source, bottom, transmission, above = sp.symbols("a S B t u")
    flux = above * (a * source * (1 - transmission) + bottom * transmission)
    layer = ECLIPSE["layer_flux"].rhs.subs(sp.Function("F")(a), flux).doit()
    assert sp.simplify(layer + above * bottom * transmission - flux.subs(a, 1)) == 0
    assert layer.subs(transmission, 1) == 0


def test_absorber_shares_close_and_transparent_cells_are_dark():
    E, part, tau, depth = sp.symbols("E E_s tau tau_s")
    budget = ECLIPSE["absorber_flux"]
    positive = budget.subs({tau: 5, E: 10})
    shares = [sp.solve(positive.subs(depth, x), part)[0] for x in (1, 4)]
    assert shares == [2, 8] and sum(shares) == 10
    dark = budget.subs({tau: 0, depth: 0, E: 0})
    assert dark.subs(part, 0) is sp.true
    assert dark.subs(part, 1) is sp.false
    assert budget.subs({tau: 0, depth: 0, E: 1, part: 0}) is sp.false


def test_pressure_integral_excludes_bottom_and_reflection_on_unequal_layers():
    d = sp.Function("d")
    i, H, top, base, B, L = sp.symbols("i H P_top P_base B L")
    cells = {d(1): 2, d(2): 3}
    thermal = ECLIPSE["atmospheric_sum"].rhs.subs(sp.Symbol("N"), 2).doit().subs(cells)
    assert ECLIPSE["total_ratio"].rhs.subs({H: thermal, B: 5, L: 1}) == 11
    density = ECLIPSE["pressure_density"].rhs.subs(H, thermal)
    first = density.subs({i: 1, top: 1, base: 10}).subs(cells)
    second = density.subs({i: 2, top: 10, base: 1000}).subs(cells)
    assert first == sp.Rational(2, 5)
    assert sp.simplify(first + 2 * second) == 1


def test_group_storage_sign_and_singleton_limit():
    mass, temperature = map(sp.Function, ("m", "T"))
    n, g, w, q, base, top = sp.symbols("N G W Q F_base F_top")
    capacity = GROUP["entropy_capacity"].rhs.subs(w, GROUP["mass_temperature"].rhs)
    rate = GROUP["rate"].rhs.subs({g: capacity, q: GROUP["heating"].rhs})
    cells = {mass(1): 1, temperature(1): 1000, mass(2): 2, temperature(2): 500}
    pair = rate.subs(n, 2).doit().subs(cells)
    assert pair.subs(base, top) == 0
    assert pair.subs({base: 3, top: 5}) == -sp.Rational(1, 10**7)
    single = rate.subs(n, 1).doit().subs(cells)
    assert single.subs({base: 5, top: 3}) == sp.Rational(2, 10**7)
    # Regrouping cancels the interior flux in the total heating.
    middle = sp.Symbol("middle")
    heating = GROUP["heating"].rhs
    assert sp.simplify(heating.subs(base, middle) + heating.subs(top, middle) - heating) == 0
