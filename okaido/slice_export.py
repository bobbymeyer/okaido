"""Slice data (O5): one road stretch and one post town as plain JSON for the Phaser slice.

`uv run python -m okaido.slice_export [seed]` writes slice/public/slice.json.

Placeholders (unsourced; revisit with the spec's section 6): pixel scale, enemy counts, the meal.
Mountain stretches are narrower with fewer enemies at once (spec, Working design: Core loop B).
"""
import json
import random
import sys
from pathlib import Path

from okaido.road import generate_road
from okaido.town import generate_town

PX_PER_KEN = 24  # placeholder scale
STRETCH_PX_PER_CHOU = 4  # placeholder: 1 chou = 60 ken
MAX_AT_ONCE = {"flat": 3, "mountain": 2}  # placeholder
ENEMY_TIERS = ("yakuza", "country_bandit", "shogunate_retainer")  # spec: Combat basics B
MEAL = {"name": "tea and mochi", "stat": "stamina", "gain": 1, "price_mon": 24}  # placeholder, no sourced meibutsu list
DOOR_KINDS = ("hatago", "honjin", "waki_honjin", "toiyaba")


def slice_data(seed: str | int) -> dict:
    """Stretch 1 of a short road, and a small town. Same seed, same output."""
    rng = random.Random(f"slice:{seed}")
    road = generate_road(seed, "short")
    st = road["stations"][rng.randrange(len(road["stations"]))]
    n = rng.randint(4, 6) if st["stretch"] == "flat" else rng.randint(3, 4)
    length = max(1200, st["distance_ken"] // 60 * STRETCH_PX_PER_CHOU)
    enemies = [{"x": 400 + i * (length - 600) // n, "tier": rng.choice(ENEMY_TIERS[:2])} for i in range(n)]
    town = generate_town(seed, "small")
    doors = [
        {"kind": p["kind"], "x": round((p["start_ken"] + p["frontage_ken"] / 2) * PX_PER_KEN), "side": side}
        for side, plots in sorted(town["sides"].items())
        for p in plots if p["kind"] in DOOR_KINDS
    ]
    doors.sort(key=lambda d: (d["x"], d["side"]))
    town_len = round(max(p["start_ken"] + p["frontage_ken"] for ps in town["sides"].values() for p in ps) * PX_PER_KEN)
    return {
        "seed": str(seed),
        "stretch": {"stretch": st["stretch"], "width_m": st["width_m"], "length_px": length,
                    "max_at_once": MAX_AT_ONCE[st["stretch"]], "enemies": enemies},
        "town": {"tier": town["tier"], "length_px": town_len, "doors": doors, "cranks": town["cranks"]},
        "meal": MEAL,
    }


def main(argv: list[str]) -> None:
    out = Path(__file__).resolve().parent.parent / "slice" / "public" / "slice.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(slice_data(argv[1] if len(argv) > 1 else "okaido"), indent=1, sort_keys=True) + "\n")
    print(out)


if __name__ == "__main__":
    main(sys.argv)
