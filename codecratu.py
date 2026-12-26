"""The old boat waits by the river. by codecratu"""
# © 2026 @codecratu. Free to run and learn from. Please do not repost.
import os
import sys
import time
import numpy as np

COLS, ROWS, FPS, SECONDS = 180, 98, 30, 15
TURN, STAY = 2 * np.pi / SECONDS, SECONDS / 3
RAMP = np.array(list(" .:-=+*oahkbdO0QB@"))
rng = np.random.default_rng(21)
X, Y = np.meshgrid(np.arange(COLS) * 6.0, np.arange(ROWS) * 10.0)
DICE = rng.random((ROWS, COLS))
WATER = 480

# every row is a season: summer, autumn, winter (dark, middle, light)
LEAVES = [[(8, 34, 16), (62, 128, 30), (222, 240, 96)],
          [(66, 16, 10), (222, 84, 20), (255, 206, 84)],
          [(40, 36, 44), (90, 84, 96), (190, 196, 215)]]
FIELD = [[(12, 44, 20), (72, 138, 34), (206, 232, 92)],
         [(66, 40, 14), (184, 128, 34), (252, 214, 100)],
         [(96, 112, 158), (178, 194, 228), (248, 250, 255)]]
WOODS = [[(14, 62, 58), (48, 118, 100), (190, 232, 205)],
         [(78, 46, 34), (170, 98, 52), (255, 218, 150)],
         [(44, 54, 88), (98, 112, 156), (196, 206, 232)]]
