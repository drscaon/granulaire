"""The same seed gives the same grain on every processor (docs/stability.md of primvaria).

Processors round the last bit of a sine, a power or a norm differently, so a grain must not hang on
it. Each preset is made twice here, the second time with the last bit of its shape's arithmetic moved
at random, as another processor would; what is measured must agree, and so must the collider."""

import numpy as np
import pytest
import trimesh

from granulaire import generate_scene, shape
from granulaire.presets import PRESETS
from granulaire.usd_export import collision_hull

GRAINS = 12


@pytest.fixture
def another_processor(monkeypatch):
    """Call it to move the last bit of what the shape's functions return, from then on."""

    def start(seed=0):
        rng = np.random.default_rng(seed)

        def last_bit(a):
            move = rng.integers(-1, 2, np.shape(a))
            return np.where(move == 0, a, np.nextafter(a, np.where(move > 0, np.inf, -np.inf)))

        def moved(f):
            return lambda *args: last_bit(f(*args))

        for name in ("_rounded_gauge", "_superellipsoid_gauge", "_cylinder_gauge"):
            monkeypatch.setattr(shape, name, moved(getattr(shape, name)))
        monkeypatch.setattr(shape._Noise, "__call__", moved(shape._Noise.__call__))
        tube, sphere = shape._tube, shape.icosphere

        def moved_tube(rng, params):
            gauge, extent = tube(rng, params)
            return moved(gauge), last_bit(extent)

        monkeypatch.setattr(shape, "_tube", moved_tube)
        monkeypatch.setattr(shape, "icosphere", lambda n: (last_bit(sphere(n)[0]), sphere(n)[1]))

    return start


@pytest.mark.parametrize("preset", sorted(PRESETS))
def test_the_last_bit_of_the_arithmetic_changes_no_grain(preset, another_processor):
    here = generate_scene(preset, shapes=GRAINS, copies=1, seed=11).prototypes
    another_processor()
    there = generate_scene(preset, shapes=GRAINS, copies=1, seed=11).prototypes
    for i, (a, b) in enumerate(zip(here, there, strict=True)):
        assert trimesh.Trimesh(a["verts"], a["faces"], process=False).is_watertight, f"grain {i} is open"
        for name, value in a["metrics"].items():
            assert b["metrics"][name] == pytest.approx(value, rel=1e-7), f"grain {i}: {name}"
        assert b["verts"] == pytest.approx(a["verts"], abs=1e-9 * np.ptp(a["verts"])), f"grain {i}"
        size = np.ptp(a["verts"])
        assert collision_hull(b["verts"])[0] == pytest.approx(collision_hull(a["verts"])[0], abs=1e-6 * size)


def test_a_whole_number_of_steps_is_not_one_more_by_rounding():
    sizes = np.random.default_rng(0).uniform(0.05, 1.2, 10_000)
    for steps in (14, 18, 48):
        for size in (sizes, np.nextafter(sizes, 2), np.nextafter(sizes, 0)):
            assert (shape._steps(size, 2 * sizes / steps) == steps).all()
    assert shape._steps(np.array([1.0]), 2 / 14.3).tolist() == [15]  # what is not whole is still covered


def test_a_bead_measures_its_diameter_along_every_axis():
    for bead in generate_scene("glass_beads", shapes=3, copies=1, seed=2).prototypes:
        m = bead["metrics"]
        across = np.ptp(bead["verts"], axis=0)
        assert (m["L_m"], m["I_m"], m["S_m"]) == pytest.approx(tuple(across), rel=1e-9)
        assert m["elongation_IL"] == pytest.approx(1, abs=1e-9)
        assert m["flatness_SI"] == pytest.approx(1, abs=1e-9)


def test_a_lump_that_reaches_the_edge_of_the_grid_leaves_no_hole():
    """One rock in 160 of four presets had an open surface, so a wrong volume and mass. This was one."""
    chip = generate_scene("marble_chips", shapes=14, copies=1, seed=7).prototypes[13]
    assert trimesh.Trimesh(chip["verts"], chip["faces"], process=False).is_watertight
