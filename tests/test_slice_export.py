import json
import subprocess
import sys

from okaido.slice_export import slice_data


def test_same_seed_same_json():
    a = json.dumps(slice_data("s1"), sort_keys=True)
    assert a == json.dumps(slice_data("s1"), sort_keys=True)
    assert a != json.dumps(slice_data("s2"), sort_keys=True)


def test_deterministic_across_processes():
    code = "import json;from okaido.slice_export import slice_data;print(json.dumps(slice_data('x'),sort_keys=True))"
    out = [subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout for _ in range(2)]
    assert out[0] == out[1] == json.dumps(slice_data("x"), sort_keys=True) + "\n"


def test_slice_has_one_stretch_and_one_town_with_a_hatago_door():
    d = slice_data("s1")
    assert d["stretch"]["stretch"] in ("flat", "mountain")
    assert d["stretch"]["length_px"] > 0 and d["stretch"]["enemies"]
    doors = d["town"]["doors"]
    assert any(x["kind"] == "hatago" for x in doors)
    assert d["town"]["length_px"] > 0
    assert all(0 <= x["x"] <= d["town"]["length_px"] for x in doors)
    assert d["meal"]["name"]


def test_mountain_stretch_has_fewer_enemies_at_once():
    seen = {}
    for i in range(200):
        d = slice_data(f"m{i}")
        seen.setdefault(d["stretch"]["stretch"], set()).add(d["stretch"]["max_at_once"])
    assert max(seen["mountain"]) < max(seen["flat"])