RIVER = [[(6, 58, 84), (22, 122, 146), (150, 226, 226)],
         [(18, 48, 74), (44, 104, 130), (250, 206, 140)],
         [(28, 40, 74), (74, 92, 136), (186, 200, 230)]]


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def season(t):
    k, m = int(t // STAY) % 3, smooth((t % STAY - 3.3) / 1.7)
    w = np.zeros(3)
    w[k], w[(k + 1) % 3] = 1 - m, m
    return w


def tone(w, table, v):
    # 0 is the darkest paint of the season, 1 the lightest
    a = np.tensordot(w, np.array(table, float), 1)
    v = np.clip(v, 0, 1) * 2
    return np.dstack([np.interp(v, (0, 1, 2), c) for c in a.T])


def cloth(size, wide=1.7):
    # soft noise that wraps around
    fy, fx = np.fft.fftfreq(ROWS)[:, None], np.fft.fftfreq(COLS)
    n = np.fft.fft2(rng.normal(size=X.shape))
    f = np.hypot(fy, fx * wide) * size
    n = np.fft.ifft2(n * np.exp(-f * f))
    n = (n.real - n.real.mean()) / n.real.std()
    return np.clip(0.5 + n / 5, 0, 1)


BIG, MID, FINE = cloth(15), cloth(6), cloth(2.6)
REEDS = cloth(3, 0.25)

# 1. the old tree on the left reaches over the water
WOOD = np.zeros(X.shape, bool)


def limb(points, thick, twigs):
    p = np.array(points, float)
    for s in np.linspace(0, 1, 170):
        a = p[:-1] + (p[1:] - p[:-1]) * s
        while len(a) > 1:
            a = a[:-1] + (a[1:] - a[:-1]) * s
        r = thick * (1 - 0.8 * s) + 3
        WOOD[np.hypot(X - a[0, 0], Y - a[0, 1]) < r] = True
        if twigs and s > 0.2 and rng.random() < 0.2:
            ex, ey = a[0] + rng.uniform((-60, -150), (130, 90))
            mid = (a[0] + (ex, ey)) / 2 + rng.uniform(-22, 22, 2)
            limb([a[0], mid, (ex, ey)], 6, False)


limb([(70, 900), (190, 640), (60, 360), (190, 120)], 66, False)
limb([(120, 430), (240, 170), (520, 150), (800, 250)], 34, True)
limb([(130, 300), (240, 60), (460, 10), (720, 60)], 26, True)
limb([(100, 420), (60, 250), (20, 170), (-40, 120)], 26, True)

# 2. leaves hang in heavy clumps, the sun shines through the edges
ROOF = 300 + 60 * np.sin(X / 95) + 34 * np.sin(X / 37 + 1) - X * 0.09
THICK = (ROOF - Y) / 190 + (BIG - 0.5) * 2.6 + (MID - 0.5) * 1.1
CROWN = THICK + (DICE - 0.5) * 0.5 > 0.12
CROWN &= (Y < 320) | (X < 215) | ((X > 660) & (Y < 420))
SUN = np.hypot(X - 800, Y - 90)
GLEAM = 0.42 + 1.5 * (MID - np.roll(MID, (-2, 2), (0, 1)))
GLEAM += 1.5 * (FINE - 0.5) + 0.5 * np.exp(-SUN / 330) - 0.16 * THICK
GLEAM += 0.3 * (DICE - 0.5)

BANK = 775 + 40 * np.sin(X / 250 + 2.2) + 16 * np.sin(X / 63)
DROP = rng.random((210, 5))


def put(ink, where, colour):
    ink[where] = np.broadcast_to(colour, ink.shape)[where]


def boat(ink, w, t):
    # an old wooden boat, it rocks a little
    tilt = 0.035 * np.sin(TURN * 3 * t)
    x, y = X - 720, Y - 662 - 5 * np.sin(TURN * 4 * t)
    y = y - x * tilt
    u = np.clip(1 - (x / 190) ** 2, 0, 1)
    rim, keel = -34 + 26 * u, 6 + 48 * np.sqrt(u)
    inside = np.abs(x) < 190
    hull = inside & (y > rim) & (y < keel)
    grain = 0.75 + 0.35 * (((y - rim) // 13) % 2) + 0.2 * (FINE - 0.5)
    put(ink, hull, grain[..., None] * (142, 84, 48))
    put(ink, inside & (np.abs(y - rim) < 7), (222, 160, 98))
    put(ink, inside & (np.abs(y - keel - 6) < 6), (10, 24, 34))
    for seat in (-80, 60):
        put(ink, (np.abs(x - seat) < 24) & (np.abs(y - rim + 8) < 8),
            (196, 134, 80))
    snow = inside & (np.abs(y - rim + 8) < 9) & (DICE < w[2] * 1.4 - 0.3)
    put(ink, snow, (240, 246, 255))


def draw(t):
    w = season(t)

    # 3. the far side of the river stands in the mist
    trees = 300 - 70 * BIG[40] - 46 * np.abs(np.sin(X / 34 + BIG * 5))
    haze = 1.0 - 0.20 * MID - np.clip((Y - 120) / 1200, 0, 1)
    ink = tone(w, WOODS, haze)
    deep = 0.16 + 0.5 * REEDS + 0.45 * smooth((Y - 370) / 120)
    put(ink, Y > trees, tone(w, WOODS, deep))
    pale = tone(w, WOODS, X * 0 + 1)
    ink += np.exp(-SUN / 210)[..., None] * pale * 0.6

    # 4. the river: a mirror, slow ripples and glitter
    far = np.clip(Y - WATER, 0, None)
    wave = 1.6 * np.sin(far / 9 + TURN * 6 * t) * (1 + far / 120)
    row = np.clip((WATER - far * 1.15) // 10, 0, ROWS - 1).astype(int)
    col = np.clip(X // 6 + wave, 0, COLS - 1).astype(int)
    slide = np.roll(FINE, int(COLS * t / SECONDS), 1)
    flow = 0.30 + 0.9 * (slide - 0.5) + 0.25 * np.exp(-far / 50)
    river = tone(w, RIVER, flow) * 0.68 + ink[row, col] * 0.32
    put(ink, Y >= WATER, river)
    path = np.exp(-((X - 800 + far * 0.7) / (70 + far * 0.5)) ** 2)
    blink = np.sin(TURN * np.round(12 + DICE * 14) * t + DICE * 90)
    spark = (Y > WATER) * (blink > 1.2 - 0.62 * path - 0.33 * slide)
    spark = spark * (1 - 0.6 * w[2])
    ink += spark[..., None] * (190, 185, 150)
    fog = np.exp(-((Y - WATER) / 42) ** 2) * 0.55
    ink += (pale - ink) * fog[..., None]
    boat(ink, w, t)

    # 5. the grass with spots of sunlight, later leaves, later snow
    wind = np.sin(X / 80 - TURN * 4 * t)
    blade = 13 * REEDS + 9 * np.abs(np.sin(X * 0.8 + wind))
    spot = np.roll(MID, int(np.round(1.5 * np.sin(TURN * 2 * t))), 1)
    sunny = smooth((spot + 0.5 * BIG - 0.72) / 0.16)
    lawn = 0.20 + 0.48 * sunny + 0.6 * (REEDS - 0.5)
    lawn += 0.3 * (DICE - 0.5)
    lawn += 0.35 * np.exp(-np.abs(Y - BANK) / 16) + 0.25 * w[2]
    land = Y > BANK - blade
    put(ink, land, tone(w, FIELD, lawn))
    litter = land & (DICE < 0.15 * w[1])
    put(ink, litter, tone(w, LEAVES, 0.5 + FINE * 0.5))

    # 6. bark, snow on the branches, then the leaves
    bark = 0.45 + 1.1 * (REEDS - 0.3) + np.clip(X - 60, 0, 90) / 260
    put(ink, WOOD, np.clip(bark, 0.25, 1.3)[..., None] * (92, 62, 46))
    cap = WOOD & ~np.roll(WOOD, 1, 0) & (DICE < w[2])
    put(ink, cap, (236, 243, 255))
    sway = 1.4 * np.sin(TURN * 3 * t + Y[:, :1] / 80)
    at = np.arange(COLS) + np.round(sway).astype(int)
    at = np.clip(at, 0, COLS - 1)
    here = np.arange(ROWS)[:, None]
    left = 1.1 * w[0] + (1.02 - 0.05 * (t % STAY)) * w[1] - 0.1 * w[2]
    leaf = CROWN[here, at] & (DICE[here, at] < left)
    put(ink, leaf, tone(w, LEAVES, GLEAM[here, at]))

    # 7. sunbeams fall through the gaps
    beam = (X - 800) + (Y - 90) * 0.62
    ray = np.sin(beam / 47 + 0.5 * np.sin(TURN * t))
    ray = np.clip(ray, 0, 1) ** 3
    ray = ray * np.exp(-np.abs(beam) / 260) * np.clip(Y / 260, 0, 1)
    ray = ray * np.clip(1.3 - Y / 800, 0, 1) * (0.42 - 0.24 * w[2])
    ink += ray[..., None] * (255, 240, 190)

    # 8. fireflies, falling leaves and snow
    for x, y, a, b, c in DROP:
        fall = (y + int(2 + a * 2) * t / SECONDS) % 1
        px = x * COLS + 7 * np.sin(TURN * int(2 + c * 3) * t + b * 6)
        if b < 0.1 * w[0] + 0.42 * w[1] + w[2]:
            r, q = int(fall * ROWS), int(px) % COLS
            paint = w[0] * np.array((255, 250, 170.0)) + w[2] * 255
            ink[r, q] = paint + w[1] * np.array((255, 120 + 110 * c, 40))

    ink = np.clip(ink, 0, 255)
    light = ink.max(2) / 255
    scr = RAMP[(light ** 0.8 * (len(RAMP) - 1)).astype(int)]
    return scr, ink


def play():
    # 9. run me: zoom your terminal out until 180 x 99 fits
    os.system("")
    start = time.time()
    while True:
        scr, ink = draw((time.time() - start) % SECONDS)
        out, last = "\033[H", None
        for row, cols in zip(scr, ink.astype(int) // 24 * 24):
            for ch, (r, g, b) in zip(row, cols.tolist()):
                if (r, g, b) != last:
                    last = r, g, b
                    out += f"\033[38;2;{r};{g};{b}m"
                    out += f"\033[48;2;{r // 2};{g // 2};{b // 2}m"
                out += ch
            out += "\n"
        sys.stdout.write(out)
        sys.stdout.flush()


if __name__ == "__main__":
    play()
