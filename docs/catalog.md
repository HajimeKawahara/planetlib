# Catalog guide

Each [catalog file](../catalog) is an MCEG schema `0.6` contract. Models
declare external inputs in `ModelQuantity.role` and leave open choices in
`scope`. Graphs show which quantities occur in each relation. They can
contain cycles and do not specify execution order or guarantee a solution.

See [Working with the catalog](development.md) to render, reuse or edit
a definition.

## Solubility and line coefficients

| File | Shared content | Deliberately open choices |
| --- | --- | --- |
| [Sun–Yao water](../catalog/solubility/sun_yao2026.yaml) | Two pressure powers, ten coefficients, partial-pressure driving quantity, complete dry oxide predictors, binary H2O-equivalent mass fraction | Iron-redox convention, gas closure, other solutes, Gibbs continuation, empirical transfer |
| [Line coefficients](../catalog/radiation/line_coefficients.yaml) | Signed extinction and spontaneous emission for one transition, ordinary frequency in Hz, volume populations, emissivity per steradian | LTE or non-LTE populations, line shape, broadening, transport and boundaries |
| [Hirschmann hydrogen](../catalog/solubility/hirschmann2012.yaml) | Basalt regressions using either reconstructed oxide concentration or ExoEOS endmember concentration | Exact original normalization, target-host validity, gas model, full Gibbs scalar |

These three families use symbolic equation and model revision `2` with
quantity revision `1`. Historical LaTeX revisions retain their original
model digests, Claims and Assessments. The symbolic revisions have separate
Subjects and `unknown` Assessments.

The [transcription tests](../tests/test_symbolic.py) cover four Sun–Yao samples
and the zero-water limit, the LTE source function and inversion sign for the
line coefficients, and the Hirschmann regression at two pressures.

The two Hirschmann regressions have the same formula text but
different quantity meanings. One mole of Mg2SiO4 counts as three oxide component
moles and one MELTS endmember mole. Equal coefficients cannot justify merging
their concentration definitions. The oxide definition is the upstream review's
explicit reconstruction, with its remaining discrepancies preserved.

## Relations with symbolic consistency checks

The [recorded symbolic run](../reviews/symbolic_checks_20261127.json) passed
32 checks across the nine families below. Fourteen mathematical Claims have
reviewed `supported` Assessments with model digests and hashes of the test code
and run record. Their initial `unknown` Assessments are retained. The reviews
cover conditional identities. Provider equivalence and empirical applicability
require separate evidence.

| Definition | Checked relationship | Scope retained |
| --- | --- | --- |
| [Energy exchange](../catalog/escape/energy_budget.yaml) | Cancellation of material and radiation source terms, cell balance and telescoping | Steady spherical flow, the same source and quadrature, final coupling equal to one. Escaping two-photon energy is counted once |
| [Parker wind](../catalog/escape/isothermal_parker.yaml) | Eliminate density and pressure to derive sonic radius and accelerating slope | Isothermal, constant mean molecular weight, no tide or radiation force. No solver or branch-selection algorithm |
| [Atomic balance](../catalog/atomic/rate_balance.yaml) | Closed two-level nuclear conservation, paired photoionization/Milne integrands and Kirchhoff identity | A common supplied cross section, Saha populations and Planck radiation. No full-atom LTE assertion or one-way two-photon inverse |
| [Coulomb recurrence](../catalog/atomic/coulomb_recurrence.yaml) | Original and normalized coefficients, downward steps and channel-specific seeds | Explicit plus/minus index domains through n=20. Exact algebra does not establish floating-point stability |
| [LTE and spectral coordinates](../catalog/radiation/lte_coordinates.yaml) | Boltzmann populations, the existing line coefficients' LTE source function, and Hz-to-wavenumber transformations | Matched physical frequencies, line-center prefactors, per-steradian intensity. Extinction receives no spectral-density Jacobian |
| [Ideal mixing](../catalog/thermodynamics/ideal_mixing.yaml) | Chemical potentials from Gibbs energy, Euler identity and Hessian structure | Two positive components at fixed T/P. Standards already include any appropriate pressure contribution |
| [Mass-fraction solute](../catalog/thermodynamics/mass_fraction_solute.yaml) | Solute and host derivatives of the same extensive scalar | Two host components, solute standard independent of host composition. This does not supply the nonlinear Sun–Yao Gibbs continuation |
| [NASA9](../catalog/thermodynamics/nasa9.yaml) | Enthalpy, entropy, Gibbs energy and heat-capacity derivative identities | One coefficient interval, positive temperature, explicit reference units. No coefficient dataset or interval stitching |
| [Molar Helmholtz responses](../catalog/thermodynamics/helmholtz.yaml) | Maxwell relation, heat-capacity difference, sound speed and ideal-gas limit | Smooth single phase, fixed composition, molar density. Stable response domain and no equilibrium sound speed |

