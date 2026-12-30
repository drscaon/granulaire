"""Command-line interface.

granulaire list
granulaire generate --preset beach_sand [--count 100] [--copies 5] [--no-shuffle] [--seed 1]
                  [--no-vary size,shape,roundness,mineralogy,orientation | --nominal]
                  [--moisture] [--moisture-weights 40,30,20,10]
granulaire render output/beach_sand output/crushed_gravel
granulaire render-moisture output/beach_pebbles output/crushed_gravel output/beach_sand
granulaire sim-test output/crushed_gravel [--grains 40]        (MuJoCo, needs [sim])
granulaire blender-test output/crushed_gravel [--grains 40]    (Blender, needs bpy)
granulaire blender-script
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

from primvaria_contract import simready, usdz

from . import __version__, moisture
from .contract import ENGINES, engine_list
from .generator import Variations, generate_scene, moisture_applies, summarize, write_outputs
from .presets import CATEGORIES, PRESETS

VARIATION_HELP = {
    "size": "diameter from the grading curve (off: d50 for all)",
    "shape": "elongation, flatness and irregularity drawn (off: mean values)",
    "roundness": "facets and edge rounding drawn (off: median values)",
    "mineralogy": "mineral and tint drawn (off: dominant mineral)",
    "orientation": "random orientation (off: all aligned)",
}
GENERATE_EXAMPLES = (
    ("granulaire generate", "100 beach sand grain shapes, 5 copies of each, mixed"),
    ("granulaire generate --preset river_pebbles --count 20 --copies 3", "60 pebbles of 20 shapes"),
    ("granulaire generate --preset crushed_gravel --moisture", "a moisture state drawn per grain"),
    ("granulaire generate --preset wheat --no-vary size,orientation", "same size, all aligned"),
    ("granulaire generate --preset coal --nominal --count 1", "the nominal grain alone, 5 copies"),
)


def _generate_epilog() -> str:
    width = max(len(a) for a in VARIATION_HELP)
    aspects = "\n".join(
        textwrap.fill(h, 96, initial_indent=f"  {a:<{width}}  ", subsequent_indent=" " * (width + 4))
        for a, h in VARIATION_HELP.items()
    )
    examples = "\n".join(f"  {c}\n      {h}" for c, h in GENERATE_EXAMPLES)
    return (
        "aspects (--no-vary; each has its own random stream, so turning one off leaves the others):\n"
        f"{aspects}\n\n"
        "lists: 'granulaire list' (presets by category, with their nominal size)\n\n"
        f"examples:\n{examples}\n\n"
        "documentation: https://github.com/drscaon/granulaire/blob/main/docs/usage.md"
    )


# SimReady (PRV-66): what each grain is, for the export's metadata. Wikidata codes checked
# by hand; a preset without a closer item keeps the general one (granular material).
SIMREADY = {"grain": ("granular material", "Q1155083", (1.0, 0.0, 0.0))}
SIMREADY_PRESETS = {
    p: ("sand", "Q34679", (1.0, 0.0, 0.0)) for p in ("beach_sand", "dune_sand", "volcanic_sand")
}


def _cmd_list(_args) -> int:
    for c in CATEGORIES:
        print(c)
        for k, p in PRESETS.items():
            if p["category"] == c:
                notes = [] if p.get("moisture", True) else ["no moisture"]
                if p.get("deformable"):
                    notes.append("deformable")
                note = f"  ({', '.join(notes)})" if notes else ""
                print(f"  {k:<18} {p['label']:<30} ~{2.0 ** (-p['phi_mean']):.3g} mm{note}")
    return 0


def _aspects(names):
    """The type of --no-vary: a comma-separated list of aspect names, each one known."""

    def parse(text: str) -> tuple:
        got = tuple(t.strip() for t in text.split(",") if t.strip())
        unknown = [t for t in got if t not in names]
        if unknown:
            raise argparse.ArgumentTypeError(
                f"unknown aspect {', '.join(unknown)}: expected some of {','.join(names)}"
            )
        return got

    return parse


def _generated(text: str) -> str:
    """The type of a generated folder or file named on the command line: it must exist."""
    if not Path(text).exists():
        raise argparse.ArgumentTypeError(f"{text} does not exist: 'granulaire generate' writes it")
    return text


def _positive_int(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be at least 1, got {value}")
    return value


def _cmd_generate(args) -> int:
    simready.check_arguments(args)
    off = set(VARIATION_HELP) if args.nominal else set(args.no_vary)
    var = Variations(**{k: k not in off for k in VARIATION_HELP}, moisture=args.moisture)
    if args.moisture and not moisture_applies(args.preset):
        print(f"moisture ignored: not applicable to '{PRESETS[args.preset]['label']}'")
    scene = generate_scene(
        args.preset,
        args.count,
        args.copies,
        args.seed,
        var,
        args.moisture_weights,
        args.deformable,
        args.shuffle,
    )
    out = write_outputs(scene, args.out, engines=args.engines)
    summary = summarize(scene)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"written to {out}")
    if args.usdz:
        for package in usdz.package_pack(out):
            print(f"package {package}")
    if args.simready:
        files = simready.export_pack(
            out,
            author=args.author,
            license=args.license,
            describe=simready.by_class(SIMREADY, SIMREADY_PRESETS),
        )
        print(f"simready: {len(files)} assets in {Path(out) / 'simready'}")
    return 0


def _cmd_render(args) -> int:
    from . import render

    folders = [Path(f) for f in args.folders]
    for folder in folders:
        print(render.shape_sheet(folder))
        print(render.mix_preview(folder))
    print(render.metrics_chart(folders[:6], folders[0].parent / "metrics.png"))
    return 0


def _cmd_render_moisture(args) -> int:
    from . import render

    folders = [Path(f) for f in args.folders]
    print(render.moisture_states(folders, folders[0].parent / "moisture_states.png"))
    return 0


def _cmd_render_gallery(args) -> int:
    from . import render

    folders = [Path(f) for f in args.folders]
    out = Path(args.output) if args.output else folders[0].parent / "moisture_gallery.png"
    print(render.moisture_gallery(folders, out, grains=args.grains))
    return 0


def _cmd_sim_test(args) -> int:
    try:
        from .sim import mujoco_test
    except ImportError:
        print('MuJoCo is needed: pip install "granulaire[sim]"', file=sys.stderr)
        return 2
    code = 0
    for folder in args.folders:
        report = mujoco_test.run(folder, args.out, args.grains)
        print(mujoco_test.summary(report))
        code |= not report["passed"]
    return code


def _blender_script() -> Path:
    return Path(__file__).parent / "blender" / "pile_test.py"


def _cmd_blender_test(args) -> int:
    forwarded = []
    if args.grains:
        forwarded += ["--grains", str(args.grains)]
    if args.out:
        forwarded += ["--out", args.out]
    code = 0
    for folder in args.folders:
        try:
            import bpy  # noqa: F401
        except ImportError:
            blender = shutil.which("blender")
            if blender is None:
                print(
                    "Blender is needed: install the bpy module (Python 3.13) or put blender on the PATH, "
                    f'or run: blender -b -P "{_blender_script()}" -- {folder}',
                    file=sys.stderr,
                )
                return 2
            cmd = [blender, "-b", "-P", str(_blender_script()), "--", folder, *forwarded]
            code |= subprocess.call(cmd)
        else:
            from .blender import pile_test

            code |= pile_test.main([folder, *forwarded])
    return code


def _cmd_blender_script(_args) -> int:
    print(_blender_script())
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="granulaire",
        description="Realistic granular assets generator for Physical AI, exporting to OpenUSD.",
    )
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="list presets by category").set_defaults(func=_cmd_list)

    g = sub.add_parser(
        "generate",
        help="generate a grain library and an OpenUSD scene",
        description="Generate grains of one preset, their pack tables and an OpenUSD scene (a pile on the "
        "ground), in <out>/<preset>.",
        epilog=_generate_epilog(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    g.add_argument(
        "--preset",
        default="beach_sand",
        choices=sorted(PRESETS),
        metavar="PRESET",
        help="grain type (default: beach_sand); 'granulaire list' shows each preset",
    )
    g.add_argument(
        "--count",
        type=_positive_int,
        default=100,
        metavar="N",
        help="number of distinct grain shapes, as --count in the other generators (default: 100)",
    )
    g.add_argument(
        "--copies",
        type=_positive_int,
        default=5,
        metavar="K",
        help="copies of each shape: the scene has N x K grains (default: 5)",
    )
    g.add_argument(
        "--shuffle",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="mix the copies in random order (default); --no-shuffle puts the copies of each shape side "
        "by side, shapes and positions unchanged",
    )
    g.add_argument(
        "--seed",
        type=int,
        default=1,
        metavar="S",
        help="random seed: the same options and seed give the same scene (default: 1)",
    )
    g.add_argument(
        "--out",
        default="output",
        metavar="DIR",
        help="output root folder; the pack goes in DIR/<preset> (default: output)",
    )
    g.add_argument(
        "--no-vary",
        metavar="ASPECTS",
        type=_aspects(tuple(VARIATION_HELP)),
        default=(),
        help="aspects that stay nominal, comma-separated, the others unchanged (list below)",
    )
    g.add_argument("--nominal", action="store_true", help="no aspect varies: the nominal grain")
    g.add_argument(
        "--moisture",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="write the 'moisture' variant set and draw a state per grain (dry, damp, wet, saturated), "
        "which sets its mass, look and friction; off (default): no variant set, every grain dry. "
        "Ignored for presets it does not apply to",
    )
    g.add_argument(
        "--moisture-weights",
        default=moisture.DEFAULT_WEIGHTS,
        metavar="W",
        help=f"with --moisture, the share of grains per state, dry,damp,wet,saturated "
        f"(default: {moisture.DEFAULT_WEIGHTS})",
    )
    g.add_argument(
        "--deformable",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="deformable presets (packing peanuts, cherry tomatoes): also write the NVIDIA OmniPhysics "
        "layer that makes them deformable in Omniverse / Isaac Sim (the file itself holds rigid bodies)",
    )
    g.add_argument(
        "--engines",
        type=engine_list,
        default=ENGINES,
        metavar="LIST",
        help=f"engine layers beside each file, comma-separated, or none (default: {','.join(ENGINES)})",
    )
    g.add_argument(
        "--usdz",
        action="store_true",
        help="also write the pack's file as one .usdz package, with what it depends on and its engine layers",
    )
    simready.add_arguments(g)
    g.set_defaults(func=_cmd_generate)

    r = sub.add_parser("render", help="shape sheet, mixed preview and metrics chart (needs [render])")
    r.add_argument("folders", nargs="+", type=_generated, help="output folders written by 'generate'")
    r.set_defaults(func=_cmd_render)

    rm = sub.add_parser("render-moisture", help="one grain per preset in the four moisture states")
    rm.add_argument("folders", nargs="+", type=_generated, help="output folders generated with --moisture")
    rm.set_defaults(func=_cmd_render_moisture)

    rg = sub.add_parser("render-gallery", help="several grains per preset in every moisture state")
    rg.add_argument("folders", nargs="+", type=_generated, help="output folders written by 'generate'")
    rg.add_argument("--grains", type=int, default=5, help="grains shown per preset and state")
    rg.add_argument("--output", help="image path (default: <root>/moisture_gallery.png)")
    rg.set_defaults(func=_cmd_render_gallery)

    s = sub.add_parser("sim-test", help="pile test in MuJoCo, read back from the OpenUSD file (needs [sim])")
    s.add_argument("folders", nargs="+", type=_generated, help="output folders written by 'generate'")
    s.add_argument("--grains", type=_positive_int, default=None, help="test only the first N grains")
    s.add_argument("--out", default=None, help="report folder (default: <folder>/sim_test)")
    s.set_defaults(func=_cmd_sim_test)

    b = sub.add_parser("blender-test", help="pile test in Blender, through Blender's USD importer")
    b.add_argument("folders", nargs="+", type=_generated, help="output folders written by 'generate'")
    b.add_argument("--grains", type=_positive_int, default=None, help="test only the first N grains")
    b.add_argument("--out", default=None, help="report folder (default: <folder>/blender_test)")
    b.set_defaults(func=_cmd_blender_test)

    sub.add_parser(
        "blender-script", help="print the path of the Blender pile-test script, to run with Blender"
    ).set_defaults(func=_cmd_blender_script)
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
