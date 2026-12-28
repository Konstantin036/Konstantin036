"""Schematic of the hardware-in-the-loop setup used in the dus-lab exercises.
The upper wire carries a continuous voltage, the lower one the output that the
microcontroller holds between two control steps. The waveforms are illustrative."""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", hair="#d1d9e0", blue="#0a62c9"),
    "dark": dict(ink="#f0f6fc", soft="#9198a1", hair="#30363d", blue="#58a6ff"),
}
PERIOD, STEPS, AMP = 120, 12, 17      # one waveform period [px], samples in it, amplitude [px]


def wave(x0, x1, y, held):
    f = lambda x: y - AMP * math.sin(2 * math.pi * x / PERIOD)
    if not held:
        return "M" + "L".join(f"{x} {f(x):.1f}" for x in range(x0 - PERIOD, x1 + PERIOD + 1, 5))
    w = PERIOD // STEPS
    d, x = f"M{x0 - PERIOD} {f(x0 - PERIOD):.1f}", x0 - PERIOD
    while x < x1 + PERIOD:
        d += f"V{f(x):.1f}h{w}"
        x += w
    return d


def build(theme, narrow=False):
    c = THEMES[theme]
    if narrow:
        W, H, size, big = 640, 640, 21, 25
        boxes = ((10, 10, 620, 170), (10, 460, 620, 170))
        wires = ((60, 580, 262, False, -1), (60, 580, 372, True, 1))
        labels = ((60, 226, "Output voltage and reference, up"), (60, 426, "Duty cycle, down"))
    else:
        W, H, size, big = 1280, 270, 17, 21
        boxes = ((100, 24, 350, 222), (830, 24, 350, 222))
        wires = ((470, 810, 92, False, -1), (470, 810, 202, True, 1))
        labels = ((470, 54, "Output voltage and reference"), (470, 164, "Duty cycle"))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">'
         '<title id="t">Microcontroller and real-time simulator connected in a closed loop</title><style>'
         f'text{{font:500 {size}px -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;fill:{c["soft"]}}}'
         f'.k{{fill:{c["ink"]};font-size:{big}px;font-weight:600}}'
         f'@media (prefers-reduced-motion:no-preference){{.m-1{{animation:l 3s linear infinite}}.m1{{animation:r 3s linear infinite}}}}'
         f'@keyframes l{{to{{transform:translateX(-{PERIOD}px)}}}}@keyframes r{{to{{transform:translateX({PERIOD}px)}}}}</style>']
    text = (("TI F28379D microcontroller", "A/D converter", "PID controller in C", "D/A converter"),
            ("Typhoon HIL404 simulator", "DC/DC converter,", "simulated in real time.", "Five topologies, one program"))
    for (x, y, w, h), lines in zip(boxes, text):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="{c["soft"]}" stroke-width="1.5"/>')
        gap = 33 if narrow else 40
        top = y + 42
        s.append(f'<text x="{x+24}" y="{top}" class="k">{lines[0]}</text>')
        s += [f'<text x="{x+24}" y="{top + 8 + gap*(i+1) - (6 if narrow else 0)}">{t}</text>' for i, t in enumerate(lines[1:])]
    for i, (x0, x1, y, held, way) in enumerate(wires):
        s.append(f'<clipPath id="c{i}"><rect x="{x0+(22 if way < 0 else 0)}" y="{y-30}" width="{x1-x0-22}" height="60"/></clipPath>')
        tip = f'M{x0+12} {y-7}l-10 7l10 7' if way < 0 else f'M{x1-12} {y-7}l10 7l-10 7'
        s.append(f'<g clip-path="url(#c{i})"><path class="m{way}" d="{wave(x0, x1, y, held)}" fill="none" stroke="{c["blue"]}" stroke-width="2.5" stroke-linejoin="round"/></g>'
                 f'<path d="{tip}" fill="none" stroke="{c["ink"]}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    s += [f'<text x="{x}" y="{y}">{t}</text>' for x, y, t in labels]
    return "\n".join(s) + "</svg>\n"


if __name__ == "__main__":
    for theme in THEMES:
        for narrow in (False, True):
            name = f"loop-{theme}{'-narrow' if narrow else ''}.svg"
            with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(build(theme, narrow))
