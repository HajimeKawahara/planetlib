# Planetlib

Planetlib is a catalog of equations and partial models for planetary science.
Each definition records what its symbols mean, which units and assumptions it
uses, and where it came from. [MCEG](https://github.com/HajimeKawahara/mceg)
reads and checks these records.

The [catalog guide](https://github.com/HajimeKawahara/planetlib/blob/main/docs/catalog.md)
covers atmospheres, escape, atomic physics, radiation, spectroscopy, solubility
and thermodynamics.

## Inspect an equation

Install Planetlib and its MCEG reader on Python 3.10 or later.

```bash
python -m pip install planetlib-mceg
```

For an isothermal Parker wind, find the radius where the flow reaches the
sound speed. Select the equation by ID and revision to make the choice explicit.

```python
from importlib.resources import files

from mceg import load_contract, to_sympy

catalog = files("planetlib.catalog")
wind = load_contract(catalog / "escape" / "isothermal_parker.yaml")
sonic_radius = next(
    eq for eq in wind.equations
    if eq.id == "planetlib.escape.parker.sonic_radius" and eq.revision == "1"
)
print(to_sympy(sonic_radius.sympy))
```

The result is a symbolic relation. It assumes steady spherical flow with a
constant sound speed. A global wind solution still needs boundary conditions
and a numerical or analytical method.

## Reuse a model

- [Pin a definition](https://github.com/HajimeKawahara/planetlib/blob/main/docs/development.md#fixed-definitions-across-provider-and-consumer) in two separate MCEG contracts.
- [Combine two reservoirs](https://github.com/HajimeKawahara/planetlib/tree/main/examples/two_reservoirs) using one ideal-mixing model.
- [Check the catalog](https://github.com/HajimeKawahara/planetlib/blob/main/docs/development.md) and review changes to published definitions.

Reusing a definition leaves its reviews in their original context. Check
implementation accuracy and physical applicability separately for each use.
