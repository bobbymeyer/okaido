import xml.etree.ElementTree as ET

import pytest

from okaido.plot import checkpoint_files, plot_road, plot_town, write_checkpoints
from okaido.road import generate_road
from okaido.town import generate_town

NS = "{http://www.w3.org/2000/svg}"


def test_town_plot_is_valid_svg_and_deterministic():
    town = generate_town("a", "medium")
    svg = plot_town(town)
    assert svg == plot_town(generate_town("a", "medium"))
    root = ET.fromstring(svg)
    assert root.tag == NS + "svg"


def test_town_plot_has_one_rect_per_plot():
    town = generate_town("b", "small")
    root = ET.fromstring(plot_town(town))
    plots = [r for r in root.iter(NS + "rect") if r.get("class", "").startswith("plot ")]
    assert len(plots) == sum(len(p) for p in town["sides"].values())


def test_town_plot_marks_facilities_and_cranks():
    town = generate_town("c", "large")
    root = ET.fromstring(plot_town(town))
    classes = [r.get("class") for r in root.iter(NS + "rect")]
    for kind, n in town["counts"].items():
        assert classes.count(f"plot {kind}") == n
    assert len([e for e in root.iter(NS + "path") if e.get("class") == "crank"]) == 2


def test_road_plot_has_one_mark_per_station():
    road = generate_road("r", "short")
    root = ET.fromstring(plot_road(road))
    assert len([e for e in root.iter(NS + "circle")]) == road["count"]
    assert plot_road(road) == plot_road(generate_road("r", "short"))


def test_checkpoint_set_is_five_towns_and_one_road(tmp_path):
    names = checkpoint_files()
    assert len([n for n in names if n.startswith("town-")]) == 5
    assert len([n for n in names if n.startswith("road-")]) == 1
    paths = write_checkpoints(tmp_path)
    assert sorted(p.name for p in paths) == sorted(names)
    for p in paths:
        ET.fromstring(p.read_text(encoding="utf-8"))
    # same output on a second run
    again = write_checkpoints(tmp_path / "b")
    assert [p.read_text() for p in paths] == [p.read_text() for p in again]


def test_five_towns_cover_all_tiers():
    tiers = {generate_town(s, t)["tier"] for s, t in __import__("okaido.plot", fromlist=["TOWN_SET"]).TOWN_SET}
    assert tiers == {"small", "medium", "large"}