The energy model keeps the integrated moment distinct from physical flux and
the spherical area factor. Its conserved total includes material excitation
and ionization energy. Collisional redistribution is internal to that energy
and would be counted twice if treated as an external cooling term. The continuum and
finite-cell identities have separate scopes, and neither establishes numerical
grid convergence or atmospheric accuracy.

## Radiative-convective equilibrium

The [RCE catalog](../catalog/atmosphere/radiative_convective_equilibrium.yaml)
assembles ten relations into five partial models. The
[symbolic tests](../tests/test_radiative_convective_equilibrium.py) cover
flux signs, the top boundary, complementarity, fixed-mask residuals and
implicit tangents. They include inadmissible zero-residual states and
singular tangent systems. Adopters supply radiation and thermodynamics
and must choose between the entropy and neutral-gradient criteria.

All three initial assessments remain `unknown`. The earlier symbolic run
excluded RCE. Solver convergence, opacity and grid convergence, and
derivatives across branch switches remain open.

## Spectral forward-model components

The initial five components use ExoJAX revision
`38cb2e44f153ad6d729e3253e235702de52920cf`. Line mixing uses
`21c8734321cbafeb15e5cdff1ef2a38d07050f37`. The evidence records distinguish
inspection of the implementation from inspection of the original literature.

| Definition | Shared content | External choices and limits |
| --- | --- | --- |
| [LTE lines](../catalog/spectroscopy/lte_lines.yaml) | Reference-temperature line-strength scaling, Doppler standard deviation, Gaussian/Lorentz profiles, Voigt convolution and per-absorber line sum | Partition functions, line lists, pressure broadening, line-wing policies and numerical acceleration remain supplied choices. |
| [Atmospheric columns](../catalog/atmosphere/columns.yaml) | Cross section times column, geometric and pressure columns, mass/number mixing conversion, CIA and inverse-square hydrostatic balance | Constant layer gravity/composition for the pressure-column approximation. Radial profiles and a boundary for hydrostatic integration. |
| [Pure absorption](../catalog/radiation/pure_absorption.yaml) | Ray transfer, transmission, homogeneous-layer solution and outgoing angular flux | Physical specific intensity. Thermal closure, incoming boundary, angular quadrature and source interpolation remain external. |
| [Spherical transmission](../catalog/radiation/spherical_transmission.yaml) | Spherical chord depth, blocked area, bottom-radius normalization and stellar transit depth | Spherical pure absorption, an opaque bottom and specified top. Quadrature, refraction and limb-dependent stellar illumination require their own models. |
| [Quadratic limb coordinates](../catalog/radiation/limb_coordinates.yaml) | Map the unit square to the coefficients of the [quadratic intensity law](../catalog/spectroscopy/observation.yaml). | The uniform disk has no unique second coordinate. The adopter chooses a sampling density. |
| [Foreground self-lensing](../catalog/radiation/self_lensing.yaml) | Combine a small Einstein disk and an opaque shadow with the same primary light profile. | Supply the blocked-light kernel and [baseline](../catalog/radiation/eclipse_dilution.yaml). Evaluate the foreground branch before exposure averaging. |
| [Transit observation](../catalog/radiation/transit_observation.yaml) | Quiet transit chord, unocculted spots and the photon flux lost in one finite pixel | Supply the stellar templates, fractional quiet-disk depths and linear pixel response. Excludes spot crossings and limb darkening. |
| [Line mixing](../catalog/spectroscopy/line_mixing.yaml) | Modified exponential gap transfer, detailed balance, a complex response and a shared Doppler velocity | The absorber, transition selection, collision coefficients, baseline algorithm and validation data are supplied by the adopter. |
| [Observation operators](../catalog/spectroscopy/observation.yaml) | Gaussian velocity kernel, nonrelativistic RV sampling, quadratic limb darkening, normalized rotation and convolution | Constant local spectrum for the rotational kernel. Finite grids, interpolation, edge policies and exposure integration remain provider choices. |
| [Rotating disk](../catalog/spectroscopy/rotating_disk.yaml) | Project rigid rotation and sum distinct, angle-dependent local spectra at their Doppler-shifted queries. | Supply surface weights and specific intensities per wavelength. The shift changes only the spectral coordinate. |

