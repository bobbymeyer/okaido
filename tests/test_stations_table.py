"""Schema test for data/stations.csv (O2a). Every row is one fact with its own source."""
import csv
from pathlib import Path

PATH = Path(__file__).parent.parent / "data" / "stations.csv"
COLUMNS = ["id", "row_type", "place", "road", "year", "metric", "min", "max", "unit", "source", "note"]
ROW_TYPES = {"station", "building", "plot"}
METRICS = {"population", "houses", "honjin", "waki_honjin", "hatago", "toiyaba",
           "distance_to_previous", "frontage", "depth", "area"}
UNITS = {"people", "houses", "count", "chou", "ken", "shaku", "tsubo"}
NOTES = ("Infinite Tokaido", "Okaido - Generation")


def rows():
    with PATH.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == COLUMNS
        return list(reader)


def test_table_has_rows_and_unique_ids():
    r = rows()
    assert len(r) >= 10
    ids = [x["id"] for x in r]
    assert len(ids) == len(set(ids))


def test_every_row_cites_a_note_source():
    for x in rows():
        assert x["source"].startswith(NOTES), x["id"]


def test_fields_are_valid():
    for x in rows():
        assert x["row_type"] in ROW_TYPES, x["id"]
        assert x["metric"] in METRICS, x["id"]
        assert x["unit"] in UNITS, x["id"]
        assert x["place"] and x["road"], x["id"]
        lo = float(x["min"])
        hi = float(x["max"]) if x["max"] else lo
        assert 0 <= lo <= hi, x["id"]
        if x["year"]:
            assert 1600 <= int(x["year"]) <= 1868, x["id"]


def test_baseline_year_1843_present():
    got = {(x["place"], x["metric"]) for x in rows() if x["year"] == "1843"}
    assert ("Futagawa", "population") in got
    assert ("Futagawa", "houses") in got
