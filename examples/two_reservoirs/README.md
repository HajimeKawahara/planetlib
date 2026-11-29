# Two uses of one partial model

This example adopts the catalog's binary ideal-mixing model twice. The left
and right reservoirs have the same two component identities, temperature,
pressure and supplied standard chemical potentials. Their component amounts,
extensive Gibbs energies and mixture chemical potentials remain distinct.
All four amounts are independent inputs. No exchange equilibrium, conserved
total inventory, numerical implementation or empirical support is asserted.

The maintained files have separate responsibilities:

- [imports.lock.json](imports.lock.json) fixes the existing catalog definition.
- [template.yaml](template.yaml) supplies the reservoir-specific quantity meanings
  and local explanatory records. It contains no copied equations.
- [composition/model.yaml](composition/model.yaml) selects two uses of that
  definition and maps every child quantity to a declared whole-model quantity.

The composition lives in a subdirectory because the resolver treats the native
contract files beside an import lock as adoption templates. Its schema and
validation belong to MCEG. Planetlib supplies no second composition schema.

From the repository root, with the pinned development requirements installed:

```bash
.venv/bin/python tools/planetlib.py build examples/two_reservoirs/template.yaml \
  --lock examples/two_reservoirs/imports.lock.json \
  --composition examples/two_reservoirs/composition/model.yaml \
  --output build/two_reservoirs.yaml --build-map build/two_reservoirs.json
.venv/bin/python -m mceg model build/two_reservoirs.yaml \
  --model example.two_reservoirs.model --format mermaid
.venv/bin/python -m mceg graph build/two_reservoirs.yaml \
  --build-map build/two_reservoirs.json > build/two_reservoirs.graph.json
```

The first command resolves the catalog lock, then calls native
`mceg.build.build_model`. The output contract retains the original definitions
and adds one model with eight relation instances. Only `u01` and `u02` are
shared. The JSON build map records the explicit mappings, selected model pins
and resulting identity for MCEG's model tree. Keep the lock with these outputs
to retain the catalog path and exact source-file hash.

Load the final graph JSON in MCEG's Viewer to inspect the model tree and
quantity connections. The generated contract remains readable using MCEG alone.
Upstream Claims, Assessments and implementation bindings are not copied. A successful build
checks the specified assembly; it establishes no physical support or solution.

`tests/test_composition.py` exercises this example through the CLI, checks the
shared and distinct quantities, reads the output with native MCEG and verifies
that an incomplete mapping fails before creating output files. The ordinary
catalog and history checks continue to protect the original definitions.
