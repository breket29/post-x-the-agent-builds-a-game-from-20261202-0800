#!/usr/bin/env python3
"""Render the 15s video frames for the Star Catcher entry.
Segments: 0-3s prompt typing, 3-7s agent building (terminal), 7-12.5s real
gameplay (deterministic sim of game.html), 12.5-15s frozen frame blurring
in (the referral card + code are composited later in ffmpeg).
All art is drawn here from scratch with PIL; no external images.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

W, H = 1080, 1920
FPS = 30
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames")
os.makedirs(OUT, exist_ok=True)

F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------- shared helpers ----------
def star_points(cx, cy, r, rot):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + rot + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    return pts


def gradient_bg(top, mid, bot):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        if t < 0.6:
            k = t / 0.6
            c = tuple(int(top[i] + (mid[i] - top[i]) * k) for i in range(3))
        else:
            k = (t - 0.6) / 0.4
            c = tuple(int(mid[i] + (bot[i] - mid[i]) * k) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img


def scatter_stars(img, seed=7, n=70):
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.randint(0, W - 1)
        y = rnd.randint(0, H - 1)
        a = rnd.randint(40, 140)
        d.rectangle([x, y, x + 3, y + 3], fill=(255, 255, 255, a))
    return img


GAME_BG = scatter_stars(gradient_bg((22, 11, 46), (36, 16, 64), (11, 7, 20)))

# ---------- segment 1: the one prompt (frames 0-89) ----------
PROMPT = "Build me a tiny browser game: catch falling stars, 60 seconds, score counter"
PROMPT_LINES = [
    "Build me a tiny browser",
    "game: catch falling stars,",
    "60 seconds, score counter",
]


def prompt_frame(i):
    img = Image.new("RGB", (W, H), (13, 9, 22))
    d = ImageDraw.Draw(img)
    # subtle dots
    rnd = random.Random(3)
    for _ in range(50):
        x, y = rnd.randint(0, W - 1), rnd.randint(0, H - 1)
        d.ellipse([x, y, x + 3, y + 3], fill=(255, 255, 255, 30))
    # make.fun badge top
    d.rounded_rectangle([60, 90, 430, 170], radius=40, fill=(255, 46, 136))
    d.text((95, 112), "make.fun", font=font(F_SANS_B, 44), fill=(255, 255, 255))
    d.text((60, 260), "ONE PROMPT.", font=font(F_SANS_B, 92), fill=(255, 255, 255))
    d.text((60, 370), "That's all it took.", font=font(F_SANS, 52), fill=(200, 200, 210))
    # chat bubble
    d.rounded_rectangle([60, 560, 1020, 1080], radius=48, fill=(30, 24, 54))
    d.rounded_rectangle([60, 560, 1020, 1080], radius=48, outline=(120, 90, 180), width=3)
    d.text((105, 600), "me  •  just now", font=font(F_SANS, 36), fill=(160, 150, 190))
    # typewriter: chars appear at ~30/s so the whole prompt lands by ~2.5s
    total_chars = len(PROMPT)
    shown = min(total_chars, int(i * 30 / FPS) + 1)
    flat = "".join(PROMPT_LINES)
    # map flat index back to lines
    typed = ""
    pos = 0
    y = 690
    for ln in PROMPT_LINES:
        take = max(0, min(len(ln), shown - pos))
        d.text((105, y), ln[:take], font=font(F_SANS, 52), fill=(255, 255, 255))
        pos += len(ln)
        y += 78
    # blinking caret after last typed char (only while typing)
    if shown < total_chars and (i // 8) % 2 == 0:
        # find caret position: end of current line
        line_idx = 0
        rem = shown
        for li, ln in enumerate(PROMPT_LINES):
            if rem <= len(ln):
                line_idx = li
                break
            rem -= len(ln)
        else:
            line_idx = len(PROMPT_LINES) - 1
            rem = len(PROMPT_LINES[-1])
        f = font(F_SANS, 52)
        tw = d.textlength(PROMPT_LINES[line_idx][:rem], font=f)
        cy = 690 + line_idx * 78
        d.rectangle([105 + tw + 6, cy + 8, 105 + tw + 12, cy + 56], fill=(255, 215, 94))
    # bottom hint
    d.text((60, 1700), "My AI agent is about to build this.", font=font(F_SANS, 44), fill=(255, 215, 94))
    return img


# ---------- segment 2: agent building (frames 90-209) ----------
TERM_LINES = [
    ("$ agent build \"star-catcher\"", (255, 215, 94)),
    ("✓ plan written — canvas game, 60s", (120, 220, 140)),
    ("> writing game.html ...", (220, 220, 230)),
    ("  stars falling, basket, score", (180, 180, 200)),
    ("  timer, HUD, keyboard + touch", (180, 180, 200)),
    ("✓ game.html  6.4 KB", (120, 220, 140)),
    ("✓ running — play it now", (120, 220, 140)),
]
FILES = ["game.html", "main.ts", "POST.json", "README.md"]


def build_frame(i):
    img = Image.new("RGB", (W, H), (13, 9, 22))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([60, 90, 560, 170], radius=40, fill=(255, 46, 136))
    d.text((95, 112), "make.fun", font=font(F_SANS_B, 44), fill=(255, 255, 255))
    d.text((60, 260), "THE AGENT", font=font(F_SANS_B, 92), fill=(255, 255, 255))
    d.text((60, 370), "IS BUILDING…", font=font(F_SANS_B, 92), fill=(255, 215, 94))
    # terminal window
    d.rounded_rectangle([60, 560, 1020, 1330], radius=32, fill=(18, 16, 30))
    d.rounded_rectangle([60, 560, 1020, 1330], radius=32, outline=(90, 80, 120), width=3)
    d.ellipse([100, 596, 132, 628], fill=(255, 95, 86))
    d.ellipse([150, 596, 182, 628], fill=(255, 189, 46))
    d.ellipse([200, 596, 232, 628], fill=(39, 201, 63))
    # lines appear one every ~0.5s
    local = i - 90
    f = font(F_MONO, 40)
    y = 680
    for li, (txt, col) in enumerate(TERM_LINES):
        appear_at = li * 15  # frames
        if local >= appear_at:
            # type the line fast (3 frames per char)
            chars = min(len(txt), max(1, (local - appear_at) * 3))
            d.text((100, y), txt[:chars], font=f, fill=col)
            y += 62
    # progress bar
    prog = min(1.0, local / 115.0)
    d.rounded_rectangle([100, 1420, 980, 1460], radius=20, fill=(40, 36, 60))
    d.rounded_rectangle([100, 1420, 100 + 880 * prog, 1460], radius=20, fill=(255, 46, 136))
    d.text((100, 1490), "building… %d%%" % int(prog * 100), font=font(F_MONO_B, 40), fill=(255, 255, 255))
    # files row (chips sized to their text)
    fx = 60
    fchip = font(F_MONO, 34)
    for name in FILES:
        w = int(d.textlength(name, font=fchip)) + 48
        d.rounded_rectangle([fx, 1620, fx + w, 1700], radius=24, fill=(30, 24, 54))
        d.text((fx + 24, 1642), name, font=fchip, fill=(255, 215, 94))
        fx += w + 24
    return img


# ---------- segment 3: gameplay (frames 210-374) ----------
class Star:
    def __init__(self, rnd):
        self.x = rnd.uniform(40, W - 40)
        self.y = -30.0
        self.r = rnd.uniform(26, 40)
        self.vy = rnd.uniform(380, 520)
        self.rot = rnd.uniform(0, math.pi * 2)
        self.vr = rnd.uniform(-1.5, 1.5)

    def step(self, dt):
        self.y += self.vy * dt
        self.rot += self.vr * dt


def simulate_gameplay():
    """Deterministic gameplay; returns list of per-frame states."""
    rnd = random.Random(42)
    basket_x = 540.0
    basket_w = 270
    basket_y = H - 210
    stars = []
    score = 0
    spawn_acc = 0.0
    catches = []  # (frame, x, y) sparkles
    states = []
    dt = 1.0 / FPS
    # pre-seed stars already partway down, as if the game has been running,
    # so catches happen from the first second of the clip
    for y0 in (500, 850, 1200, 1500):
        s = Star(rnd)
        s.y = y0
        stars.append(s)
    for fi in range(165):
        t = fi * dt
        spawn_acc += dt
        interval = max(0.35, 0.6 - score * 0.004)
        while spawn_acc > interval:
            spawn_acc -= interval
            stars.append(Star(rnd))
        # basket targets the lowest star, smoothly
        target = basket_x
        lowest = None
        for s in stars:
            if s.y > 200 and (lowest is None or s.y > lowest.y):
                lowest = s
        if lowest is not None:
            target = lowest.x
        basket_x += (target - basket_x) * min(1, dt * 9)
        basket_x = min(max(basket_x, basket_w / 2), W - basket_w / 2)
        for s in list(stars):
            s.step(dt)
            in_x = abs(s.x - basket_x) < basket_w / 2 + 12
            in_y = s.y + s.r > basket_y - 10 and s.y < basket_y + 60
            if in_x and in_y:
                score += 10
                catches.append((fi, s.x, s.y))
                stars.remove(s)
            elif s.y - s.r > H:
                stars.remove(s)
        states.append({
            "stars": [(s.x, s.y, s.r, s.rot) for s in stars],
            "basket_x": basket_x,
            "score": score,
            "time_left": max(0, 60 - t),
            "catches": [(f, x, y) for (f, x, y) in catches if fi - f < 9],
        })
    return states


GAME_STATES = simulate_gameplay()
print("gameplay sim: final score", GAME_STATES[-1]["score"],
      "stars on screen at end:", len(GAME_STATES[-1]["stars"]))


def draw_basket(d, bx, by, w, h):
    x = bx - w / 2
    d.polygon([(x, by), (x + w, by), (x + w - 22, by + h), (x + 22, by + h)],
              fill=(255, 46, 136))
    d.line([(x + w / 4, by + 4), (x + w / 4 - 10, by + h - 4)], fill=(255, 255, 255), width=4)
    d.line([(x + w / 2, by + 4), (x + w / 2, by + h - 4)], fill=(255, 255, 255), width=4)
    d.line([(x + 3 * w / 4, by + 4), (x + 3 * w / 4 + 10, by + h - 4)], fill=(255, 255, 255), width=4)
    d.ellipse([bx - 11, by - 18, bx + 11, by + 4], fill=(255, 215, 94))


def gameplay_frame(fi):
    st = GAME_STATES[fi]
    img = GAME_BG.copy()
    d = ImageDraw.Draw(img)
    # HUD
    d.text((60, 80), "SCORE %d" % st["score"], font=font(F_MONO_B, 56), fill=(255, 215, 94))
    tl = "%ds" % math.ceil(st["time_left"])
    d.text((W - 60 - d.textlength(tl, font=font(F_MONO_B, 56)), 80), tl,
           font=font(F_MONO_B, 56), fill=(255, 215, 94))
    # title small
    d.text((60, 170), "STAR CATCHER", font=font(F_SANS_B, 40), fill=(255, 255, 255))
    # stars
    for (x, y, r, rot) in st["stars"]:
        d.polygon(star_points(x, y, r, rot), fill=(255, 205, 40))
    # catch sparkles
    for (f, x, y) in st["catches"]:
        age = fi - f
        rr = 30 + age * 14
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 215, 94), width=6)
        d.text((x - 30, y - 90), "+10", font=font(F_SANS_B, 44), fill=(255, 215, 94))
    draw_basket(d, st["basket_x"], H - 210, 270, 56)
    return img


# ---------- render all frames ----------
def main():
    for i in range(450):
        if i < 90:
            img = prompt_frame(i)
        elif i < 210:
            img = build_frame(i)
        elif i < 375:
            img = gameplay_frame(i - 210)
        else:
            img = None  # filled below from frozen frame
        if img is not None:
            img.save(os.path.join(OUT, "f%04d.png" % i))
        if i == 374:
            frozen = img
            # pre-blurred versions for the freeze segment
            blur_levels = {}
            for lvl, radius in enumerate([0, 7, 14, 21, 28]):
                b = frozen.filter(ImageFilter.GaussianBlur(radius))
                b = ImageEnhance.Color(b).enhance(1.0 - lvl * 0.13)
                blur_levels[lvl] = b
            for j in range(375, 450):
                k = min(4, (j - 375) // 6)  # ramps over ~0.8s
                blur_levels[k].save(os.path.join(OUT, "f%04d.png" % j))
    print("rendered 450 frames to", OUT)


if __name__ == "__main__":
    main()
