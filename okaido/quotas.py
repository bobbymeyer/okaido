"""Read data/town-quotas.csv and derive per-tier facility ranges (O2b).

Tiers are set by house count. Towns used as comparison checks (HOLDOUT) and rows from other roads
stay out of the ranges, so the comparisons in design/quota-check.md are not circular.
"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
TIER_LIMITS = (400, 1000)  # houses: below 400 small, below 1000 medium, otherwise large
HOLDOUT = {"Futagawa", "Oiso", "Tsumago", "Maisaka"}
METRICS = ("population", "houses", "honjin", "waki_honjin", "hatago_min", "hatago_max", "toiyaba")
RANGE_METRICS = ("population", "honjin", "waki_honjin", "hatago")
SURVEY_YEARS = range(1841, 1844)


def load_quotas(path: Path = DATA / "town-quotas.csv") -> list[dict]:
    """Rows as dicts; numeric columns become int, blanks become None."""
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in METRICS + ("year", "station_no"):
            r[k] = int(r[k]) if r[k] != "" else None
    return rows


def tier_of(houses: int) -> str:
    if houses < TIER_LIMITS[0]:
        return "small"
    return "medium" if houses < TIER_LIMITS[1] else "large"


def _in_ranges(r: dict) -> bool:
    return r["road"] == "Tokaido" and r["place"] not in HOLDOUT and r["year"] in SURVEY_YEARS and r["houses"] is not None


def tier_ranges(rows: list[dict]) -> dict[str, dict[str, tuple[int, int, int]]]:
    """{tier: {metric: (min, max, n)}} from Tokaido rows with a 1841-1843 survey year and a house count."""
    out: dict[str, dict[str, list[tuple[int, int]]]] = {}
    for r in rows:
        if not _in_ranges(r):
            continue
        t = out.setdefault(tier_of(r["houses"]), {})
        for m in RANGE_METRICS:
            lo, hi = (r["hatago_min"], r["hatago_max"]) if m == "hatago" else (r[m], r[m])
            if lo is not None:
                t.setdefault(m, []).append((lo, hi))  # one entry per row, so n counts towns
    return {t: {m: (min(a for a, _ in v), max(b for _, b in v), len(v)) for m, v in ms.items()}
            for t, ms in out.items()}


def house_ranges(rows: list[dict]) -> dict[str, tuple[int, int]]:
    """{tier: (min, max)} house counts from the same rows tier_ranges uses."""
    out: dict[str, list[int]] = {}
    for r in rows:
        if _in_ranges(r):
            out.setdefault(tier_of(r["houses"]), []).append(r["houses"])
    return {t: (min(v), max(v)) for t, v in out.items()}
