"""O3a: seeded road. Same seed, same road; spacing inside the table's range."""
import csv
from pathlib import Path

import pytest

from okaido.road import PRESETS, STRETCH_TYPES, generate_road, land_spacing_range, load_spacing

SPACING = Path(__file__).parent.parent / "data" / "road-spacing.csv"
CHOU_KEN = 60


def test_spacing_table_schema():
    with SPACING.open(encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        assert r.fieldnames == ["no", "station", "distance_text", "distance_ken", "kind", "source", "note"]
        rows = list(r)
    assert [int(x["no"]) for x in rows] == list(range(1, 54))
    assert all(x["source"].startswith("ja.wikipedia.org/wiki/東海道五十三次") for x in rows)
    assert {x["kind"] for x in rows} == {"land", "sea", "river_boat"}


def test_spacing_table_matches_note_for_oiso():
    # Infinite Tokaido gives Oiso as 27 chou from Hiratsuka (data/stations.csv oiso-spacing).
    oiso = next(x for x in load_spacing() if x["no"] == 8)
    assert oiso["distance_ken"] == 27 * CHOU_KEN


def test_spacing_total_close_to_printed_total():
    # Page lists 126 ri 6 chou 1 ken as the Edo-Kyoto figure; rows plus Sanjo (3 ri) are 23 ken short. Every row was
    # re-checked against the page, so the gap is in the source. Tolerance 50 ken catches a misread row.
    total = sum(x["distance_ken"] for x in load_spacing()) + 3 * 36 * CHOU_KEN
    printed = (126 * 36 + 6) * CHOU_KEN + 1
    assert abs(total - printed) <= 50


def test_land_range():
    lo, hi = land_spacing_range()
    assert (lo, hi) == (16 * CHOU_KEN, (4 * 36 + 8) * CHOU_KEN)  # Akasaka 16 chou; Hakone 4 ri 8 chou


def test_same_seed_same_road():
    assert generate_road("plum-rain-crane", 20) == generate_road("plum-rain-crane", 20)


def test_different_seeds_differ():
    assert generate_road("a", 20) != generate_road("b", 20)


def test_seed_types_are_equivalent_where_documented():
    assert generate_road(12345, 10) == generate_road("12345", 10)


@pytest.mark.parametrize("preset", sorted(PRESETS))
def test_presets_and_spacing_inside_range(preset):
    lo, hi = land_spacing_range()
    for seed in range(100):
        road = generate_road(f"seed-{seed}", preset)
        assert len(road["stations"]) == PRESETS[preset]
        for st in road["stations"]:
            assert lo <= st["distance_ken"] <= hi
            assert st["stretch"] in STRETCH_TYPES
            assert st["width_m"][0] >= 4 and st["width_m"][1] <= 9


def test_station_count_integer_and_bounds():
    assert len(generate_road("x", 7)["stations"]) == 7
    with pytest.raises(ValueError):
        generate_road("x", 1)


def test_road_is_plain_json_data():
    import json
    r = generate_road("x", "short")
    assert json.loads(json.dumps(r)) == r
    assert r["seed"] == "x" and r["count"] == 10


def test_mountain_stretches_are_narrow():
    seen = set()
    for seed in range(50):
        for st in generate_road(f"m{seed}", 53)["stations"]:
            seen.add(st["stretch"])
            if st["stretch"] == "mountain":
                assert st["width_m"] == [4, 7]
            else:
                assert st["width_m"] == [9, 9]
    assert seen == {"flat", "mountain"}


def test_same_seed_same_road_across_processes():
    import subprocess, sys
    code = "from okaido.road import generate_road; import json; print(json.dumps(generate_road('a', 53)))"
    outs = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True,
                           env={"PYTHONHASHSEED": h, "PATH": ""}).stdout for h in ("1", "2")}
    assert len(outs) == 1


def test_unknown_preset_is_value_error():
    with pytest.raises(ValueError):
        generate_road("x", "huge")
