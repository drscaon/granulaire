import json

import pytest

from granulaire import __version__
from granulaire.cli import main


def test_list(capsys):
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "beach_sand" in out and "Reference" in out
    assert "Agricultural" in out and "wood_pellets" in out


def test_version(capsys):
    with pytest.raises(SystemExit):
        main(["--version"])
    assert __version__ in capsys.readouterr().out


def test_generate_with_toggles(tmp_path, capsys):
    code = main(
        [
            "generate",
            "--preset",
            "rounded_gravel",
            "--count",
            "4",
            "--copies",
            "1",
            "--no-vary",
            "size",
            "--moisture",
            "--moisture-weights",
            "0,0,1,0",
            "--out",
            str(tmp_path),
        ]
    )
    assert code == 0
    summary = json.loads((tmp_path / "rounded_gravel" / "manifest.json").read_text())["summary"]
    assert summary["variations"]["size"] is False
    assert summary["moisture"]["grains_per_state"]["wet"] == 4


def test_generate_no_shuffle(tmp_path):
    args = ["generate", "--preset", "glass_beads", "--count", "3", "--copies", "2", "--no-shuffle"]
    assert main([*args, "--out", str(tmp_path)]) == 0
    summary = json.loads((tmp_path / "glass_beads" / "manifest.json").read_text())["summary"]
    assert summary["shuffled"] is False
    assert summary["shapes"] == 3 and summary["grains"] == 6
    rows = (tmp_path / "glass_beads" / "instances.csv").read_text().splitlines()
    assert len(rows) == 7


@pytest.mark.parametrize("option", ["--count", "--copies"])
def test_generate_rejects_non_positive_counts(option, capsys):
    with pytest.raises(SystemExit) as err:
        main(["generate", option, "0"])
    assert err.value.code == 2
    assert "must be at least 1" in capsys.readouterr().err


def test_render(tmp_path):
    pytest.importorskip("matplotlib")
    main(
        [
            "generate",
            "--preset",
            "beach_sand",
            "--count",
            "3",
            "--copies",
            "1",
            "--moisture",
            "--out",
            str(tmp_path),
        ]
    )
    folder = tmp_path / "beach_sand"
    assert main(["render", str(folder)]) == 0
    assert main(["render-moisture", str(folder)]) == 0
    for name in ("shape_sheet.png", "mix_preview.png"):
        assert (folder / name).stat().st_size > 0
    assert (tmp_path / "moisture_states.png").stat().st_size > 0
    gallery = tmp_path / "gallery.png"
    assert main(["render-gallery", str(folder), "--grains", "2", "--output", str(gallery)]) == 0
    assert gallery.stat().st_size > 0


def test_count_is_the_number_of_shapes():
    from granulaire.cli import build_parser

    assert build_parser().parse_args(["generate", "--count", "7"]).count == 7


@pytest.mark.parametrize(
    "command", ["render", "render-moisture", "render-gallery", "sim-test", "blender-test"]
)
def test_a_folder_that_does_not_exist_is_named(tmp_path, capsys, command):
    missing = tmp_path / "output" / "nothing"
    with pytest.raises(SystemExit) as stop:
        main([command, str(missing)])
    assert stop.value.code == 2
    message = capsys.readouterr().err
    assert f"{missing} does not exist" in message and "granulaire generate" in message
    assert not missing.exists()
