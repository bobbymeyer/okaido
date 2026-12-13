// Vertical slice: walk a road stretch, fight with the draw meter, walk the town, eat at a hatago.
// Placeholder art (rectangles) until the asset kit (O4). Data from `uv run python -m okaido.slice_export`.
import Phaser from "phaser";
import { drawOutcome, applyDraw, strike, eat, type Player, type Meal } from "./logic.ts";

interface SliceData {
  seed: string;
  stretch: { stretch: string; length_px: number; max_at_once: number; enemies: { x: number; tier: string }[] };
  town: { length_px: number; doors: { kind: string; x: number; side: string }[] };
  meal: Meal;
}

const H = 360, GROUND = 280;
const player: Player = { hp: 20, maxHp: 20, stamina: 1, mon: 60, bonusTicks: 0, staggerTicks: 0 };

class Level extends Phaser.Scene {
  private data0!: SliceData;
  private me!: Phaser.GameObjects.Rectangle;
  private keys!: Record<string, Phaser.Input.Keyboard.Key>;
  private foes: { r: Phaser.GameObjects.Rectangle; hp: number }[] = [];
  private hud!: Phaser.GameObjects.Text;
  private meter = 0; private dir = 1; private meterBar!: Phaser.GameObjects.Rectangle;
  private sheathed = true;
  constructor(private mode: "road" | "town") { super(mode); }

  preload() { if (this.mode === "road") this.load.json("slice", "slice.json"); }
  create() {
    this.data0 = this.cache.json.get("slice") as SliceData;
    const len = this.mode === "road" ? this.data0.stretch.length_px : this.data0.town.length_px;
    this.cameras.main.setBounds(0, 0, len + 200, H);
    this.add.rectangle(0, GROUND, len + 400, H - GROUND, this.mode === "road" ? 0x5a4a30 : 0x6b5a3e).setOrigin(0);
    this.me = this.add.rectangle(40, GROUND - 16, 16, 32, 0x2a3b8f);
    this.cameras.main.startFollow(this.me, true);
    this.keys = this.input.keyboard!.addKeys("LEFT,RIGHT,SPACE,E,X") as Record<string, Phaser.Input.Keyboard.Key>;
    this.hud = this.add.text(8, 8, "", { fontSize: "12px", color: "#fff" }).setScrollFactor(0);
    this.meterBar = this.add.rectangle(8, 40, 4, 10, 0xffffff).setOrigin(0).setScrollFactor(0);
    this.add.rectangle(8 + 0.45 * 200, 38, 20, 14, 0xc22, 0.5).setOrigin(0).setScrollFactor(0);
    if (this.mode === "road") {
      const s = this.data0.stretch;
      this.foes = s.enemies.map((e) => ({ r: this.add.rectangle(e.x, GROUND - 16, 16, 32, 0x8a2222), hp: 6 }));
      this.add.text(len - 80, GROUND - 60, "→ town", { fontSize: "12px" });
    } else {
      for (const d of this.data0.town.doors) {
        this.add.rectangle(d.x, GROUND - 24, 24, 48, d.kind === "hatago" ? 0xd6a23a : 0x3a2c1a);
        this.add.text(d.x - 16, GROUND - 60, d.kind, { fontSize: "9px" });
      }
    }
  }
  update(_t: number, dtMs: number) {
    const dx = (this.keys.RIGHT!.isDown ? 1 : 0) - (this.keys.LEFT!.isDown ? 1 : 0);
    if (player.staggerTicks <= 0) this.me.x = Math.max(0, this.me.x + dx * 2);
    this.meter += this.dir * dtMs / 900;
    if (this.meter > 1 || this.meter < 0) { this.dir = -this.dir; this.meter = Phaser.Math.Clamp(this.meter, 0, 1); }
    this.meterBar.x = 8 + this.meter * 200;
    if (Phaser.Input.Keyboard.JustDown(this.keys.X!)) { this.sheathed = true; player.bonusTicks = 0; }
    const near = this.foes.filter((f) => Math.abs(f.r.x - this.me.x) < 36);
    if (Phaser.Input.Keyboard.JustDown(this.keys.SPACE!) && near[0]) {
      let target = near[0];
      if (this.sheathed) {
        this.sheathed = false;
        const r = applyDraw(player, { hp: target.hp }, drawOutcome(this.meter));
        Object.assign(player, r.player); target.hp = r.enemy.hp;
      } else {
        target.hp = strike(player, { hp: target.hp }).hp;
        if (player.bonusTicks > 0) player.bonusTicks--;
      }
    }
    if (player.staggerTicks > 0) player.staggerTicks -= dtMs / 500;
    for (const f of this.foes) if (Math.abs(f.r.x - this.me.x) < 20) player.hp -= dtMs / 2000;
    this.foes = this.foes.filter((f) => (f.hp > 0 ? true : (f.r.destroy(), false)));
    if (player.hp <= 0) { player.hp = 20; this.scene.start("road"); } // death ends the run (slice: restart)
    if (this.mode === "road" && this.me.x > this.data0.stretch.length_px) this.scene.start("town");
    if (this.mode === "town" && Phaser.Input.Keyboard.JustDown(this.keys.E!)) {
      const d = this.data0.town.doors.find((d) => d.kind === "hatago" && Math.abs(d.x - this.me.x) < 30);
      if (d) Object.assign(player, eat(player, this.data0.meal));
    }
    this.hud.setText(`hp ${Math.ceil(player.hp)}/${player.maxHp}  stamina ${player.stamina}  mon ${player.mon}  ${this.sheathed ? "sheathed" : "drawn"}\n` +
      `${this.mode}: ←→ walk, SPACE draw/strike, X sheathe, E eat at a hatago door`);
  }
}

new Phaser.Game({ type: Phaser.AUTO, width: 640, height: H, parent: "game", backgroundColor: "#2a2118", scene: [new Level("road"), new Level("town")] });
