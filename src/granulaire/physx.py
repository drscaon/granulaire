"""PhysX settings (Isaac Sim, Isaac Lab), as an OpenUSD layer over a file.

The main file holds plain OpenUSD and the standard `UsdPhysics` schemas. What PhysX needs and cannot
guess from it is written here, in `<file>_physx.usda`: a layer whose only sublayer is the main file and
which adds, as `over`s on each prototype's collider (and so on every grain):

* its hull in millimetres, under a scale of 0.001: the same shape in the world. In metres PhysX drops up
  to 0.7 mm of it, and NVIDIA's importer turns a grain smaller than half a millimetre into a cube of 1 mm
  (hulls.py says why).

The distance from which contacts are generated is left to PhysX, which sizes it from its step, 1.4 mm at
1/120 s. Sized to the grain, as the Newton layer does, sand fell through the ground.

Open the layer instead of the file to get both. Engines other than PhysX ignore it. Packing peanuts and
cherry tomatoes stay rigid here: their deformable form is the OmniPhysics layer's.

    python -m granulaire.physx output/crushed_gravel     # check the layer of a pack

The check here is structural; Primvaria runs the layers in the open-source PhysX SDK, on CPU
(scripts/physx_check.py).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pxr import Sdf, Usd, UsdGeom, UsdPhysics

from . import hulls

SUFFIX = "_physx"


def overlay_path(usd) -> Path:
    return Path(usd).with_name(f"{Path(usd).stem}{SUFFIX}.usda")


def _hulls(stage):
    """The hull colliders written on their own prim, a prototype's, not the grains that reference them."""
    for prim in Usd.PrimRange.AllPrims(stage.GetPseudoRoot()):
        if hulls.is_hull(prim) and any(spec.path == prim.GetPath() for spec in prim.GetPrimStack()):
            yield prim


def write_overlay(usd) -> Path:
    """Write `<file>_physx.usda` beside an OpenUSD file and return its path."""
    usd = Path(usd)
    out = overlay_path(usd)
    out.unlink(missing_ok=True)
    layer = Sdf.Layer.CreateNew(str(out))
    layer.subLayerPaths.append(f"./{usd.name}")
    stage = Usd.Stage.Open(layer)
    base = Usd.Stage.Open(str(usd))
    UsdGeom.SetStageMetersPerUnit(stage, UsdGeom.GetStageMetersPerUnit(base))
    UsdGeom.SetStageUpAxis(stage, UsdGeom.GetStageUpAxis(base))
    UsdPhysics.SetStageKilogramsPerUnit(stage, UsdPhysics.GetStageKilogramsPerUnit(base))
    stage.SetDefaultPrim(stage.GetPrimAtPath(base.GetDefaultPrim().GetPath()))
    for prim in list(_hulls(stage)):
        hulls.write(prim)
    layer.Save()
    return out


def check(path) -> list[str]:
    """Structural problems of a PhysX layer (empty: none)."""
    path = Path(path)
    layer = Sdf.Layer.FindOrOpen(str(path))
    main = path.with_name(path.stem.removesuffix(SUFFIX) + ".usdc")
    if not main.exists():
        return [f"no file {main.name} beside it"]
    if list(layer.subLayerPaths) != [f"./{main.name}"]:
        return [f"its only sublayer must be ./{main.name}"]
    base = Usd.Stage.Open(str(main))
    everything = Usd.PrimRange.AllPrims(base.GetPseudoRoot())
    problems = []
    if any(a.GetName().startswith("physx") for p in everything for a in p.GetAttributes()):
        problems.append(f"{main.name} holds PhysX data itself")
    stage = Usd.Stage.Open(str(path))
    paths = {p.GetPath() for p in Usd.PrimRange.AllPrims(base.GetPseudoRoot())}
    if extra := [p for p in Usd.PrimRange.AllPrims(stage.GetPseudoRoot()) if p.GetPath() not in paths]:
        problems.append(f"defines prims the file does not have: {extra[0].GetPath()}")
    for prim in _hulls(stage):
        if wrong := hulls.problem(prim):
            problems.append(f"{prim.GetPath()}: {wrong}")
    return problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check the PhysX layers (*_physx.usda) of packs or files.")
    ap.add_argument("paths", nargs="+", type=Path)
    args = ap.parse_args(argv)
    files = []
    for p in args.paths:
        files += sorted(p.rglob(f"*{SUFFIX}.usda")) if p.is_dir() else [p]
    if not files:
        print("no PhysX layer found")
        return 1
    bad = 0
    for f in files:
        problems = check(f)
        bad += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '} {f}")
        for line in problems[:10]:
            print(f"     {line}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
