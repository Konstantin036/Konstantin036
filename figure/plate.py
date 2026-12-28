"""Draws the run from pendulum.py as one SVG per theme: time runs left to right,
one stroke every DT seconds. Animated with CSS only, so it plays inside a README image;
with reduced motion the finished plate is shown and nothing moves."""
import os
import numpy as np
from pendulum import simulate, T, T_END, PUSHES, F_MAX

# size, time axis, pivot line, pole length, force baseline and half height [px], stroke interval [s], text size
WIDE = dict(W=1280, HT=500, X0=100, X1=1188, PIVOT=180, LEN=122, FB=398, FH=46, DT=0.02, TXT=15)
NARROW = dict(W=640, HT=520, X0=44, X1=622, PIVOT=190, LEN=104, FB=404, FH=44, DT=0.04, TXT=21)

THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", hair="#d1d9e0", swing="#0a62c9", hold="#1f2328", push="#c4320a", bob="#ffffff"),
    "dark": dict(ink="#f0f6fc", soft="#9198a1", hair="#30363d", swing="#58a6ff", hold="#e6edf3", push="#ff8a5c", bob="#0d1117"),
}


def build(theme, narrow=False):
    c = THEMES[theme]
    W, HT, X0, X1, PIVOT, LEN, FB, FH, DT, TXT = (NARROW if narrow else WIDE).values()

    def X(t):
        return X0 + (X1 - X0) * t / T_END

    o, _, caught = simulate()
    catches = [o[i, 0] for i in range(1, len(o)) if o[i, 5] and not o[i - 1, 5]]
    step = int(round(DT / T))
    th = np.unwrap(o[:, 2])
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {HT}" role="img" aria-labelledby="t d">',
           '<title id="t">An inverted pendulum swung up, balanced and pushed</title>',
           f'<desc id="d">Simulated cart-pole. Each stroke is the pole, drawn every {DT*1000:.0f} ms from left to right. '
           f'It swings with growing amplitude, is caught upright at {caught:.1f} s, is pushed at {PUSHES[0][0]:.1f} s and recovers, '
           f'is pushed harder at {PUSHES[1][0]:.1f} s, falls, and swings up again by {catches[-1]:.1f} s. '
           'Bars underneath show the control force.</desc>',
           '<style>',
           f'text{{font:500 {TXT}px -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;'
           f'fill:{c["soft"]}}}.k{{fill:{c["ink"]}}}',
           f'.a{{stroke:{c["swing"]}}}.b{{stroke:{c["hold"]}}}.p{{stroke-width:{1.6 if narrow else 1.15};stroke-linecap:round}}.u{{stroke-width:{2 if narrow else 1.5}}}',
           '.p,.u{opacity:.62}.now{opacity:0}']
    sw = 100 * 1.1 / T_END          # width of the blank gap ahead of the pen, % of the loop
    out.append('@media (prefers-reduced-motion:no-preference){'
               f'.p,.u{{animation:e {T_END}s linear infinite both}}'
               f'@keyframes e{{0%{{opacity:1}}7%{{opacity:.62}}{100-sw:.1f}%{{opacity:.62}}{100-sw/3:.1f}%,99.9%{{opacity:0}}100%{{opacity:1}}}}'
               f'.now{{opacity:1;animation:x {T_END}s linear infinite}}.rod{{animation:r {T_END}s linear infinite}}'
               f'@keyframes x{{from{{transform:translateX({X0}px)}}to{{transform:translateX({X1}px)}}}}@keyframes r{{')
    out.append(''.join(f'{100*o[i,0]/T_END:.4g}%{{transform:rotate({np.degrees(th[i]):.1f}deg)}}' for i in range(0, len(o), step)))
    out.append('}}</style>')
    # reference: upright height, force zero and limits
    out.append(f'<g stroke="{c["hair"]}"><path d="M{X0} {PIVOT}H{X1}M{X0} {FB}H{X1}"/>'
               f'<path d="M{X0} {FB-FH}H{X1}M{X0} {FB+FH}H{X1}" stroke-dasharray="2 5"/></g>')
    rods, bars = [], []
    for i in range(0, len(o) - 1, step):
        t, _, a, _, F, mode = o[i]
        k = 'b' if mode else 'a'
        x, dx, dy = X(t), LEN * np.sin(a), -LEN * np.cos(a)
        d = f'style="animation-delay:{t-T_END:.2f}s"'
        rods.append(f'<path class="p {k}" {d} d="M{x:.1f} {PIVOT}l{dx:.1f} {dy:.1f}"/>')
        Fm = o[i:i + step, 4].mean()
        if abs(Fm) > 0.02:
            bars.append(f'<path class="u {k}" {d} d="M{x:.1f} {FB}v{-Fm/F_MAX*FH:.1f}"/>')
    out += ['<g fill="none">', *rods, *bars, '</g>']
    y = PIVOT - LEN - 24
    names = ("Pushed", "Harder") if narrow else ("Pushed", "Pushed harder, falls")
    lead = 24 if narrow else 40
    for (start, _, _), name in zip(PUSHES, names):
        px = X(start) - lead
        out.append(f'<path d="M{px:.0f} {y+12}h{lead-8}m-7 -5l7 5l-7 5" fill="none" stroke="{c["push"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
                   f'<text x="{px:.0f}" y="{y}" class="k">{name}</text>')
    out.append(f'<text x="{X0}" y="{y}" class="k">Swing-up</text>')
    for i, t in enumerate(catches):
        out.append(f'<text x="{X(t)-(40 if narrow else 0):.0f}" y="{y}" class="k">{"Caught again" if i and not narrow else "Caught"}</text>')
    if narrow:
        out.append(f'<text x="{X0}" y="{FB-FH-10}">Force, limited to \u00b1{F_MAX:.0f} N</text>')
    else:
        out.append(f'<text x="{X0-14}" y="{FB+5}" text-anchor="end">Force</text><text x="{X1+12}" y="{FB-FH+5}">+{F_MAX:.0f} N</text>'
                   f'<text x="{X1+12}" y="{FB+FH+5}">\u2212{F_MAX:.0f} N</text>')
    out.append(''.join(f'<text x="{X(s):.0f}" y="{HT-12}" text-anchor="{"end" if narrow and s == T_END else "middle"}">{s} s</text>'
                       for s in range(0, int(T_END) + 1, 2)))
    out.append(f'<g transform="translate(0 {PIVOT})"><g class="now"><g class="rod"><path d="M0 0V{-LEN}" stroke="{c["ink"]}" stroke-width="4" stroke-linecap="round"/>'
               f'<circle cy="{-LEN}" r="8" fill="{c["ink"]}"/></g><circle r="5" fill="{c["bob"]}" stroke="{c["ink"]}" stroke-width="3"/></g></g></svg>')
    return '\n'.join(out)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for theme in THEMES:
        for narrow in (False, True):
            name = f"pendulum-{theme}{'-narrow' if narrow else ''}.svg"
            with open(os.path.join(here, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(build(theme, narrow))
