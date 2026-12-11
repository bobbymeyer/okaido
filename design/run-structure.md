# Run structure options (O1b)

Status: options drafted 2026-12-11, waiting on Bobby's pick (Ask Queue, Project Okaido). Nothing here is decided.

What is fixed (spec, Decided): roguelite, procedurally generated; one road between two great cities in the Tōkaidō style; death or failure ends the run and carries something forward; runs are seeded, reproducible and shareable.

Open (spec): stations per run, session length, the goal at the far city, what a run resets or keeps, fixed endpoints or generated city pairs. The meta-progression tree itself is spec section 7 and stays out of this pick; this file only fixes what a run keeps in outline.

Reference point ([[Infinite Tokaido]]): the real Tōkaidō has 53 stations, and the validation set is built on them. Session lengths below are design targets, not measured.

Generator inputs ([[Okaido - Generation]]): the road layer takes station spacing and stretch types (flat, mountain) from a table (O2a); the town layer scales size and facilities by a distribution (O2b). Neither needs a fixed station count, so the count is a parameter of `road.py` (O3a) whichever option is picked.

## Option A: Short fixed run

- Stations: 10 to 12 per run, drawn from the seed. Session: one sitting, about 30 to 45 minutes.
- Cities: the seed names a generated city pair (a "great city" at each end), or Edo and Kyoto reused as flavour names.
- Goal: reach the far city's gate and win one set fight there (a shogunate official or rival rōnin). Winning ends the run.
- Death: the run ends where you fall. Resets stats, money, sword, meals. Keeps a small legacy: the furthest station reached and a few unlocks (outline only; section 7 fills it in).
- Generator: road of 10 to 12 stations. Town size can follow a simple arc (small, large, small) without the 53-station variance.
- Slice: matches it directly.
- Cost: never shows the Tōkaidō's real scale; a Futagawa/Ōiso size spread is seen only a few times per run.

## Option B: Full road, saved at stations

- Stations: all 53, Edo to Kyoto as in the real road. Session: 30 to 60 minutes covers about 5 to 8 stations; the run lasts many sittings, saved on arrival at each station.
- Goal: reach Kyoto and the far-city fight. Fixed endpoints.
- Death: permanent, ends the whole run, which can be several hours in. Resets everything; keeps the legacy as in A.
- Generator: road of 53 stations from the same seed; the full size and facility spread gets used; season or weather could advance along the road.
- Slice: unchanged (one stretch, one town), but balance and content need many more stations before a run feels right.
- Cost: heavy for a roguelite. A loss near the end is costly. Save-and-quit between stations needs a save format from day one.

## Option C: Seeded length with presets (recommended)

- Stations: the seed phrase carries a length. Presets: short (about 10), standard (about 20), full (53). Sessions follow the preset: one sitting for short, two or three for standard, many for full.
- Cities: generated city pair; "Edo to Kyoto, full" is the 53-station preset.
- Goal: as A at the far city, scaled by preset (more guards and a harder set fight on longer roads).
- Death and keeps: as A. Legacy records the preset, so short runs are not a substitute for full ones.
- Generator: `road.py` takes a station count and a seed; the same generator serves every preset, and the shared seed phrase fixes both. Tests check counts across all presets.
- Slice: build the short preset first; it is A.
- Cost: balance work per preset; the unlock list needs a rule for which preset it applies to.

## Recommendation

Option C. Station count is already a free parameter of the generator, a shared seed can carry it, and the first build is A. It leaves the 53-station run for later without committing to it now. Choose A alone to keep the first game to one sitting and defer the length question; choose B only if the full journey is the point of the game.

## What a pick writes

The pick goes into the vault spec's sections 1 to 4 (core loop and run structure, the road), outside Decided. Meta-progression detail waits for section 7.
