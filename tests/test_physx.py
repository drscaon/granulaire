"""PhysX keeps a small hull only in millimetres: a layer over the file gives it so, not the file."""

import numpy as np
import pytest
from pxr import Sdf, Usd, UsdGeom

from granulaire import contract, hulls, physx
from granulaire.generator import generate_scene, write_outputs
from granulaire.validate import validate


def _grains(file):
    """{path: the points of a grain's collider in the world, in millimetres}."""
    stage = Usd.Stage.Open(str(file))
    cache, found = UsdGeom.XformCache(), {}
    for prim in stage.Traverse():
        if hulls.is_hull(prim) and "/Grains/" in str(prim.GetPath()):
            matrix = np.array(cache.GetLocalToWorldTransform(prim))
            points = np.asarray(prim.GetAttribute("points").Get(), float)
            found[str(prim.GetPath())] = (points @ matrix[:3, :3] + matrix[3, :3]) * 1000
    return found


@pytest.mark.parametrize("key", ["crushed_gravel", "lunar_regolith", "packing_peanuts"])
def test_every_grain_keeps_its_hull(key, tmp_path):
    folder = write_outputs(generate_scene(key, shapes=3, copies=2, seed=1), tmp_path)
    file, layer = folder / f"granulaire_{key}.usdc", folder / f"granulaire_{key}_physx.usda"
    assert physx.overlay_path(file) == layer
    assert list(Sdf.Layer.FindOrOpen(str(layer)).subLayerPaths) == [f"./{file.name}"]
    assert physx.check(layer) == [] and physx.main([str(folder)]) == 0
    assert validate(layer) == [] and contract.check(layer) == []
    assert contract.engine_data(Usd.Stage.Open(str(file))) == []
    before, after = _grains(file), _grains(layer)
    assert len(before) == 6 and before.keys() == after.keys()
    for path, points in before.items():  # read through the reference to the prototype
        size = np.ptp(points, axis=0).max()
        np.testing.assert_allclose(after[path], points, atol=1e-3 * size)


def test_a_hull_that_is_not_the_files_is_refused(tmp_path):
    folder = write_outputs(generate_scene("crushed_gravel", shapes=2, copies=1, seed=1), tmp_path)
    layer = folder / "granulaire_crushed_gravel_physx.usda"
    stage = Usd.Stage.Open(str(layer))
    points = next(filter(hulls.is_hull, Usd.PrimRange.AllPrims(stage.GetPseudoRoot()))).GetAttribute("points")
    points.Set((np.asarray(points.Get()) * 1.01).tolist())
    stage.GetRootLayer().Save()
    assert any("hull is not the file's" in p for p in physx.check(layer))
