import test from "node:test";
import assert from "node:assert/strict";
import { drawOutcome, newFight, applyDraw, strike, eat, type Player } from "./logic.ts";

test("draw meter: clean, mediocre, botched by meter position", () => {
  assert.equal(drawOutcome(0.5), "clean");
  assert.equal(drawOutcome(0.4), "mediocre");
  assert.equal(drawOutcome(0.05), "botched");
  assert.equal(drawOutcome(0.95), "botched");
});

test("clean draw: free opening strike and a damage bonus; botched: stagger, no opener", () => {
  const p = (): Player => ({ hp: 10, maxHp: 10, stamina: 1, mon: 50, bonusTicks: 0, staggerTicks: 0 });
  const e = { hp: 10 };
  const clean = applyDraw(p(), e, "clean");
  assert.equal(clean.enemy.hp, 10 - 4);
  assert.ok(clean.player.bonusTicks > 0);
  const mid = applyDraw(p(), e, "mediocre");
  assert.equal(mid.enemy.hp, 10 - 2);
  const bad = applyDraw(p(), e, "botched");
  assert.equal(bad.enemy.hp, 10);
  assert.ok(bad.player.staggerTicks > 0);
});

test("a clean draw can end a lone ambusher but not a crowd", () => {
  const f = newFight(1, 4);
  const lone = applyDraw({ hp: 10, maxHp: 10, stamina: 1, mon: 0, bonusTicks: 0, staggerTicks: 0 }, f.enemies[0]!, "clean");
  assert.ok(lone.enemy.hp <= 0);
  const crowd = newFight(3, 4);
  assert.ok(crowd.enemies.every((e) => e.hp > 4));
});

test("strike uses stamina as damage and the bonus", () => {
  const p: Player = { hp: 10, maxHp: 10, stamina: 2, mon: 0, bonusTicks: 3, staggerTicks: 0 };
  assert.equal(strike(p, { hp: 20 }).hp, 20 - (1 + 2 + 1));
});

test("eating costs money, raises stamina, refuses when poor", () => {
  const p: Player = { hp: 10, maxHp: 10, stamina: 1, mon: 30, bonusTicks: 0, staggerTicks: 0 };
  const ok = eat(p, { name: "m", stat: "stamina", gain: 1, price_mon: 24 });
  assert.equal(ok.stamina, 2); assert.equal(ok.mon, 6);
  assert.equal(eat(ok, { name: "m", stat: "stamina", gain: 1, price_mon: 24 }), ok);
});
