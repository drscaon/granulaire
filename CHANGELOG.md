# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.0.0] - 2027-01-08

First stable version. From here on, the same version, preset, seed and options give the same drawn and measured values, and a release that changes them for an existing preset and seed raises the major version ([what 1.0 promises](https://github.com/drscaon/primvaria/blob/main/docs/stability.md)). Apart from the contract version they state and a thicker ground, the files are those of 0.11.0b3.

### Changed

- Files state `primvaria:contract = "1"`: the [contract](https://github.com/drscaon/primvaria/blob/main/docs/contract.md) is no longer a candidate, and its rules are the same. Requires primvaria-contract 1.x.
- The ground is 25 cm thick instead of 2 cm, its top still at z = 0 (primvaria-contract 1.0.0): grains that fell 0.6 to 0.9 m passed through 2 cm in one step of 1/120 s, in engines without continuous collision.

### Fixed

- `generate --simready` writes the grain's hull in millimetres under a scale of 0.001, the same shape: in metres PhysX drops up to 0.7 mm of a hull, and NVIDIA's importer turns a grain smaller than half a millimetre into a cube of 1 mm. A second run in the same folder no longer fails on the files of the first (primvaria-contract 1.0.0).

### Documentation

- README: the licence covers the code, and what you generate is yours, for any use.
- README: what a version promises, and how to keep an evaluation comparable.

## [0.11.0b3] - 2027-01-01 (beta)

### Documentation

- New logo, shared by the five projects of Primvaria: a graduated ring that holds what the project makes, in 3D in the README and flat for small sizes (`docs/images/`).
- README: the opening paragraph names Isaac Lab and PhysX, where every preset is run too, beside MuJoCo and Blender.

## [0.11.0b2] - 2026-12-31 (beta)

### Changed values

- 60 of the 2,400 grains of the default draw (glass beads apart), in 17 presets, have another mesh: their measured axes move by up to 4 % and their angularity by up to 10 %. Volumes and masses do not change. Glass beads: the intermediate and short axes move by up to 0.1 %. The positions in a scene follow its largest grain.

### Fixed

- The same seed gives the same grain on every processor. Processors round the last bit of a sine or a power differently, and that bit could add a step to the grid on which a flat or long grain is meshed, which moved its whole mesh by half a step: about 3 % of the grains could come out otherwise on another machine, or with another version of NumPy. The same bit chose the axes along which a glass bead, an exact sphere, is measured, and the points of its collider. With the oldest and the newest packages Granulaire accepts, 1,625 grains of the 25 presets now have the same values to the last digit of the tables. A new test makes every preset a second time with another rounding.
- One rock in 160 of `marble_chips`, `railway_ballast`, `iron_ore` and `coal` had a hole in its surface, where a lump reached the edge of that grid. The grid now grows until the surface is closed.
- A folder that does not exist is named, with the command that writes it, where `render`, `render-moisture`, `render-gallery`, `sim-test` and `blender-test` showed an error of Python or OpenUSD.

### Documentation

- The examples of the pages run as they are, in the order of the page, from an empty folder: the README's `render` commands asked for a pack it had not generated, as did docs/openusd.md. CI runs them on every commit.

## [0.11.0b1] - 2026-12-30 (beta)

### Added

- A PhysX layer, `granulaire_<preset>_physx.usda` (Isaac Sim, Isaac Lab's PhysX backend): the grains' hulls in millimetres under a scale of 0.001, the same shapes in the world. In metres PhysX drops up to 0.7 mm of a hull, and NVIDIA's importer turns a grain smaller than half a millimetre into a cube of 1 mm (24 of 24 shapes of dune sand, 20 of lunar regolith, 12 of beach sand). `--engines physx`, which wrote nothing, now writes it, and it is in the default. `python -m granulaire.physx` checks it. Run in the open-source PhysX SDK on CPU: 200 grains of each of the 25 presets stay on the ground and come to rest at 1/240 s.

### Fixed

- Newton layer: contacts are as hard as in the MuJoCo pile test (`mjc:solref`, `mjc:solimp`, read by Newton's MuJoCo solver, the default of Isaac Lab). With MuJoCo's own values a grain at rest sank 0.3 mm into the ground at any step; now 0.1 mm at 1/240 s.

### Documentation

- docs/limits.md: the dust of the two regoliths ends a little under the surface in PhysX.
- The README names Isaac Lab and PhysX among the engines the files are run in, and links to how to use them in Isaac Lab.

## [0.10.0b2] - 2026-12-22 (beta)

### Documentation

- `granulaire generate --help` explains every option (units, defaults, accepted values), each `--no-vary` aspect, and ends with examples and the link to the documentation. docs/usage.md's table now lists every option (it lacked `--preset`, `--out`, `--no-vary`, `--nominal`, the moisture options and `--deformable`); a test keeps the page and the command line in step and checks that the examples parse.

## [0.10.0b1] - 2026-12-15 (beta)

### Documentation

- Limits: rigid grains not run in Isaac Sim (a gap in the checks), and Newton raising small grains' inertia (a limit of its solver at 1 ms for the regoliths' finest dust).
- Physics: Newton is checked in Primvaria's CI, and raises most grains' inertia unless its `ModelBuilder` is told to keep the file's.

### Removed

- The options deprecated before 1.0: `--shapes` (now only `--count`), and the per-aspect flags `--no-size`, `--no-shape`, `--no-roundness`, `--no-mineralogy`, `--no-orientation` and their `--size`… forms (now only `--no-vary ASPECTS` and `--nominal`).

## [0.9.0b1] - 2026-12-08 (beta)

### Changed

- Supported Pythons are the tested ones, 3.11 to 3.14: the release checks run on 3.14 on Linux, Windows and macOS, and the classifiers list 3.11 to 3.14. Python 3.15 waits for `usd-core` wheels.
- `generate --count N`: the number of distinct grain shapes, the same name as in Maillage, Filaire and Quincaillerie (GRA-07). `--shapes`, its former name, still works; `--copies` is unchanged.

## [0.8.0b1] - 2026-12-01 (beta)

### Added

- `generate --simready --author NAME --license ID`: each distinct asset of the pack also exported alone in NVIDIA's SimReady layout (profile Robotics-Prop 5.0.0, Isaac Sim's asset check), in `<out>/simready/`, with metadata, thumbnail and Wikidata category (primvaria-contract 0.6.0b1). Refused without author and licence.

## [0.7.0b1] - 2026-11-27 (beta)

### Documentation

- The README links to Primvaria's note on how standards are used; the pull request checklist gains a line for it.

### Changed

- `tests/test_contract.py`, `test_pack.py` and `test_golden.py` import the shared tests of primvaria-contract 0.3.0b1 (`primvaria_contract.testing`) instead of keeping a copy of them; the same tests run, one for one. Requires primvaria-contract 0.3.0b1.
- The code of the Primvaria contract comes from the new package primvaria-contract, which
  this generator now requires, instead of copies kept identical in the four generators.
  `contract`, `pack`, `ground` and `conformance` stay as modules of this package and give
  the same names as before, filled in with this generator's name and version: nothing
  changes for code that imports them or for `python -m granulaire.conformance`. The contract
  tests on stages written by hand moved to primvaria-contract; `tests/test_contract.py`
  keeps the tests of this generator's files.
- `granulaire.validate` (the OpenUSD validators) comes from primvaria-contract too, which this
  generator now requires at 0.2.0b1 or later; `python -m granulaire.validate` works as before. It now also reports a path that does not exist (`not found`) and fails, as Filaire's did.
- CI runs at two levels. On a commit (push to main, pull request): the tests not marked
  `slow` on Ubuntu and Python 3.12 only, and the engine checks on two presets, the first one and one picked from the commit's hash (`.github/ci_presets.py`). Before a release and with the "Run
  workflow" button: every test, platform and Python, the oldest OpenUSD and every
  preset, as before. `release.yml` runs that full level first and releases nothing
  unless it passes. Tests of 8 s or more are marked `slow` (`pytest -m "not slow"` runs
  the others).

### Added

- `generate --usdz`: also write the pack's file as one `.usdz` package, with the textures and files it references and its engine layers inside (`primvaria_contract.usdz`, primvaria-contract 0.5.0b1); off by default, so the output is unchanged. Each package passes OpenUSD's validators with their packaging rules and opens in Blender.
- Every material says what it is made of with a semantic label (`semantics:labels:material`, Primvaria contract section 5), as NVIDIA's SimReady profiles ask; the shared ground is labelled `ground` and rendered with its own grey material (`concrete`). Requires primvaria-contract 0.4.0b1. The grains' label is the preset (`rice`).

## [0.6.0b1] - 2026-11-24 (beta)

### Added

- A Newton layer beside every file, `granulaire_<preset>_newton.usda` (contract section 9,
  a new engine layer): `newton:contactGap` on each prototype's collider, a quarter of its
  smallest extent and at most 0.5 mm. The file is unchanged; `python -m granulaire.newton`
  checks the layer.
- `generate --engines LIST` (`write_outputs(…, engines=…)`): the engine layers to write
  (`physx`, `omniphysics`, `newton`, comma-separated, or `none`); by default all of them, as
  the four Primvaria generators do.

## [0.5.0b1] - 2026-11-20 (beta)

### Breaking changes

- A prototype's materials are inside it: `Grain_NNN/Looks/Mat[_<state>]` and
  `Looks/Phys[_<state>]`, instead of `/World/Looks/Mat_NNN[_<state>]` and a
  shared `/World/Looks/Phys[_<state>]`; the OmniPhysics layer's deformable
  material too (`Looks/Soft[_<state>]`). A grain referenced alone into
  another stage lost its colour and its friction; it now keeps them
  (PRV-40). The values are unchanged.

### Changed values

- Every physical value now names its source (PRV-33), and the values that
  did not match theirs were corrected: `wheat` density 1400 → 1250 kg/m³
  (kernel true density, 1177 to 1333) and friction 0.40 → 0.44 (0.41 to
  0.62 on wood); `lunar_regolith` density 3100 → 2920 kg/m³ (JSC-1A's
  specific gravity, 2.92); `glass_beads` friction 0.35 → 0.40 (glass on
  glass, about 22°). Comments corrected to Folk's sorting classes:
  `volcanic_sand` is moderately well sorted, the regoliths poorly sorted.
- A grain records only the drawn values its body uses (PRV-34). No longer
  recorded: `aspect_ratio` for a rock or a superellipsoid (always 1, unused);
  `facets` and `roundness_p` for anything but a rock; `elongation` for a
  cylinder, a tube or a sphere; `flatness`, `lumpiness`, `taper`, `chips` and
  `pits` for a sphere (glass beads); `taper` and `chips` for a tube. The
  draws and the grains are unchanged. `prototype_metrics.csv` leaves
  `facets` and `roundness_p` empty for a grain that is not a rock.

### Added

- `docs/sources.md` and `granulaire/sources.py`: the source of every physical
  value (sedimentology's size and sorting classes, EN 13450 for ballast,
  mineral and kernel densities, friction angles, or an estimate with what it
  rests on) and the range each source gives. `tests/test_sources.py` fails
  on a value with no source, on a value outside its source's range, and when
  the page is not the module's tables (PRV-33).
- The conformance check (shared by the four generators) checks that an asset
  is whole on its own (contract, section 4): every relationship or connection
  inside an asset root (a material binding, a physics material, a joint's
  bodies) points inside it, in every variant (PRV-40).
- The conformance check (`contract.conformance`, `python -m granulaire.conformance`,
  shared by the four generators) checks sections 7 and 8 of the contract: a
  variant set and its variants are named in `snake_case`, have a default
  selection, and the set is one section 7 lists, with its meaning, for the
  asset's generator (`contract.VARIANT_SETS`); no variant changes what identifies the asset (its `assetInfo`,
  `primvaria:*` identity and semantic labels), each variant being selected in
  turn on a copy of the stage; a mate frame is an `Xform` named `MateFrame` or
  `MateFrame_<feature>`, inside an asset, in every variant; nothing is written
  under `primvaria:mate:*`, which is not in the contract yet (PRV-35).
- `generate --no-vary ASPECTS` and `--nominal`, as in the other generators of
  the suite: `--no-vary size,orientation` keeps those aspects nominal, and an
  unknown aspect is refused. `--no-size`, `--no-shape`… still work, and are
  deprecated (PRV-35).
- `docs/variation.md`: how every drawn value follows its preset, which values
  each kind of grain records, and every preset's numbers, written from
  `granulaire/declared.py` and the presets; `tests/test_distributions.py`
  draws 2000 grains of every preset and checks each value's range and
  distribution, and that a grain records exactly the values of its body
  (PRV-34).
- Reproducibility references (`tests/test_golden.py`, shared by the four
  generators): four cases of fixed preset, seed and options whose pack tables
  must give the same drawn and measured values on every Python and platform
  of the CI. Contract, section 6, rule 1 (PRV-32).

## [0.4.0b1] - 2026-11-13 (beta)

### Breaking changes

- Packing peanuts and cherry tomatoes are rigid bodies in the file, like every
  other grain: the file holds plain OpenUSD and `UsdPhysics` only. What makes
  them deformable (NVIDIA OmniPhysics schema, tetrahedral simulation mesh,
  deformable material) is a layer over the file,
  `granulaire_<preset>_omniphysics.usdc`, to open instead of the file in Isaac
  Sim (`omniphysics.py`, `python -m granulaire.omniphysics` to check a pack).
  `--no-deformable` no longer changes the file: it only leaves the layer out.
  The pile tests run on these presets as on the others.
- `usd_export.export_stage` loses its `deformable` argument.

- Pack files (Primvaria contract): `instances.csv` (grain positions) and `summary.json` are replaced by
  `instances.csv` and `manifest.json`, the same in the four generators. The
  table is read back from the OpenUSD files, one row per asset: identity,
  aspects, `variation:<name>` and `measured:<name>` columns, then the
  generator's own; the former summary is the manifest's `summary`.
- The stage no longer carries the preset's label as custom data on `/World`
  (`granulaire:preset`): each grain names its preset in `primvaria:preset`
  (Primvaria contract).

### Added

- Semantic labels on every asset, with OpenUSD's `UsdSemantics.LabelsAPI`:
  `semantics:labels:class` (`grain` and the preset (`crushed_gravel`)) and
  `semantics:labels:instance` (the asset's name). `instances.csv` gains a
  `classes` column and `manifest.json` lists the classes of the pack; the
  conformance check requires the labels (`contract.write_labels`,
  `contract.labels`).
- `python -m granulaire.conformance` refuses engine data in a file (schemas and
  attributes of PhysX or OmniPhysics belong in an engine layer, contract
  section 9) and checks that an engine layer lies over the file it is named
  after and over nothing else. `contract.py` and `tests/test_contract.py`
  stay the same in the four generators.
- `examples/`: four short scripts, each explained by its own comments (a first
  pack and its ground truth, one aspect switched off, reading the file with
  OpenUSD alone, the pile test in MuJoCo); a test runs each one.
- The generated sizes are checked against the preset's grading curve: the
  tests draw 2000 sizes per preset and compare them with the target law
  (Kolmogorov–Smirnov) and check that each grain has the size that was drawn.
  `manifest.json` gains `grading` in its summary: the pack's sizes against the
  target, with the statistic and its p-value (`granulaire.generator.grading`).
- What was measured on each grain is written in the file as
  `primvaria:measured:<name>` (`mass_kg`, `mass_<state>_kg`, `volume_m3`, `sphericity`, `convexity`, `angularity_deg`, the three axes…).
- `python -m granulaire.conformance` also checks every pack it finds: the table must
  say what the files say. `pack.py` and `tests/test_pack.py` are shared by the
  four generators.
- Ground truth of the variation, in the file (Primvaria contract, variation
  model): `primvaria:variation:aspects`, the aspects that were switched on, and
  one `primvaria:variation:<name>` per drawn value (`diameter_m`, `elongation`, `flatness`, `facets`, `roundness_p`, `chips`, `pits`, `mineral`, `color_rgb`…).
  `python -m granulaire.conformance` requires the aspects on every asset.
- `CONTRIBUTING.md`, issue templates (bug report, material preset request),
  `SECURITY.md` and `CITATION.cff`.
- Primvaria OpenUSD contract, version 0
  ([docs/contract.md](https://github.com/drscaon/primvaria/blob/main/docs/contract.md)):
  every grain is a model of kind `component` with `assetInfo` (name,
  identifier, version) and the attributes `primvaria:contract`,
  `primvaria:generator`, `primvaria:version`, `primvaria:preset` and
  `primvaria:seed`; `/World` is an `assembly`, `/World/Grains` and
  `/World/Prototypes` are groups.
- `python -m granulaire.conformance`: checks files against the contract (stage
  units, model hierarchy, identity). Run in the tests and, in CI, on every
  preset.

### Changed

- The README's table of outputs says that `instances.csv` holds each asset's classes, with a link to the
  semantic labels.
- The README is a third of its former length; the detail moved, unchanged, to
  `docs/`: `usage.md`, `openusd.md`, `physics.md`, `limits.md`,
  `development.md`. [primvaria.com/granulaire](https://primvaria.com/granulaire/)
  is built from these files.
- Limits: no angle of repose is published for any preset. Two CPU tests in
  MuJoCo (lifted cylinder, tilting bed) did not reproduce real materials, and
  the limit is written down instead of a number.
- Continuous integration runs the checks shared by the four generators
  (Primvaria's reusable workflow).

## [0.3.0b1] - 2026-11-11 (beta)

### Breaking changes

- Python 3.11 or later (was 3.10): MuJoCo 4 requires it, and Python 3.10 reached
  its end of life in October 2026.
- `usd-core` 26.5 or later (was 24.0): the OpenUSD validators do not load from
  earlier wheels (25.5 lacks the validator libraries, 25.8 and 25.11 the
  UsdPreviewSurface definitions), and 24.x has no `UsdValidation` at all. A CI
  job runs the tests on exactly 26.5.
- MuJoCo 4 (`mujoco>=4.0`, was 3.2) for the `sim` and `dev` extras; MuJoCo 3 is no
  longer supported.
- The ground and physics scene are the same in every Primvaria project (`ground.py`, the
  same file in each): `/World/PhysicsScene`, gravity 9.81 m/s² along −Z; `/World/Ground`,
  a 2 cm box (`UsdGeom.Cube`) whose top is z = 0, covering the content with 0.5 m to
  spare, rendered, no PhysX attributes; `/World/GroundMaterial`, static friction 0.6,
  dynamic 0.5, restitution 0.1. A test checks every generated file against it.
  Granulaire's ground was a flat mesh sized to the pile, with its physics material at
  `/World/Looks/Phys_ground` (friction 0.6/0.54); that prim is gone.
- Rigid grains collide with a new `collision` child mesh (purpose `guide`, convex hull
  of at most 64 points, scaled back to the full hull's volume), not with the render
  mesh, which no longer has `CollisionAPI`. The physics material is bound on the
  collider; the render mesh keeps the visual one. Tools that read the render mesh
  as the collider must read `collision` instead. PhysX caps a hull at 64 vertices by
  default and rebuilt a coarser grain on its own: MuJoCo, Blender and PhysX now collide
  with the same shape, within 2.4 % of the grain's size of its full hull. The Blender
  pile test takes the file's collider instead of reducing the render mesh itself.

### Added

- `granulaire sim-test`: pile test in MuJoCo, built from the OpenUSD file only
  (collision hulls, masses through the moisture variants, friction, ground);
  checks mass, finite values, ground, overlap, energy and rest. The MuJoCo
  model is written next to the report. Extra `sim`.
- `granulaire blender-test` (and `blender-script`): the same pile test in
  Blender, through Blender's USD importer; runs with the `bpy` module (extra
  `blender`, Python 3.13) or with `blender` on the PATH.
- Both run in scaled units (lengths and gravity by the same factor, masses by
  another), which leaves the motion unchanged: sand and regolith grains, not
  usable at real scale, pass too. CI runs both on all 25 presets.
- `python -m granulaire.validate FILE_OR_FOLDER`: every OpenUSD `UsdValidation` validator
  (what `usdchecker` runs) on each file and each variant; the tests and a CI job
  (every preset) require no error and no warning.

### Changed

- README: the same header as the other Primvaria projects (PyPI and suite
  badges), an Engines table matching the suite's engine matrix, and links to
  primvaria.com.

## [0.2.0b3] - 2026-10-29 (beta)

First release on PyPI.

### Changed

- Released on PyPI (`pip install granulaire`) by the release workflow, through Trusted Publishing.
- README images and links use absolute URLs, so that they show on PyPI; the README links to Primvaria, the suite the project belongs to.

## [0.2.0b2] - 2026-10-23 (beta)

Second beta: two new materials (25 in all), distinct river and beach pebbles,
friction documentation, optional shuffling, and continuous integration.

### Added
- `rubber_mulch` preset (Industrial): shredded recycled-tyre nuggets, ~20 mm,
  torn and jagged, very grippy (friction 0.85) and bouncy (restitution 0.55),
  natural black with dyed nuggets; surface water only.
- `cherry_tomatoes` preset (Agricultural): ~25 mm glossy fruit with a stem
  scar, deformable (E ≈ 0.5 MPa, ν ≈ 0.45) for NVIDIA OmniPhysics, no moisture.
- Shuffling is optional: `--no-shuffle` on the command line, `shuffle=False` in
  `generate_scene`, places the copies of each shape side by side. Shapes,
  positions and orientations are unchanged. `summary.json` records `shuffled`.
- `surface_roughness` preset entry: glossy surfaces (fruit skin) in the USD
  materials and the previews.
- Deformable materials also apply `OmniPhysicsBaseMaterialAPI` (density,
  friction) and `PhysxDeformableMaterialAPI` with
  `physxDeformableMaterial:elasticityDamping`, which controls how much a
  deformable grain bounces (starting values, uncalibrated).
- README section "Friction and restitution": values per preset and moisture
  state, which engines use them, and limits (cohesion, rolling resistance).
- Blender screenshots of gravel and sand in the README ("In Blender").
- Continuous integration with GitHub Actions: lint, tests on Python 3.10–3.13
  (Linux) and on macOS and Windows, command-line smoke test, package build and
  check.
- Release workflow: a `v*` tag builds the packages and publishes them on the
  GitHub release, marked as a pre-release for alpha, beta and rc versions.
- Dependabot for GitHub Actions and Python dependencies.
- CI, Python and license badges in the README.
- GitHub Flow: changes reach `main` only through pull requests from
  short-lived branches; a versioned `pre-push` hook (`.githooks/`) refuses
  direct pushes to `main`.

### Changed
- River and beach pebbles now differ in shape and material:
  - `river_pebbles`: rounder and more equant (mean S/I ~0.71), uniformly
    smooth, no fracture chips; earthy mix of tan quartzite, grey granite, brown
    sandstone, buff limestone, green greenstone and red jasper;
  - `beach_pebbles`: flatter discs and ovals (mean S/I ~0.38), polished, no
    pits; black, charcoal and blue-grey basalt, white and grey marble, with a
    higher density (2850 kg/m³), lower absorption and friction.
  README tables (weight gain, physics limits) and moisture gallery updated.
- `--shapes` and `--copies` (and `shapes=`, `copies=` in Python) reject values
  below 1 with a clear message; their defaults (100 and 5) are shown in the help.
- README: deformable grains are stated as untested in Isaac Sim; the Python
  example writes both scenes it generates.
- GitHub Actions moved to versions running on Node.js 24 (`actions/checkout@v7`,
  `actions/setup-python@v7`, `actions/upload-artifact@v7`), removing the
  Node.js 20 deprecation warnings.

### Fixed
- Grains in the OpenUSD scene are spaced from their full reach (bounding
  sphere), so angular grains can no longer start in contact with a neighbour.
- `mix_preview.png` places grains without overlaps and follows `--no-shuffle`.

## [0.2.0b1] - 2026-10-22 (beta)

First beta, under the new name Granulaire.

### Added
- MIT license.
- "Granulaire" logo (light and dark versions, "ai" highlighted, a shaded
  hexagonal grain as the dot of the "i") and a Physical AI description in the
  README.
- Agricultural presets: `wheat`, `maize`, `rice`, `beans`, `soybean`; pellet presets:
  `plastic_pellets`, `wood_pellets`; new categories Agricultural and Pellets.
- Deformable packing peanuts: `packing_peanuts` (EPS), new Packaging
  category. Tube shape family (S, C or straight), tetrahedral
  simulation mesh (`UsdGeom.TetMesh`) and NVIDIA OmniPhysics deformable
  schemas (body, volume simulation, bind pose, material). Deformable
  simulation works only with NVIDIA OmniPhysics (Omniverse, Isaac Sim 5+);
  `--no-deformable` exports them as rigid bodies for other engines.
  No moisture states: EPS never gets wet.
- Shape families: superellipsoid (kernels, seeds) and cylinder (pellets),
  plus crease, crown dent, kidney bend and axial end cuts.
- Per-preset irregularity: fracture chips, low-frequency lumps, egg/wedge
  taper and pits, so material families look clearly different.
- `granulaire render-gallery`: several grains per preset shown in every
  moisture state; README illustrated with the gallery of all presets.
- README section on physics limits by grain size: which presets are unstable
  in current rigid-body engines, recommended settings, and why perception use
  is unaffected.

### Changed
- **Project renamed from `granulat` to `granulaire`**: Python package
  (`import granulaire`), command line (`granulaire`), PyPI name, output file
  names (`granulaire_<preset>.usdc`) and the USD attribute namespace
  (`granulaire:*`, was `granulat:*`). Files exported by 0.1.0 keep the old
  attribute names.
- Grains are meshed from implicit volumes with marching cubes (new
  dependency: scikit-image). Triangles stay well shaped on flat fracture
  faces; meshes are watertight.
- Shapes generated for a given seed differ from 0.1.0; each grain now uses its
  own random stream.
- L, I and S are measured along the principal axes (faster than the
  minimum-volume box); all metrics are computed at unit scale so micron-sized
  grains are measured reliably.

### Fixed
- Dark scratch marks on flat faces of crushed grains (folded sliver triangles).
- Measurement failure on the smallest regolith grains.

## [0.1.0] - 2026-10-22

### Added
- Procedural grain shapes: random convex polyhedron rounded by a p-norm gauge,
  scaled to a target nominal diameter; exact spheres for the reference preset.
- Shape metrics measured on every generated mesh: nominal diameter, Zingg
  ratios, Wadell sphericity, convexity, angularity proxy.
- 15 presets in 6 categories: Sand, Gravel, Pebbles, Industrial, Space, Reference.
- OpenUSD export: prototypes plus referencing grains, rigid body, mass,
  convex-hull collision, UsdPreviewSurface and UsdPhysics materials.
- Per-grain moisture as a `moisture` variant set (dry, damp, wet, saturated)
  changing mass, appearance, friction, restitution and a custom capillary
  cohesion attribute.
- Variation toggles: size, shape, roundness, mineralogy, orientation, moisture;
  turning one off leaves the other random draws unchanged.
- `granulat` command line: `list`, `generate`, `render`, `render-moisture`.
- CPU previews: shape sheet, mixed-scene preview, metrics chart, moisture states.
- Test suite (pytest) and lint configuration (ruff).
