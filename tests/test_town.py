"""O3b: seeded town. Same seed, same town; 100 seeds fall inside the reference ranges."""
import json
import subprocess
import sys

import pytest

from okaido.quotas import load_quotas, tier_ranges
from okaido.town import (CRANK_ZONE, HONJIN_GAP, FACILITIES, FRONTAGE_KEN, generate_town, reference_ranges)

SEEDS = [f"seed-{i}" for i in range(100)]


def test_same_seed_same_town():
    assert generate_town("kasumi", "small") == generate_town("kasumi", "small")
    assert generate_town("kasumi") == generate_town("kasumi")


def test_same_seed_same_town_across_processes():
    code = "import json;from okaido.town import generate_town;print(json.dumps(generate_town('abc'),sort_keys=True))"
    outs = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout
            for _ in range(2)}
    assert len(outs) == 1
    assert json.loads(outs.pop()) == json.loads(json.dumps(generate_town("abc"), sort_keys=True))


def test_different_seeds_differ():
    assert len({json.dumps(generate_town(s), sort_keys=True) for s in SEEDS}) > 50


def test_bad_tier_rejected():
    with pytest.raises(ValueError):
        generate_town("x", "huge")


def test_reference_ranges_come_from_the_quota_table():
    ref = reference_ranges()
    derived = tier_ranges(load_quotas())
    for tier in ("small", "medium", "large"):
        for m in ("population", "honjin", "hatago"):
            assert ref[tier][m] == derived[tier][m][:2]
    assert ref["small"]["waki_honjin"] == (0, 1)  # no dated small figure; Futagawa and Fujikawa have 1


@pytest.mark.parametrize("tier", ["small", "medium", "large"])
def test_100_seeds_inside_reference_range(tier):
    ref = reference_ranges()[tier]
    for s in SEEDS:
        t = generate_town(s, tier)
        assert t["tier"] == tier
        c = t["counts"]
        for m in ("population", "honjin", "waki_honjin", "hatago", "toiyaba", "houses"):
            lo, hi = ref[m]
            val = t["population"] if m == "population" else t["houses"] if m == "houses" else c[m]
            assert lo <= val <= hi, (s, m)


def test_default_tier_mix_covers_all_tiers():
    assert {generate_town(s)["tier"] for s in SEEDS} == {"small", "medium", "large"}


def test_counts_match_plots():
    for s in SEEDS:
        t = generate_town(s)
        plots = [p for side in t["sides"].values() for p in side]
        assert len(plots) == t["houses"]
        for kind in FACILITIES:
            assert sum(p["kind"] == kind for p in plots) == t["counts"][kind], (s, kind)


def test_frontage_is_continuous_and_sized():
    for s in SEEDS[:30]:
        t = generate_town(s)
        for side in t["sides"].values():
            pos = 0.0
            for p in side:
                assert p["start_ken"] == pytest.approx(pos)
                lo, hi = FRONTAGE_KEN[p["kind"]]
                assert lo <= p["frontage_ken"] <= hi
                pos += p["frontage_ken"]
        assert t["street_ken"] == pytest.approx(max(sum(p["frontage_ken"] for p in side)
                                                    for side in t["sides"].values()))


def test_two_crank_ends():
    t = generate_town("kasumi")
    assert [c["end"] for c in t["cranks"]] == ["start", "end"]
    assert all(c["kind"] == "masugata" and c["jog"] in ("left", "right") for c in t["cranks"])


def test_adjacency_rules():
    for s in SEEDS:
        t = generate_town(s)
        for side in t["sides"].values():
            n = len(side)
            for i, p in enumerate(side):
                if p["kind"] != "house":  # no facility in the crank zones
                    assert CRANK_ZONE <= i < n - CRANK_ZONE, (s, i, p["kind"])
            honjin = [i for i, p in enumerate(side) if p["kind"] == "honjin"]
            assert all(b - a >= HONJIN_GAP for a, b in zip(honjin, honjin[1:])), s  # honjin never neighbours honjin
        # every waki-honjin sits next to or across from a honjin when the town has one
        if t["counts"]["honjin"]:
            for side_name, side in t["sides"].items():
                other = t["sides"]["south" if side_name == "north" else "north"]
                for i, p in enumerate(side):
                    if p["kind"] == "waki_honjin":
                        near = [side[j]["kind"] for j in (i - 1, i + 1) if 0 <= j < len(side)]
                        near += [other[j]["kind"] for j in range(max(0, i - 1), min(len(other), i + 2))]
                        assert "honjin" in near, (s, i)


def test_reference_ranges_hardcoded_spot_checks():
    ref = reference_ranges()
    assert ref["small"]["houses"] == (168, 387)
    assert ref["medium"]["houses"] == (458, 692)
    assert ref["large"]["houses"] == (1234, 2924)
    assert ref["medium"]["waki_honjin"] == (1, 3) and ref["large"]["waki_honjin"] == (1, 1)
    assert ref["large"]["toiyaba"] == (1, 2)
