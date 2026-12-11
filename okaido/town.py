"""Seeded town (O3b): facilities by size, crank-shaped ends, continuous frontage, adjacency rules.

A town is two rows of plots (north and south side of the street) between two masugata (crank) ends.
Counts per tier come from the derived ranges in data/town-tiers.csv (okaido/quotas.py); house counts from
the same rows. Frontage widths: machiya 3 to 3.5 ken (Okaido - Generation, Layers); honjin 11.5 to 12 ken
(Tsumago honjin, Infinite Tokaido#Reference stations).

Unsourced placeholders (no note gives these; revisit when a source exists):
- TIER_WEIGHTS, the mix of town sizes.
- Waki-honjin frontage 6 to 8 ken (the note has only its 75 tsubo area, Maisaka).
- Toiyaba range (1, 2): Oiso has 2; the lower bound is a guess. Small-tier waki-honjin (0, 1): Futagawa and
  Fujikawa have 1 but sit outside the tier derivation.
- Adjacency rules (CRANK_ZONE, honjin spacing, waki-honjin beside a honjin, toiyaba mid-street): the notes
  name the idea ("service X never borders lot type Y") but hold no actual rules.
- The placement bands (honjin in the middle 20 to 80% of a side, toiyaba in the middle third) and the machiya
  frontage applied to hatago and toiyaba.
- Population and house count are drawn independently within a tier.
- Plots are all on the main street, and every house counts as one street plot; side streets and deep lots
  are not modelled, so large towns come out very long.
"""
import random

from okaido.quotas import house_ranges, load_quotas, tier_ranges

TIERS = ("small", "medium", "large")
TIER_WEIGHTS = (0.5, 0.3, 0.2)  # placeholder
FACILITIES = ("honjin", "waki_honjin", "toiyaba", "hatago")
FRONTAGE_KEN = {  # (min, max) in ken, steps of 0.5
    "house": (3.0, 3.5), "hatago": (3.0, 3.5), "toiyaba": (3.0, 3.5),
    "honjin": (11.5, 12.0), "waki_honjin": (6.0, 8.0),
}
CRANK_ZONE = 2  # plots at each end of a side that stay plain houses (placeholder rule)
HONJIN_GAP = 3  # minimum plot distance between two honjin on one side (placeholder rule)
TOIYABA_RANGE = (1, 2)
SMALL_WAKI_RANGE = (0, 1)


def reference_ranges() -> dict[str, dict[str, tuple[int, int]]]:
    """{tier: {metric: (min, max)}} the generator draws from and the tests check against."""
    rows = load_quotas()
    derived, houses = tier_ranges(rows), house_ranges(rows)
    out: dict[str, dict[str, tuple[int, int]]] = {}
    for t in TIERS:
        r = {m: (lo, hi) for m, (lo, hi, _n) in derived[t].items()}
        r.setdefault("waki_honjin", SMALL_WAKI_RANGE)
        r["toiyaba"] = TOIYABA_RANGE
        r["houses"] = houses[t]
        out[t] = r
    return out


def _frontage(rng: random.Random, kind: str) -> float:
    lo, hi = FRONTAGE_KEN[kind]
    return rng.randrange(int(lo * 2), int(hi * 2) + 1) / 2


def generate_town(seed: str | int, tier: str | None = None) -> dict:
    """A town from `seed` (tier drawn from the seed unless given). Same inputs, same output."""
    if tier is not None and tier not in TIERS:
        raise ValueError(f"unknown tier {tier!r}; use one of {TIERS}")
    rng = random.Random(f"okaido-town:{seed}")
    if tier is None:
        tier = rng.choices(TIERS, TIER_WEIGHTS)[0]
    ref = reference_ranges()[tier]
    draw = {m: rng.randint(*ref[m]) for m in ("population", "houses", *FACILITIES)}
    houses = draw["houses"]
    n_side = {"north": (houses + 1) // 2, "south": houses // 2}
    slots = {s: ["house"] * n for s, n in n_side.items()}

    def free(side: str, i: int, lo: int = CRANK_ZONE) -> bool:
        return lo <= i < n_side[side] - CRANK_ZONE and slots[side][i] == "house"

    def pick(cands: list[tuple[str, int]]) -> tuple[str, int]:
        return cands[rng.randrange(len(cands))]

    mid = {s: range(int(n * 0.2), int(n * 0.8) + 1) for s, n in n_side.items()}
    for _ in range(draw["honjin"]):
        cands = [(s, i) for s in slots for i in mid[s] if free(s, i)
                 and all(slots[s][j] != "honjin" for j in range(max(0, i - HONJIN_GAP + 1), min(n_side[s], i + HONJIN_GAP)))]
        s, i = pick(cands)
        slots[s][i] = "honjin"
    honjin = [(s, i) for s in slots for i, k in enumerate(slots[s]) if k == "honjin"]
    for _ in range(draw["waki_honjin"]):
        cands = []
        for s, i in honjin:
            o = "south" if s == "north" else "north"
            cands += [(s, j) for j in (i - 1, i + 1) if free(s, j)]
            cands += [(o, j) for j in (i - 1, i, i + 1) if j < n_side[o] and free(o, j)]
        s, i = pick(cands)
        slots[s][i] = "waki_honjin"
    third = {s: range(n_side[s] // 3, 2 * n_side[s] // 3 + 1) for s in slots}
    for _ in range(draw["toiyaba"]):
        s, i = pick([(s, i) for s in slots for i in third[s] if free(s, i)])
        slots[s][i] = "toiyaba"
    cands = [(s, i) for s in slots for i in range(n_side[s]) if free(s, i)]
    rng.shuffle(cands)
    for s, i in cands[:draw["hatago"]]:
        slots[s][i] = "hatago"

    sides = {}
    for s, kinds in slots.items():
        pos, plots = 0.0, []
        for k in kinds:
            w = _frontage(rng, k)
            plots.append({"kind": k, "start_ken": pos, "frontage_ken": w})
            pos += w
        sides[s] = plots
    cranks = [{"end": e, "kind": "masugata", "jog": rng.choice(("left", "right"))} for e in ("start", "end")]
    return {
        "seed": str(seed), "tier": tier, "population": draw["population"], "houses": houses,
        "counts": {m: draw[m] for m in FACILITIES},
        "cranks": cranks, "sides": sides,
        "street_ken": max(sum(p["frontage_ken"] for p in plots) for plots in sides.values()),
    }
