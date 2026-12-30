# OpenUSD layout and contract

The ground and physics scene, OpenUSD compliance, and what the Primvaria contract writes on every grain.

Part of the [Granulaire](../README.md) documentation.

## Ground and physics scene (the same in every Primvaria project)

Every file with physics carries the same two prims, so that assets from
different generators can share one scene and every engine gets the same floor:

| Prim | What it is |
|---|---|
| `/World/PhysicsScene` | gravity 9.81 m/s² along −Z |
| `/World/Ground` | a static box (`UsdGeom.Cube`, `CollisionAPI`), its top face at z = 0, covering the content with 0.5 m to spare on each side (1 m × 1 m at least), grey and rendered, no PhysX attributes (engines derive their contact offsets) |
| `/World/GroundMaterial` | its physics material: static friction 0.6, dynamic friction 0.5, restitution 0.1, a wooden or concrete floor |

The code is in the package primvaria-contract (`primvaria_contract.ground`, given
here as `granulaire.ground`), on which Granulaire, Maillage, Filaire and Quincaillerie
depend; a test checks every generated file against it. The MuJoCo
checks and the Blender rigid-body checks take the ground's friction from the
file (Blender's cloth, in Maillage, has its own collision settings).

## Engine layers

The file holds plain OpenUSD and `UsdPhysics`. What an engine needs and cannot
guess from it is a layer beside it, whose only sublayer is the file: open the
layer instead of the file in that engine. `generate --engines` chooses the
layers (`physx`, `newton`, `omniphysics`, several, or `none`; all by default).
Packing peanuts and cherry tomatoes stay rigid in the first two; their
deformable form is the [OmniPhysics layer](usage.md#deformable-grains-packing-peanuts-cherry-tomatoes)'s.

### PhysX layer

`granulaire_<preset>_physx.usda`, for Isaac Sim and Isaac Lab's PhysX backend:
on each prototype's collider, and so on every grain, the same convex hull with
its points in millimetres, under a scale of 0.001. In metres, PhysX drops the
points that stand out of a hull by less than 0.7 mm, and NVIDIA's importer
replaces a hull smaller than half a millimetre by a cube of 1 mm: most grains
of the regoliths and of dune sand, half of beach sand's.

`python -m granulaire.physx <folder>` checks the layer. It was run in the
open-source PhysX SDK, on CPU, for every preset
([trial](https://github.com/drscaon/primvaria/blob/main/docs/trials/physx-sdk-cpu.md)); not in Isaac Sim itself. Use 120 steps per second or more: at 60
a grain that falls 0.5 m can pass through the ground.

### Newton layer

`granulaire_<preset>_newton.usda`: on each prototype's collider, and so on
every grain,

- `newton:contactGap`, the distance from which contacts are generated: a
  quarter of the prototype's smallest extent, at most 0.5 mm (sand: about
  0.05 mm). Newton's own default, 0.1 m, is meant for robots: with grains it
  floods the contact buffer;
- `mjc:solref` and `mjc:solimp`, how hard a contact is to Newton's MuJoCo
  solver, the default of Isaac Lab: with MuJoCo's own values a grain at rest
  sinks 0.3 mm into the ground, with these 0.1 mm at 1/240 s.

`python -m granulaire.newton <folder>` checks the layer. Primvaria's CI opens
it in Newton 1.8 on CPU, with its XPBD solver, for every preset: every grain
at rest on the ground, the mass as in the pack.

## OpenUSD compliance

```bash
granulaire generate --preset beach_sand
python -m granulaire.validate output/beach_sand
```

This runs every validator of OpenUSD's `UsdValidation` registry on each file,
the checks `usdchecker` runs: composition, stage metadata (meters, Z up),
geometry, material bindings, shaders, UsdPhysics rigid bodies and colliders.
Each file is checked once per variant (every moisture state), since a variant
that is not selected is not composed. The tests and CI require no error and no
warning, on every preset.

What the files use of the OpenUSD Core Specification 1.0, and which schemas
give them their meaning beyond it, is in the
[Primvaria contract, section 13](https://github.com/drscaon/primvaria/blob/main/docs/contract.md#13-openusd-core-specification).

## Primvaria contract

```bash
python -m granulaire.conformance output/beach_sand
```

Granulaire is part of [Primvaria](https://primvaria.com) and follows its
[mission](https://github.com/drscaon/primvaria/blob/main/MISSION.md) and its
[OpenUSD contract](https://github.com/drscaon/primvaria/blob/main/docs/contract.md),
version 0, which the four generators share. Every grain is an asset any tool
can find without knowing Granulaire: a model of kind `component` (under
`/World`, an `assembly`) with `assetInfo` (name, identifier, version) and the
attributes `primvaria:contract`, `primvaria:generator`, `primvaria:version`,
`primvaria:preset` and `primvaria:seed`, written on the prototype and
inherited by each grain that references it. The command above checks the
stage units, the model hierarchy and this identity; the tests and CI require
it on every preset.

What was drawn for each grain is in the file too, its ground truth:
`primvaria:variation:aspects` lists the aspects that were switched on
(`size`, `shape`, `roundness`, `mineralogy`, `orientation`, `moisture`) and `primvaria:variation:<name>` holds each drawn value
(`diameter_m`, `elongation`, `flatness`, `facets`, `roundness_p`, `chips`, `pits`, `mineral`, `color_rgb`…; only those its body uses, see [variation.md](variation.md)). They are written on the prototype; a grain adds its own drawn `moisture` state, and its orientation is its transform. An aspect that is switched off is still recorded, at its
nominal value, and the other aspects keep their draws.

What was measured on each grain once generated is there as well, as
`primvaria:measured:<name>` (`mass_kg`, `mass_<state>_kg`, `volume_m3`, `sphericity`, `convexity`, `angularity_deg`, the three axes…).
The pack's `instances.csv` is read back from the OpenUSD files, one row per
asset with the same names (`variation:<name>`, `measured:<name>`), and
`manifest.json` says what the pack is; both have the same shape in the four
generators, and the command above fails when the table and the files disagree.

Each grain also says what it is with OpenUSD's own semantic labels
(`UsdSemantics.LabelsAPI`), which renderers such as Isaac Sim turn into
segmentation masks: `semantics:labels:class` holds `grain` and the preset (`crushed_gravel`), and
`semantics:labels:instance` the asset's name. Each grain's instance label is its own name (`g_0042`); its classes are written on the prototype it references. The classes are a
column of `instances.csv` and are listed in `manifest.json`.

Every material also says what it is made of, in the taxonomy `material`: `semantics:labels:material` holds the preset (`rice`), on the grains' looks and physics materials, and `concrete` on the shared ground's (contract, section 5).
