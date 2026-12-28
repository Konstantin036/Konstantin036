"""Draws every evaluation drive of the thesis comparison, from thesis_evaluation.csv."""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", hair="#d1d9e0", blue="#0a62c9", bad="#c4320a"),
    "dark": dict(ink="#f0f6fc", soft="#9198a1", hair="#30363d", blue="#58a6ff", bad="#ff8a5c"),
}
KINDS = [("destination_reached", "Arrived"), ("timeout", "Ran out of time"), ("red_light_violation", "Ran a red light"),
         ("collision", "Collided"), ("stall", "Stalled")]


def mark(kind, x, y, c):
    if kind == "destination_reached":
        return f'<circle cx="{x}" cy="{y}" r="13" fill="{c["blue"]}"/>'
    if kind == "timeout":
        return f'<circle cx="{x}" cy="{y}" r="11.5" fill="none" stroke="{c["soft"]}" stroke-width="3"/>'
    if kind == "red_light_violation":
        return f'<path d="M{x} {y-13}v26" stroke="{c["bad"]}" stroke-width="6"/>'
    if kind == "collision":
        return f'<path d="M{x-10} {y-10}l20 20m0 -20l-20 20" stroke="{c["bad"]}" stroke-width="5"/>'
    return f'<path d="M{x-12} {y}h24" stroke="{c["bad"]}" stroke-width="5"/>'


def build(theme, narrow=False):
    c = THEMES[theme]
    with open(os.path.join(HERE, "thesis_evaluation.csv"), encoding="utf-8") as f:
        rows = {r["algorithm"]: r for r in csv.DictReader(f)}
    W, H, x0, dx, y0, dy = (640, 500, 118, 41, 88, 62) if narrow else (1280, 400, 214, 66, 88, 62)
    left, right, small, big = (8, 632, 21, 23) if narrow else (100, 1180, 17, 20)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t"><title id="t">Outcome of every evaluation drive, ten per algorithm</title>'
         f'<style>text{{font:500 {small}px -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;fill:{c["soft"]}}}.k{{fill:{c["ink"]};font-size:{big}px;font-weight:600}}</style>',
         f'<text x="{x0-13}" y="30">Ten evaluation drives each</text><text x="{right}" y="30" text-anchor="end">{"Mean offset" if narrow else "Mean distance from the route"}</text>',
         f'<path d="M{left} 48H{right}" stroke="{c["hair"]}"/>']
    for i, a in enumerate(("sac", "td3", "ddpg", "ppo")):
        r, y = rows[a], y0 + i * dy
        s.append(f'<text x="{left}" y="{y+7}" class="k">{a.upper()}</text>')
        n = 0
        for k, _ in KINDS:
            for _ in range(int(r[k])):
                s.append(mark(k, x0 + n * dx, y, c)); n += 1
        assert n == int(r["n_episodes"])
        s.append(f'<text x="{right}" y="{y+7}" text-anchor="end" class="k">{float(r["mean_lateral_m"]):.2f} m</text>')
    s.append(f'<path d="M{left} 318H{right}" stroke="{c["hair"]}"/>')
    spots = ((22, 358), (22, 408), (330, 358), (330, 408), (22, 458)) if narrow else tuple((x, 358) for x in (113, 300, 520, 740, 930))
    for (k, label), (x, y) in zip(KINDS, spots):
        s.append(mark(k, x, y, c) + f'<text x="{x+26}" y="{y+7}">{label}</text>')
    return "\n".join(s) + "</svg>\n"


if __name__ == "__main__":
    for theme in THEMES:
        for narrow in (False, True):
            name = f"drives-{theme}{'-narrow' if narrow else ''}.svg"
            with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(build(theme, narrow))
