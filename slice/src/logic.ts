// Pure rules for the slice (spec, Working design: Combat basics B). Numbers are placeholders.
export type Outcome = "clean" | "mediocre" | "botched";
export interface Player { hp: number; maxHp: number; stamina: number; mon: number; bonusTicks: number; staggerTicks: number }
export interface Enemy { hp: number }
export interface Meal { name: string; stat: "stamina"; gain: number; price_mon: number }

/** Meter runs 0..1 back and forth; the middle band is a clean draw. */
export function drawOutcome(m: number): Outcome {
  if (m >= 0.45 && m <= 0.55) return "clean";
  if (m >= 0.2 && m <= 0.8) return "mediocre";
  return "botched";
}

export function newFight(count: number, tierHp: number): { enemies: Enemy[] } {
  const hp = count === 1 ? tierHp : tierHp * 2 + 1; // crowd members are tougher than a lone ambusher
  return { enemies: Array.from({ length: count }, () => ({ hp })) };
}

export function applyDraw(p: Player, e: Enemy, o: Outcome): { player: Player; enemy: Enemy } {
  if (o === "clean") return { player: { ...p, bonusTicks: 3 }, enemy: { hp: e.hp - 4 } };
  if (o === "mediocre") return { player: p, enemy: { hp: e.hp - 2 } };
  return { player: { ...p, staggerTicks: 2 }, enemy: e };
}

export function strike(p: Player, e: Enemy): Enemy {
  return { hp: e.hp - (1 + p.stamina + (p.bonusTicks > 0 ? 1 : 0)) };
}

export function eat(p: Player, m: Meal): Player {
  if (p.mon < m.price_mon) return p;
  return { ...p, mon: p.mon - m.price_mon, [m.stat]: p[m.stat] + m.gain };
}
