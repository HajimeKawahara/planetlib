"""Check the finite-group line-mixing relations without importing a provider."""

from pathlib import Path

import sympy as sp

from mceg import load_contract, to_sympy


PATH = Path(__file__).resolve().parents[1] / "catalog/spectroscopy/line_mixing.yaml"
RELS = {e.id.rsplit(".", 1)[-1]: to_sympy(e.sympy) for e in load_contract(PATH).equations}


def test_gap_and_detailed_balance():
    i, j, T, c2, P, a1, a2, a3, a4 = sp.symbols("i j T c2 P a1 a2 a3 a4")
    E, g, K, rho = map(sp.Function, ("E", "g", "K", "rho"))
    pair = {T: 1000, c2: 2, E(i): 500, E(j): 1000, g(i): 3, g(j): 5}
    weights = RELS["population"].rhs
    assert weights.subs(pair) == 5 * sp.exp(-2)
    rate = RELS["downward"].rhs.subs(pair).subs({P: 2, a1: 2, a2: 2, a3: 1, a4: 1})
    assert rate == 16 * sp.exp(-1) / 9
    ratio = sp.Symbol("ratio", positive=True)
    down = {rho(j): ratio, rho(i): 1, K(i, j): rate}
    reverse, = sp.solve(RELS["balance"].subs(down), K(j, i))
    coupling = RELS["coupling"].rhs
    forward = coupling.subs(down)
    backward = coupling.xreplace({i: j, j: i}).subs(down).subs(K(j, i), reverse)
    assert forward == backward == -rate * sp.sqrt(ratio)


def test_pair_change_against_direct_inverse():
    i, u, n = sp.symbols("i u N")
    a, d, C, y = map(sp.Function, ("a", "d", "C", "y"))
    rhs = sp.Matrix([1, -2])
    diagonal = sp.diag(1 + 2 * sp.I, 3 - sp.I)
    for off in (0, -sp.Rational(1, 2)):
        coupling = sp.Matrix([[0, off], [off, 0]])
        values = {}
        for k in range(2):
            values[a(k + 1)] = rhs[k]
            values[d(k + 1, u)] = diagonal[k, k]
            for column in range(2):
                values[C(k + 1, column + 1)] = coupling[k, column]
        rows = [RELS["response"].subs({i: k, n: 2}).doit().subs(values) for k in (1, 2)]
        solution = sp.solve(rows, [y(1, u), y(2, u)])
        change = RELS["change"].rhs.subs(n, 2).doit().subs(values).subs(solution)
        reference = (rhs.T * ((diagonal + coupling).inv() - diagonal.inv()) * rhs)[0]
        assert sp.simplify(change - reference) == 0


def test_common_velocity_and_normalization():
    u, j, nu = sp.symbols("u j nu")
    gamma, center, sigma = map(sp.Function, ("gamma", "center", "sigmaD"))
    diagonal = RELS["diagonal"].rhs
    assert diagonal.subs({gamma(j): 1, center(j): 5, nu: 3, sigma(j): 2, u: -1}) == 1
    R = sp.Function("R")
    paired = RELS["average"].rhs.xreplace({R(u): 2 + u, R(-u): 2 - u})
    assert paired.doit() == 2 / sp.pi
    assert RELS["total"].rhs.subs(sp.Symbol("delta"), 0) == sp.Symbol("base")
