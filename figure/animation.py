"""Draws field.webp: the pendulums of field.py, one per pixel, with the name as the controlled region.

0.0 s  all pendulums start at rest from a smooth pattern; those in the letters have the controller
4.0 s  a push crosses the picture from the left; the controlled pendulums fall and come back up
7.6 s  a cross-fade back to the first frame, so that the picture can loop

The file starts at 3.2 s, when the name is upright, so that a slow connection shows it at once.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from field import Field, colour, pattern

HERE = Path(__file__).parent
FPS, T_END, FADE, T_FIRST = 20, 7.6, 0.9, 3.2
PUSH, SPEED, WIDTH, FORCE = 4.0, 0.8, 0.14, 8.0      # start [s], picture widths per second, [s], [N]


def draw(name, out, still, size):
    mask = np.array(Image.open(HERE / name).convert('L').resize(size, Image.LANCZOS)) > 127
    h, w = mask.shape
    late = np.broadcast_to((np.arange(w) + .5) / w / SPEED, (h, w))
    f, frames = Field(pattern(w, h), mask), []
    for i in range(round(T_END * 100) + 1):
        t = i / 100
        if i % (100 // FPS) == 0:
            frames.append(colour(f.th))
        if i in (300, 390, 500, 600, 700, 760):
            print(name, t, 's, balanced in the letters:', round(float((np.abs(np.cos(f.th[mask]) - 1) < .02).mean()), 3), flush=True)
        since = (t - PUSH - late) * 100       # controller periods since the push arrived; it covers part of the first and last
        f.period((FORCE * np.clip(np.minimum(since + 1, WIDTH * 100 - since), 0, 1)).astype(np.float32))
    n = round(FADE * FPS)
    end, first = frames[-1].astype(float), frames[0].astype(float)
    frames += [(end + (first - end) * (3*a*a - 2*a**3)).astype(np.uint8) for a in np.arange(1, n) / n]
    images = [Image.fromarray(x) for x in frames]
    images[round(3.9 * FPS)].save(HERE / still, quality=88, method=6)
    k = round(T_FIRST * FPS)
    images = images[k:] + images[:k]
    images[0].save(HERE / out, save_all=True, append_images=images[1:], duration=1000 // FPS, loop=0, quality=48, method=4)


if __name__ == '__main__':
    draw('name-narrow.png', 'field-narrow.webp', 'field-still-narrow.webp', (440, 367))
    if 'narrow' not in sys.argv:
        draw('name.png', 'field.webp', 'field-still.webp', (900, 378))
