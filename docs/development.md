# Working with the catalog

## Inspect and check

Run these commands from the repository root with Python 3.10 or later.
The [package](../pyproject.toml) and [development requirements](../requirements-dev.txt)
both pin MCEG 0.6.0 with the SymPy backend. CI installs them together to
catch incompatible pins. Catalog checks and example builds work offline.

```bash
python -m venv .venv
.venv/bin/python -m pip install . -r requirements-dev.txt
.venv/bin/python tools/planetlib.py check
.venv/bin/python tools/check_history.py --base origin/main
.venv/bin/python -m pytest -q
```

Use MCEG to inspect a contract, render a model graph or export LaTeX.
Select the revision explicitly when a model has more than one.

```bash
.venv/bin/python -m mceg catalog/solubility/sun_yao2026.yaml
.venv/bin/python -m mceg model catalog/radiation/line_coefficients.yaml \
  --model planetlib.radiation.line.coefficients --revision 2 --format mermaid
.venv/bin/python -m mceg model catalog/solubility/sun_yao2026.yaml \
  --model planetlib.solubility.sun_yao2026.binary_water --revision 2 --format tex
```

## Fixed definitions across provider and consumer

MCEG resolves definitions within a contract. Planetlib's
[local resolver](../tools/planetlib.py) copies selected definitions from a
checked-out or vendored catalog into a standalone contract. It requires
explicit pins and never fetches files or selects a newer revision.

The [Sun–Yao lock](../examples/sun_yao/imports.lock.json) selects the same
model for a [provider](../examples/sun_yao/provider.yaml) and a
[consumer](../examples/sun_yao/consumer.yaml). Both are example templates.
Build them before reading the resulting contracts with MCEG.

```bash
.venv/bin/python tools/planetlib.py build examples/sun_yao/provider.yaml \
  --lock examples/sun_yao/imports.lock.json --output build/provider.yaml
.venv/bin/python tools/planetlib.py build examples/sun_yao/consumer.yaml \
  --lock examples/sun_yao/imports.lock.json --output build/consumer.yaml
.venv/bin/python -m mceg build/provider.yaml build/consumer.yaml
```

The lock records the catalog path, file SHA-256, model ID, revision and MCEG
model digest. The digest covers the model, equations, quantity meanings and
connection maps. The file hash fixes the surrounding contract and provenance.
Keep the lock with the referenced files or their immutable Git commit.

The resolver copies the selected quantities, equations and the ancestry of
their evidence. It rejects evidence scoped to an upstream Subject or Context.
Keep assumptions and applicability limits in the definitions or their evidence.
MCEG normalization lets identical imports coexist without duplication. Conflicting
definitions under the same ID and revision fail.

Each adopter retains its own Subjects, Contexts, Claims, Assessments, bindings
and analysis excerpts. The provider binds the relation to an ExoGibbs function.
The consumer's Gibbs scalar does not return the water relation directly and
needs a separate correspondence review. Both examples retain `unknown` assessments.

The [two-reservoir example](../examples/two_reservoirs/README.md) uses one model
twice with distinct amounts and shared standard potentials. Pass `--composition`
and `--build-map` together to invoke MCEG's native
[Composition and build_model](https://github.com/HajimeKawahara/mceg/blob/d0d3c6dd02fb92c8439c84a53113bf6b954fb95a/docs/en/mathematical_models.md#build-from-pinned-model-uses).
MCEG produces a standalone contract and a separate map of component origins.

## Edit a definition

Each current equation has one maintained source in its catalog record's
`Equation.sympy` field. MCEG derives the displayed LaTeX. For temporary
[interactive editing](https://github.com/HajimeKawahara/mceg/blob/d0d3c6dd02fb92c8439c84a53113bf6b954fb95a/docs/en/symbolic.md),
use `mceg.symbolic.to_sympy(equation.sympy)` to recover the expression and
`mceg.symbolic.from_sympy(expression).model_dump(mode="json")` to serialize
an edit. Keep the result in the catalog. Tests read the same record.

Use `planetlib.<domain>.<family>.<item>` IDs and explicit string revisions.
A quantity's identity includes its counted material, phase, denominator,
reference state and coordinate. Review these before sharing quantities across
families. Declare conversions as equations and distinct meanings as separate IDs.

Symbols use each equation's declared units. Sun–Yao uses K and bar, Hirschmann
uses GPa for melt pressure and bar for fugacity, and the line coefficients
use cgs and Hz. Exact rationals preserve published decimal digits without
adding empirical precision.

Keep published definitions, assessments and source snapshots. Add a revision
for changes to an equation, meaning, scope or connection. Use a distinct
variant ID if both meanings remain useful. To update an adoption, follow
these steps.

1. Inspect the changes to definitions, sources and connection maps.
2. Run `check` to find stale pins and affected adopter templates. Inspect their
   Claims and Assessments.
3. Review source correspondence, mathematical consistency and physical
   applicability independently.
4. Select the revision and update the lock with the reviewed file hash and
   model digest. Rebuild the contract.

Use `mathematical_model_digest(contract, id, revision)` from MCEG for the
model pin and `hashlib.sha256(path.read_bytes()).hexdigest()` for the file
pin. Updating a lock or rerunning tests never renews an assessment.

## What the checks cover

| Check | Scope |
| --- | --- |
| Catalog | MCEG loads and normalizes YAML and JSON contracts and checks equation, model and binding pins. Planetlib requires a nonempty catalog, checks for conflicting IDs and verifies local artifact hashes for supported or contradicted reviews. |
| Examples | Each lock applies to sibling `.yaml`, `.yml` and `.json` templates excluding the lock itself. Tests read the standalone outputs with MCEG outside the repository and check model digests and adopter judgments. |
| History | Planetlib compares normalized QuantityDefinition, Equation and MathematicalModel records by collection, ID and revision. New revisions, formatting changes and file moves are allowed. Existing definitions must remain available. |

Use the actual target base for a PR. CI compares against the exact base commit,
the previous commit on pushes to `main`, or `origin/main` on other branches.
A missing base fails the check. A commit predating the catalog is a valid
starting point.

The [development rules](../AGENTS.md) and [PR template](../.github/pull_request_template.md)
explain how to review the single source of each equation and distinguish
Planetlib policy from MCEG requirements. Check the upstream changes before
upgrading MCEG. The checks cannot establish dimensional consistency, provider
equivalence, remote source availability or physical applicability. Changes to
reviewed tests or recorded results require a new review.
