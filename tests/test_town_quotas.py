"""Schema and tier tests for data/town-quotas.csv and data/town-tiers.csv (O2b)."""
import csv
from pathlib import Path

from okaido.quotas import HOLDOUT, TIER_LIMITS, load_quotas, tier_of, tier_ranges

DATA = Path(__file__).parent.parent / "data"
QUOTA_COLUMNS = ["id", "place", "station_no", "road", "year", "population", "houses", "honjin",
                 "waki_honjin", "hatago_min", "hatago_max", "toiyaba", "source", "note"]
TIER_COLUMNS = ["tier", "metric", "min", "max", "n", "source"]
SOURCE_PREFIXES = ("https://ja.wikipedia.org/wiki/", "Infinite Tokaido")


def test_columns_and_unique_ids():
    with (DATA / "town-quotas.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == QUOTA_COLUMNS
        ids = [r["id"] for r in reader]
    assert len(ids) >= 20 and len(ids) == len(set(ids))


def test_every_row_has_a_source_and_valid_numbers():
    for r in load_quotas():
        assert r["source"].startswith(SOURCE_PREFIXES), r["id"]
        assert r["place"] and r["road"], r["id"]
        for k in ("population", "houses", "honjin", "waki_honjin", "hatago_min", "hatago_max", "toiyaba"):
            assert r[k] is None or r[k] >= 0, (r["id"], k)
        if r["hatago_min"] is not None:
            assert r["hatago_max"] is not None and r["hatago_min"] <= r["hatago_max"], r["id"]
        if r["year"] is not None:
            assert 1600 <= r["year"] <= 1868, r["id"]


def test_futagawa_matches_stations_table():
    f = next(r for r in load_quotas() if r["place"] == "Futagawa")
    assert (f["population"], f["houses"], f["honjin"], f["waki_honjin"]) == (1468, 328, 1, 1)


def test_tier_of_uses_house_count():
    assert tier_of(0) == "small" and tier_of(TIER_LIMITS[0] - 1) == "small"
    assert tier_of(TIER_LIMITS[0]) == "medium" and tier_of(TIER_LIMITS[1] - 1) == "medium"
    assert tier_of(TIER_LIMITS[1]) == "large"


def test_tier_ranges_exclude_holdouts_and_other_roads():
    ranges = tier_ranges(load_quotas())
    assert set(ranges) == {"small", "medium", "large"}
    for tier, metrics in ranges.items():
        for m, (lo, hi, n) in metrics.items():
            assert lo <= hi and n >= 1, (tier, m)
    assert "Futagawa" in HOLDOUT and "Tsumago" in HOLDOUT
    # Futagawa is held out, so the small hatago range rests on the remaining dated towns (two as of O2b).
    assert ranges["small"]["hatago"][2] >= 2


def test_tiers_csv_matches_computed_ranges():
    ranges = tier_ranges(load_quotas())
    with (DATA / "town-tiers.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == TIER_COLUMNS
        rows = list(reader)
    assert rows, "town-tiers.csv is empty"
    for r in rows:
        assert r["source"].startswith("derived from data/town-quotas.csv")
        lo, hi, n = ranges[r["tier"]][r["metric"]]
        assert (float(r["min"]), float(r["max"]), int(r["n"])) == (lo, hi, n), (r["tier"], r["metric"])
    got = {(r["tier"], r["metric"]) for r in rows}
    want = {(t, m) for t, ms in ranges.items() for m in ms}
    assert got == want
