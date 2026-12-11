"""SVG plots (O3c) of generated towns and roads, for checkpoints/ and Bobby's read.

Pure functions from generator output to an SVG string; no randomness here, so same data, same file.
Towns: the street runs left to right, north side above, south below, each plot a rect at its true
frontage (ken); the scale is fitted per town and printed in the caption. Roads: one dot per station,
spacing to scale in ken, stretch type colour-coded.
"""
from pathlib import Path

from okaido.road import generate_road
from okaido.town import generate_town

# (seed, tier): five towns covering all three tiers.
TOWN_SET = [("kawasaki", "small"), ("hodogaya", "small"), ("fujisawa", "medium"), ("hara", "medium"), ("shinagawa", "large")]
ROAD_SET = ("okaido", "standard")

KIND_FILL = {
    "house": "#d8cfbf", "hatago": "#c98f4a", "toiyaba": "#4f7f9a",
    "honjin": "#9c2f2f", "waki_honjin": "#d27a6a",
}
STRETCH_FILL = {"flat": "#6a8f5a", "mountain": "#7a6a55"}
W, MARGIN, PLOT_H, STREET_H = 1600, 40, 30, 20
STYLE = (".t{font:12px sans-serif;fill:#222}.h{font:16px sans-serif;fill:#222}"
         ".street{fill:#efe6cf}.crank{fill:none;stroke:#555;stroke-width:2}"
         ".plot{stroke:#555;stroke-width:.4}")


def _svg(width: int, height: int, body: list[str]) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
            f'<style>{STYLE}</style><rect width="{width}" height="{height}" fill="#fbf8f0"/>' + "".join(body) + "</svg>\n")


def plot_town(town: dict) -> str:
    inner = W - 2 * MARGIN
    scale = inner / max(town["street_ken"], 1)
    top = 70
    y_north, y_street, y_south = top, top + PLOT_H, top + PLOT_H + STREET_H
    c = town["counts"]
    caption = (f'{town["seed"]} · {town["tier"]} · {town["houses"]} houses · pop {town["population"]} · '
               f'honjin {c["honjin"]}, waki-honjin {c["waki_honjin"]}, toiyaba {c["toiyaba"]}, hatago {c["hatago"]} · '
               f'{town["street_ken"]:g} ken long, {scale:.3g} px/ken')
    body = [f'<text class="h" x="{MARGIN}" y="28">{caption}</text>',
            f'<rect class="street" x="{MARGIN}" y="{y_street}" width="{inner}" height="{STREET_H}"/>']
    for side, y in (("north", y_north), ("south", y_south)):
        for p in town["sides"][side]:
            x, w = MARGIN + p["start_ken"] * scale, p["frontage_ken"] * scale
            body.append(f'<rect class="plot {p["kind"]}" x="{x:.2f}" y="{y}" width="{w:.2f}" height="{PLOT_H}" '
                        f'fill="{KIND_FILL[p["kind"]]}"/>')
    for crank, x in zip(town["cranks"], (MARGIN, MARGIN + inner)):
        sign = 1 if crank["jog"] == "left" else -1
        d = (f'M{x} {y_north - 6} V{y_street} h{sign * 12} V{y_south + STREET_H - 14} h{-sign * 12} V{y_south + PLOT_H + 6}')
        body.append(f'<path class="crank" data-end="{crank["end"]}" d="{d}"/>')
    ly = y_south + PLOT_H + 40
    for i, (kind, fill) in enumerate(KIND_FILL.items()):
        lx = MARGIN + i * 150
        body.append(f'<rect x="{lx}" y="{ly}" width="14" height="14" fill="{fill}"/>'
                    f'<text class="t" x="{lx + 20}" y="{ly + 12}">{kind.replace("_", "-")}</text>')
    return _svg(W, ly + 40, body)


def plot_road(road: dict) -> str:
    stations = road["stations"]
    total = sum(s["distance_ken"] for s in stations) or 1
    inner = W - 2 * MARGIN
    scale, y = inner / total, 110
    caption = f'road {road["seed"]} · {road["count"]} stations · {total} ken · {scale:.3g} px/ken'
    body = [f'<text class="h" x="{MARGIN}" y="28">{caption}</text>']
    x = float(MARGIN)
    body.append(f'<rect x="{x - 5:.2f}" y="{y - 5}" width="10" height="10" fill="#222"/>')  # origin city
    for s in stations:
        x0, x = x, x + s["distance_ken"] * scale
        body.append(f'<line x1="{x0:.2f}" y1="{y}" x2="{x:.2f}" y2="{y}" stroke="{STRETCH_FILL[s["stretch"]]}" '
                    f'stroke-width="{max(s["width_m"]) * 1.2:.1f}"/>')
        body.append(f'<circle cx="{x:.2f}" cy="{y}" r="5" fill="#222"/>'
                    f'<text class="t" x="{x:.2f}" y="{y + 30 + 14 * (s["index"] % 2)}" text-anchor="middle">{s["index"]}</text>')
    for i, (kind, fill) in enumerate(STRETCH_FILL.items()):
        lx = MARGIN + i * 150
        body.append(f'<rect x="{lx}" y="190" width="14" height="14" fill="{fill}"/><text class="t" x="{lx + 20}" y="202">{kind}</text>')
    return _svg(W, 230, body)


def checkpoint_files() -> list[str]:
    return [f"town-{i}-{seed}-{tier}.svg" for i, (seed, tier) in enumerate(TOWN_SET, 1)] + [f"road-{ROAD_SET[0]}.svg"]


def write_checkpoints(out: Path) -> list[Path]:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    names = checkpoint_files()
    svgs = [plot_town(generate_town(seed, tier)) for seed, tier in TOWN_SET] + [plot_road(generate_road(*ROAD_SET))]
    paths = []
    for name, svg in zip(names, svgs):
        (out / name).write_text(svg, encoding="utf-8")
        paths.append(out / name)
    return paths


if __name__ == "__main__":
    for p in write_checkpoints(Path(__file__).resolve().parent.parent / "checkpoints"):
        print(p)
