# Combat basics options (O1c)

Status: options drafted 2026-12-11, waiting on Bobby's pick (Ask Queue, Project Okaido). Nothing here is decided.

What is fixed (spec, Decided): River City Ransom feel with swordplay instead of brawling; the iaijutsu draw is a timing minigame in the style of the 8-bit golf swing meter (press once to start the meter, press again in the right zone); once the sword is drawn, play shifts to the side-scrolling brawler; money buys food and items that raise stats; eating the local specialty (meibutsu) is a candidate upgrade.

Open (spec): what a clean, mediocre and botched draw each do (opening strike, damage bonus, exposure); whether the sword can be drawn at will and re-sheathed, or is forced in towns, and whether the meter matters more against a lone ambusher than in a crowd; lethality (a few hits that kill both sides, or RPG health bars); whether the sword upgrades or progression lives in the body and the meals.

Generator link ([[Okaido - Generation]]): none of these change road or town geometry. They set what the encounter layer needs (O5 onward): how many enemies a stretch or town places, whether a town is a no-draw zone, and what shop stock the facility table feeds. Enemy factions by stretch and town are a later phase; this pick only fixes the player's side.

Interactions with the other picks: Option C of the core loop (turf and gates) pairs best with sheathing rules that vary by place; lethality sets how long a run's fights can be, which matters for the short and standard run presets.

## Option A: Duel-first, lethal

- Draw meter: three outcomes. Clean: the draw is itself an attack and usually ends a lone fight in one cut. Mediocre: a normal hit, then brawl. Botched: the draw misses and you are exposed for a moment (one free enemy hit).
- Sheathing: the sword is drawn at will and re-sheathed at will; re-sheathing re-arms the meter. In towns, drawing is allowed but draws guards. Against a crowd the meter is a one-time opener; after it you brawl.
- Lethality: blades kill both sides in two or three hits. Health is a short pip row, not a bar; food adds pips and recovery, not big numbers.
- Sword progression: the sword is one blade that is polished, repaired and swapped; progression is mostly the body and the meals (stats), plus a few named blades as finds.
- Generator and slice: fights are short, so a stretch can place many small encounters; enemy counts stay low. Easiest to build and test first.
- Cost: less River City Ransom grind (fewer stat-driven fights); risk of feeling punishing without tuning.

## Option B: River City Ransom depth (recommended)

- Draw meter: three outcomes with different weight. Clean: free opening strike plus a damage bonus for a few seconds. Mediocre: a normal opening hit. Botched: no opener and a short stagger. None of them ends a fight alone in a crowd; against a lone ambusher a clean draw can end it.
- Sheathing: drawn at will and re-sheathed at will. Re-sheathing after a lull re-arms the meter, so the player can reset a fight by backing off. Towns apply a soft rule: drawing in the street costs reputation or draws shogunate attention, but is not blocked.
- Lethality: RPG health bars on both sides, as in River City Ransom. Enemies have tiers (yakuza tough, country bandit, shogunate retainer) with different bars. The player dies at zero; the run ends there.
- Sword progression: split. The blade upgrades at a smith (sharpness, durability, a few named blades), and the body grows from meibutsu and food stats. Stats and the sword feed different numbers (damage, reach and draw window versus health, speed and guard).
- Generator and slice: fights last longer, so encounters per stretch are fewer but larger; shop stock (food, a smith) comes from the facility table. The slice's one fight and one meibutsu meal cover it directly.
- Cost: the most numbers to balance; needs a smith facility in the town table (check against O2a's list).

## Option C: Posture and reading

- Draw meter: the meter has a window that depends on the enemy: a lone ambusher shows a wide zone, a crowd a narrow one. Clean: opening strike and the enemy's guard breaks. Mediocre: normal hit. Botched: the draw is parried, and you are open.
- Sheathing: the sword is forced sheathed in towns (a draw is a crime), free on the road. Sheathing is a stance: sheathed, you walk; the meter is the only way to start a fight on your terms.
- Lethality: mixed. Common enemies fall in a few hits either way; named rivals and shogunate retainers have health bars. A posture or guard bar replaces defence stats.
- Sword progression: the sword is mostly fixed; progression is body, meals and a handful of kata or draw styles unlocked between runs (links to spec section 7).
- Generator and slice: place-dependent rules (sheathed zones in towns) become tags on town output; a lone ambusher versus a crowd is an encounter-layer parameter. Two bar types double the combat code.
- Cost: more design and code than A or B; the strongest iaijutsu identity, but the least like River City Ransom.

## Recommendation

Option B. It is closest to the decided River City Ransom frame (stats from food, health bars, brawl after the draw), keeps the draw meter as an opener rather than a fight-ender, and lets a lone ambusher still reward a clean draw. The soft town rule keeps shops and street fights possible. Choose A to build and test the first fight sooner; choose C only if the iaijutsu duel is the identity of the game.

## What a pick writes

The pick goes into the vault spec's sections 1 to 4 (the combat rules in the core loop section), outside Decided. Sword upgrades and unlocks between runs wait for sections 6 and 7.
