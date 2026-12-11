"""Seeded road (O3a): station spacing and stretch types from a seed.

Spacing comes from data/road-spacing.csv, the 53 printed stage lengths of the Tokaido (Tenpo-era
Shukuson Taigaicho values as listed on ja.wikipedia). Each generated stage draws one real land stage
length, so spacing stays inside the table's range. Sea and river-boat stages are not generated.

Unit: 1 ri = 36 chou, 1 chou = 60 ken.

Stretch widths (Okaido - Generation, Road layer): 9 m standard, about 4 to 7 m in the mountains.
MOUNTAIN_SHARE is a tuning placeholder, not a sourced figure: no note gives the share of mountain stretches.
"""
import csv
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
PRESETS = {"short": 10, "standard": 20, "full": 53}  # core-loop pick, run structure option C
STRETCH_TYPES = ("flat", "mountain")
WIDTH_M = {"flat": [9, 9], "mountain": [4, 7]}
MOUNTAIN_SHARE = 0.25  # placeholder, unsourced; revisit when a source for stretch types is found
MIN_STATIONS = 2


def load_spacing(path: Path = DATA / "road-spacing.csv") -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["no"] = int(r["no"])
        r["distance_ken"] = int(r["distance_ken"])
    return rows


def _land(rows: list[dict]) -> list[int]:
    return sorted(r["distance_ken"] for r in rows if r["kind"] == "land")


def land_spacing_range() -> tuple[int, int]:
    land = _land(load_spacing())
    return land[0], land[-1]


def generate_road(seed: str | int, stations: int | str) -> dict:
    """A road of `stations` stations (or a preset name) from `seed`. Same inputs, same output."""
    if isinstance(stations, str):
        if stations not in PRESETS:
            raise ValueError(f"unknown preset {stations!r}; use one of {sorted(PRESETS)} or an integer")
        count = PRESETS[stations]
    else:
        count = stations
    if count < MIN_STATIONS:
        raise ValueError(f"a road needs at least {MIN_STATIONS} stations")
    lengths = _land(load_spacing())
    rng = random.Random(f"okaido-road:{seed}")
    out = []
    for i in range(count):
        stretch = "mountain" if rng.random() < MOUNTAIN_SHARE else "flat"
        out.append({
            "index": i + 1,
            "distance_ken": rng.choice(lengths),
            "stretch": stretch,
            "width_m": list(WIDTH_M[stretch]),
        })
    return {"seed": str(seed), "count": count, "stations": out}
