---
type: roadmap
---
# Roadmap

Pre-build. Phases follow the spec's open questions and [[Okaido - Generation]].

## Agent-driven phases (added 2026-12-11)

Runs per [[Workflow/Agent Runner Kit|Agent Runner Kit]]. Launch steps: [[Projects/Okaido/Start Here|Start Here]]. Prompts: [[Projects/Okaido/Bootstrap Prompt|Bootstrap Prompt]]. The sections below stay the plan; this table is what the agents work from. Design choices stay Bobby's: agents draft options with a recommendation and he picks in the [[Ask Queue]]. Nothing in the spec's Decided section changes.

| Id | Phase | Output | Check | Scope |
| --- | --- | --- | --- | --- |
| O0 | Repo | `~/dev/okaido`, local git, Python with uv, `feature_list.json`, `init.sh`, `run.sh`, `standing-prompt.md` | `init.sh --full` passes | v1 |
| O1a | Core loop options | `design/core-loop.md`: 2 or 3 options for town and road, with a recommendation | One Ask Queue row asking Bobby to pick; passes when answered and the pick is written into the spec's sections 1 to 4 | v1 |
| O1b | Run structure options | `design/run-structure.md`: stations per run, session length, the goal at the far city, what a run keeps | Same as O1a | v1 |
| O1c | Combat basics options | `design/combat.md`: draw meter outcomes, sheathing, lethality, sword progression | Same as O1a | v1 |
| O2a | Station rules table | `data/stations.csv` for a baseline year, with sources per row | Every row cites a source in [[Infinite Tokaido]] or [[Okaido - Generation]]; schema test passes | v1 |
| O2b | Town quota table | `data/town-quotas.csv` | Checked against Futagawa, Ōiso, Tsumago and Maisaka; the four comparisons written to `design/quota-check.md` | v1 |
| O3a | Seeded road | `okaido/road.py` making station spacing and stretch types from a seed | Same seed gives the same road (test); spacing inside the table's range | v1 |
| O3b | Seeded town | `okaido/town.py`: facilities by size, crank-shaped ends, continuous frontage, adjacency rules | Generated towns for 100 seeds fall inside the reference range (test) | v1 |
| O3c | Plots | SVG plots of 5 seeded towns and one road, in `checkpoints/` and copied into this folder | Files exist; checkpoint row in the Ask Queue | v1 |
| O4 | Asset kit | Oblique asset library on a kiwari grid | Waits on Printjack's M4 contact sheet and Bobby's read of it | stretch |
| O5 | Vertical slice | Engine, one stretch, one town | Waits on Bobby picking an engine | stretch |

### Dependencies

| Phase | Needs |
| --- | --- |
| O0 | Bobby's yes to make `~/dev/okaido` and start the runner |
| O1a, O1b, O1c | O0 |
| O2a | O0. Baseline year: 1843 by default (Tenpō survey data); Bobby can change it in the Ask Queue |
| O2b | O2a |
| O3a | O2a |
| O3b | O2b, O3a |
| O3c | O3b |
| O4 | O3c; Printjack P5; Bobby |
| O5 | O1a to O1c; Bobby |

### Runner settings

| Setting | Value |
| --- | --- |
| Vault folder | `Okaido` |
| Repo | `~/dev/okaido`, local only. No GitHub repo until Bobby asks. |
| Stack | Python with uv; generators output JSON plus SVG plots (same as Calgen and Node Design) |
| Do-nots | Don't change the spec's Decided section. Don't settle a design question without Bobby's pick. No engine choice. |


## 1. Core design (next)
- Settle the core loop: what happens in a post town and what happens on the road between.
- Settle run structure: stations per run, session length, the goal at the far city, what a run keeps.
- Settle combat basics: draw meter outcomes, sheathing, lethality, sword progression.
- Fill spec sections 1 to 4: pillars, core loop, the road, post towns.

## 2. Generator data
- Pick a baseline year (1820 or 1843) and write a station rules table: town size, facility counts, frontage widths.
- Build a town-level quota table, the main data gap.
- Check the table against Futagawa, Ōiso, Tsumago and Maisaka.

## 3. Generator prototype
- Seeded road: station spacing and stretch types (flat, mountain).
- Seeded town: facilities placed by size, crank-shaped ends, a continuous street frontage.
- Plot and frontage rhythm along the street, using adjacency rules.
- Output plain data a game can read, and check generated towns fall inside the reference range.

## 4. Asset kit
- Oblique-perspective asset library on a kiwari module grid.
- Try Printjack's ukiyo-e sprites as a source.

## 5. Vertical slice
- Choose engine and target platform.
- One road stretch and one post town: walk, one fight with the draw meter, one meibutsu meal as an upgrade.

## 6. Full run
- Several stations in a seeded run, enemy factions placed by stretch and town.
- Meta-progression between runs.