Spectral cross sections use a per-absorber basis. Column relations provide the
explicit normalization needed for optical depth. Physical intensity and
hemispheric flux remain different quantities. Map an implementation's
internal pi-scaled intensity explicitly. Similarly, a squared
radius normalized by the atmospheric bottom becomes a transit depth only after
the separate stellar-radius conversion.

The symbolic definitions leave physical constants as parameters. An adopter
must identify the actual constants used by its implementation, including any
rounded prefactors. None of these entries endorses a spectral database, solver,
grid, atmosphere or empirical application. ExoJAX retains its own bindings,
numerical comparisons and assessments. Catalog expressions remain the only
maintained shared formula source.

## Rotating surfaces

[`planetlib.spectroscopy.rotating_disk.model@1`](../catalog/spectroscopy/rotating_disk.yaml)
uses the [Doraex](https://github.com/HajimeKawahara/doraex/blob/5cbae8039d618fbbcc2df6b9c0482a758856cd4b/src/doraex/operators/design_matrix.py#L200-L271)
convention for the spin axis and the sign of the velocity. A receding
surface element samples a shorter rest wavelength. Surface weights are
solid angles at the center of the sphere. The model applies projection
once and retains the disk sum before distance dilution.

Include any limb law in the supplied intensity. A local angular intensity
from radiative transfer already has this dependence. A provider with a
hemispheric flux or a density per wavenumber must specify the angular
model or density conversion. The [symbolic tests](../tests/test_rotating_disk.py)
exercise the phase convention, visibility, reciprocal shifts and separate
local spectra.

## Primary transits with unocculted spots

[`planetlib.radiation.transit_observation.model@1`](../catalog/radiation/transit_observation.yaml)
uses the [HAT-P-11 b example](https://github.com/HajimeKawahara/exojax-examples/tree/1508f6c6aeaae87547153c5214b4e7117873557b/transmission/survey/hatp11b)
to define a measurement at a single epoch. Supply both stellar templates in
photons per unit time and area **per incident spectral sample**. Convert
energy densities to photons and include the spectral integration measure
once. Align the incident spectra and the planet depths on that same grid.
Convert depths in ppm to fractions before applying the model.

The planet blocks quiet photosphere. Unocculted spots change the total light
against which that loss is measured. The response to each incident sample
includes the acceptance of the chosen pixel after spectral broadening.
Apply it to both fluxes before dividing. The [exact examples](../tests/test_transit_observation.py)
show why averaging individual depths can give a different answer. Binning
fitted pixel depths for a statistical analysis is a separate operation.

## Binary motion and astrometry

| Model | Scope |
| --- | --- |
| [Binary orbit](../catalog/dynamics/binary_orbit.yaml) | Solve for eccentric longitude, rotate to north, east and receding axes, and evaluate the primary RV at emission. Use a separate light travel time for each component. |
| [Photocentre astrometry](../catalog/astrometry/photocentre.yaml) | Weight both apparent positions in the astrometric band and add annual parallax along the scan. The signed orbital scale applies only at common emission time. |

## Eclipse observations and entropy evolution

The flux ratio, contributions and group entropy models come from the [WASP-18b example](https://github.com/HajimeKawahara/exojax-examples/tree/8556bdb76ac07dd7e1d8a3cba68cf7eaf3fbbb86/rce/wasp18b).

| Model | Scope |
| --- | --- |
| [planetlib.radiation.eclipse.flux_ratio](../catalog/radiation/eclipse.yaml) | Apply common pixel weights to the planetary and stellar surface spectra separately, then scale their ratio by the projected area ratio. |
| [Diluted secondary eclipse](../catalog/radiation/eclipse_dilution.yaml) | Convert a companion-to-primary flux ratio to a fractional depth. Third light is relative to the unobscured pair. |
| [planetlib.radiation.eclipse.contributions](../catalog/radiation/eclipse.yaml) | Split thermal emission among LTE absorbers before binning. Normalize the atmospheric contribution per decade of pressure, keeping reflection and the bottom separate. |
| [planetlib.atmosphere.entropy_dynamics.group](../catalog/atmosphere/entropy_dynamics.yaml) | Compute the specific entropy tendency of a fixed isentropic group from net heating and cell masses and temperatures. |

The [symbolic tests](../tests/test_eclipse_entropy.py) include transparent layers,
unequal pressure widths and cancellation of internal fluxes. The numerical
transfer, molecular detection claims and stability of individual equilibria
remain separate questions.

## Shell radiation and atmospheric transport

Five partial models extracted from [ExoDepot](https://github.com/HajimeKawahara/exodepot/tree/41eee447c288305fb455c2423cb177a9b5b8ef75/methods)
and the [escape study](https://github.com/HajimeKawahara/exojax-escape/blob/93db4b70d3c503c9a7362a0957506db9f0bea595/doc/kelt9b_unified.md)
start at revision `1`. For example, select
`planetlib.atmosphere.conservative_deposition.model` to reuse the heating rule.
Each file contains one model. Its equations are maintained in the native
`sympy` fields.

| Definition | What the adopter supplies | What the definition gives |
| --- | --- | --- |
| [Zoned shell geometry](../catalog/radiation/zoned_shell_geometry.yaml) | Straight ray, common opaque core, signed cone edges and the grid in each zone | Sphere and cone tests, cell membership and ordered visit lengths |
| [Shell mean intensity](../catalog/radiation/shell_mean_intensity.yaml) | Ordered visits, boundary illumination, prescribed coefficients and area weights | Directed exit and path mean, two-direction volume average and local response at fixed incident intensity |
| [Conservative deposition](../catalog/atmosphere/conservative_deposition.yaml) | Heating flux per pressure interval and receiving cell edges | Integrated heating per cell, conserving the total for a complete partition |
| [Normal stress](../catalog/atmosphere/normal_stress.yaml) | Two fixed states at one interface and a sound-speed convention | Smallest normal momentum mismatch attainable at a common mass flux up to the sonic limit |
| [Meridional circulation](../catalog/atmosphere/meridional_circulation.yaml) | Radial density, trial speed profile and angular weight | An axisymmetric mass-conserving velocity field with sealed radial boundaries |

For emission, keep the far and near visits in order. A summed chord depth
alone loses the incident field at each visit. The mean-intensity integrals
also work at zero extinction. In a zoned atmosphere the adopter must supply
appropriate illumination, direction weights and complete shell coverage.
Doubling a core ray assumes the omitted interval has the same directional
mean.

For dynamics, a vanishing stress floor tests a local necessary condition.
A sealed circulation satisfies mass continuity. A steady solution still
needs independent force and energy budgets. The [symbolic tests](../tests/test_shell_transport.py)
check these definitions on bounded cases. The catalog keeps mathematical
review, provider correspondence and empirical applicability separate and
initially open.

## Original source survey

The survey used local source files and committed reviews. Catalog evidence
links pin the inspected revisions.

| Repository and inspected HEAD | Findings used in the design |
| --- | --- |
| ExoGibbs `08d3d85a6680` | Sun–Yao returns binary mass fraction and distinguishes total pressure from water partial pressure. Older contract prose loosely mentions fugacity. The extracted definition follows the source and later paper review's partial-pressure interpretation. Selected source and contract files match HEAD. Unrelated local changes were present. |
| ExoInventory `02540ee13cfb` | Historical provider snapshot and a later paper review are separate records. Static equation/coefficient agreement is supported in that review. Empirical target-host transfer stays unknown. Consumer Gibbs continuation and live composition need their own evaluation. |
| ExoEOS `1032f58872bd` | Coefficients match the Hirschmann basalt regression, but oxide and MELTS endmember denominators differ. Follow-up supplementary-data review narrows the uncertainty without replacing old assessments. |
| exojax-escape `18064c9f743c` | Shared energy exchange, atomic inverse relations, current Coulomb rescaling and the isothermal wind are extracted with their distinct scopes. Historical small-atom comparisons and later extended-atom reviews remain upstream. Their support is not transferred. |
| ExoJAX `19fe37b5509d` | No tracked MCEG contract was found. Inspected LTE strengths use wavenumber and per-absorber normalization. Their relation to Hz-based volume coefficients requires explicit density, population and Jacobian conventions. Untracked non-LTE work and unrelated local changes were excluded. |

The inspected ExoGibbs contract has SHA-256
`c1a94e3e111e6e992b31c80eb6b36aad9558381bf56fa8ecdd2188b1081363b1`.
The historical ExoInventory provider snapshot has SHA-256
`becaf73f32e226915d753186a4ac3ed0398fee2a8e37e0d7d45e007e582eab8f`.
The difference comes from relocating an evidence path.
Both retain distinct immutable references and their original assessments.
