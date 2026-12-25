#!/usr/bin/env python3
"""
rose_day.py — an animated ASCII/particle rose bouquet, drawn with code.

A bouquet of red roses in silver-white wrap materialises out of sparkles
on a black starfield, while a little code-editor window at the bottom
types the "program" that is drawing it.  Pure Python: Pillow + numpy
for the art, imageio for the video.  No image files needed — every rose
is drawn procedurally, then sampled into thousands of glowing particles.

Run it:
    py rose_day.py

Outputs (next to this file):
    rose_bouquet.mp4   720x1280 portrait video, ready to send
    rose_bouquet.gif   smaller looping version

Change NAME / MESSAGE below to make it yours.
"""

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ----------------------------------------------------------------------
# Make it yours
# ----------------------------------------------------------------------
NAME = "Niharika"
MESSAGE = f"Happy Monthly Anniversary, {NAME}"
SUB_MESSAGE = "every month with you blooms brighter"

# ----------------------------------------------------------------------
# Canvas / timing
# ----------------------------------------------------------------------
WIDTH, HEIGHT = 720, 1280          # portrait, phone-friendly
FPS = 30
DURATION = 12.0                    # seconds
TOTAL_FRAMES = int(FPS * DURATION)

SEED = 14                          # fixed seed: same bouquet every run
PARTICLE_STEP = 5                  # sample the drawing every N pixels

# The fake program typed in the editor window, line by line.
CODE_LINES = [
    [("def ", "#c792ea"), ("bouquet", "#82aaff"), ("(t):", "#d6deeb")],
    [("    angle = ", "#d6deeb"), ("turn", "#82aaff"), ("(t)", "#d6deeb")],
    [("    petals = ", "#d6deeb"), ("bloom", "#82aaff"),
     ("(roses=", "#d6deeb"), ("13", "#f78c6c"), (")", "#d6deeb")],
    [("    wrap = ", "#d6deeb"), ("fold", "#82aaff"),
     ("(paper=", "#d6deeb"), ('"silver"', "#c3e88d"), (")", "#d6deeb")],
    [("    return ", "#c792ea"), ("assemble", "#82aaff"),
     ("(petals, wrap)", "#d6deeb")],
    [],
    [("for ", "#c792ea"), ("sparkle ", "#d6deeb"), ("in ", "#c792ea"),
     ("starlight:", "#d6deeb")],
    [("    bouquet.", "#d6deeb"), ("add", "#82aaff"), ("(sparkle)", "#d6deeb")],
    [],
    [("print", "#82aaff"), ("(", "#d6deeb"),
     (f'"for {NAME}"', "#c3e88d"), (")", "#d6deeb")],
]


# ----------------------------------------------------------------------
# Fonts (best available on Windows / macOS / Linux, graceful fallback)
# ----------------------------------------------------------------------
def load_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def mono_font(size):
    return load_font([
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/cour.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ], size)


def serif_font(size, italic=False):
    win = "C:/Windows/Fonts/georgiai.ttf" if italic else "C:/Windows/Fonts/georgia.ttf"
    lin = ("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
           if italic else
           "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf")
    return load_font([win, "/System/Library/Fonts/Supplemental/Georgia.ttf",
                      lin,
                      "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"], size)


def sans_font(size):
    return load_font([
        "C:/Windows/Fonts/segoeui.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ], size)


# ----------------------------------------------------------------------
# Step 1 — draw the bouquet once, as a normal picture.
# Roses are layered rotated-ellipse petals with a spiral heart;
# the wrap is a folded paper cone.  This picture is never shown
# directly: it only tells the particles where to fly and what
# colour to glow.
# ----------------------------------------------------------------------
def petal(draw, cx, cy, rx, ry, angle_deg, fill):
    """One rotated ellipse (a petal / leaf), drawn as a polygon."""
    a = math.radians(angle_deg)
    pts = []
    for i in range(28):
        t = 2 * math.pi * i / 28
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    draw.polygon(pts, fill=fill)


def shade(color, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in color) + (255,)


def draw_rose(draw, cx, cy, r, rng, base=(196, 30, 58)):
    """A rose: dark outer petals, brighter inner petals, spiral heart."""
    # soft dark halo so neighbouring roses separate visually
    draw.ellipse([cx - r * 1.06, cy - r * 1.06, cx + r * 1.06, cy + r * 1.06],
                 fill=shade(base, 0.22))
    # outer ring of petals
    n = 7
    for i in range(n):
        ang = 360 * i / n + rng.uniform(-12, 12)
        px = cx + r * 0.52 * math.cos(math.radians(ang))
        py = cy + r * 0.52 * math.sin(math.radians(ang))
        petal(draw, px, py, r * 0.55, r * 0.40, ang,
              shade(base, rng.uniform(0.48, 0.72)))
    # middle ring, brighter
    n = 6
    for i in range(n):
        ang = 360 * i / n + 30 + rng.uniform(-10, 10)
        px = cx + r * 0.34 * math.cos(math.radians(ang))
        py = cy + r * 0.34 * math.sin(math.radians(ang))
        petal(draw, px, py, r * 0.42, r * 0.30, ang,
              shade(base, rng.uniform(1.02, 1.30)))
    # inner cup
    draw.ellipse([cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42],
                 fill=shade(base, 1.28))
    # spiral heart — the swirl that makes it read as a rose
    pts = []
    turns = rng.uniform(2.2, 2.8)
    phase = rng.uniform(0, 6.28)
    for i in range(90):
        t = i / 89
        ang = phase + t * turns * 2 * math.pi
        rad = r * 0.36 * (1 - t) + r * 0.03
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.line(pts, fill=shade(base, 0.28), width=max(3, int(r * 0.10)))
    # a few bright petal-edge highlights
    for _ in range(3):
        ang = rng.uniform(0, 360)
        px = cx + r * 0.62 * math.cos(math.radians(ang))
        py = cy + r * 0.62 * math.sin(math.radians(ang))
        petal(draw, px, py, r * 0.26, r * 0.07, ang + 90,
              (255, 150, 165, 255))


def draw_leaf(draw, cx, cy, length, angle_deg, rng):
    green = (34, 96, 52)
    petal(draw, cx, cy, length, length * 0.34, angle_deg,
          shade(green, rng.uniform(0.8, 1.15)))
    a = math.radians(angle_deg)
    draw.line([(cx - length * 0.9 * math.cos(a), cy - length * 0.9 * math.sin(a)),
               (cx + length * 0.9 * math.cos(a), cy + length * 0.9 * math.sin(a))],
              fill=shade(green, 1.5), width=2)


def draw_bouquet_target():
    """The full bouquet picture the particles will assemble into."""
    rng = random.Random(SEED)
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = WIDTH // 2

    # --- paper wrap: back flaps fanning out behind the roses ---
    flap = (226, 228, 238)
    d.polygon([(cx - 40, 620), (cx - 300, 360), (cx - 185, 335), (cx - 30, 560)],
              fill=shade(flap, 0.80))
    d.polygon([(cx + 40, 620), (cx + 300, 360), (cx + 185, 335), (cx + 30, 560)],
              fill=shade(flap, 0.88))
    d.polygon([(cx - 120, 560), (cx - 225, 235), (cx - 95, 275), (cx - 10, 540)],
              fill=shade(flap, 0.94))
    d.polygon([(cx + 120, 560), (cx + 225, 235), (cx + 95, 275), (cx + 10, 540)],
              fill=shade(flap, 0.99))

    # --- leaves peeking between the roses ---
    leaf_spots = [(-200, 450, 215), (200, 450, -35), (-175, 545, 150),
                  (175, 545, 30), (-105, 305, 240), (105, 305, -60),
                  (0, 262, -90)]
    for dx, y, ang in leaf_spots:
        draw_leaf(d, cx + dx, y, rng.uniform(40, 52), ang, rng)

    # --- the roses: 13 of them in a domed cluster ---
    # (dx, y, radius, base colour) — back row first so fronts overlap
    roses = [
        (-150, 330, 62, (172, 24, 52)), (150, 330, 62, (172, 24, 52)),
        (0, 300, 68, (186, 28, 56)),
        (-205, 425, 66, (196, 30, 58)), (205, 425, 66, (196, 30, 58)),
        (-95, 395, 74, (208, 36, 64)), (95, 395, 74, (208, 36, 64)),
        (0, 430, 80, (220, 42, 70)),
        (-150, 520, 68, (200, 34, 62)), (150, 520, 68, (200, 34, 62)),
        (-55, 535, 66, (214, 40, 68)), (55, 535, 66, (214, 40, 68)),
        (0, 585, 58, (226, 48, 76)),
    ]
    for dx, y, r, base in roses:
        draw_rose(d, cx + dx, y, r, rng, base)

    # --- front wrap cone with fold shading ---
    tip = (cx, 905)
    left_top, right_top = (cx - 235, 555), (cx + 235, 555)
    d.polygon([left_top, right_top, tip], fill=shade(flap, 0.97))
    # fold panels: alternating light / shadow triangles from the tip
    folds = 7
    for i in range(folds):
        x0 = left_top[0] + (right_top[0] - left_top[0]) * i / folds
        x1 = left_top[0] + (right_top[0] - left_top[0]) * (i + 1) / folds
        y0 = 555 + 26 * math.sin(math.pi * i / folds)
        y1 = 555 + 26 * math.sin(math.pi * (i + 1) / folds)
        factor = 0.66 if i % 2 else 1.04
        # centre panels catch the light
        factor += 0.10 * (1 - abs(i - folds / 2) / (folds / 2))
        d.polygon([(x0, y0), (x1, y1), tip], fill=shade(flap, factor))
    # soft top edge of the paper, curving under the roses
    d.arc([cx - 235, 505, cx + 235, 625], start=15, end=165,
          fill=(250, 250, 255, 255), width=5)

    # --- ribbon bow where the wrap gathers ---
    bow_y = 725
    ribbon = (236, 64, 102)
    petal(d, cx - 52, bow_y, 54, 24, -24, shade(ribbon, 0.92))
    petal(d, cx + 52, bow_y, 54, 24, 24, shade(ribbon, 1.0))
    petal(d, cx - 28, bow_y + 48, 16, 48, 18, shade(ribbon, 0.85))
    petal(d, cx + 28, bow_y + 48, 16, 48, -18, shade(ribbon, 0.9))
    d.ellipse([cx - 20, bow_y - 20, cx + 20, bow_y + 20],
              fill=shade(ribbon, 1.12))
    d.ellipse([cx - 8, bow_y - 8, cx + 8, bow_y + 8],
              fill=(255, 170, 185, 255))

    return img


# ----------------------------------------------------------------------
# Step 2 — sample the drawing into particles.
# Each particle knows: where it must end up (target), what colour to
# glow, where it starts (scattered sparkle), and when it sets off.
# ----------------------------------------------------------------------
class Particles:
    def __init__(self, target_img):
        rng = np.random.default_rng(SEED)
        arr = np.asarray(target_img).astype(np.float32)
        ys, xs = np.mgrid[0:HEIGHT:PARTICLE_STEP, 0:WIDTH:PARTICLE_STEP]
        sampled = arr[ys, xs]
        mask = sampled[..., 3] > 40
        self.tx = xs[mask].astype(np.float32)
        self.ty = ys[mask].astype(np.float32)
        colours = sampled[mask][:, :3]
        # brighten: particles glow against black, so lift the colours
        self.colour = np.clip(255 * (colours / 255) ** 0.62 * 1.06, 0, 255)
        n = len(self.tx)

        # start scattered in a wide halo around the bouquet
        ang = rng.uniform(0, 2 * math.pi, n)
        rad = rng.uniform(120, 560, n)
        self.sx = WIDTH / 2 + rad * np.cos(ang) * 0.85
        self.sy = 540 + rad * np.sin(ang)
        # wrap gathers first, roses bloom last; plus a little randomness
        height_frac = (self.ty - 230) / 680.0          # 0 top .. 1 tip
        # lower parts (wrap tip) set off first, rose tops bloom last
        self.delay = 3.0 - height_frac * 1.7 + rng.uniform(0, 1.6, n)
        self.delay = np.clip(self.delay, 0.5, 5.2)
        self.travel = rng.uniform(1.4, 2.4, n)          # flight time
        self.phase = rng.uniform(0, 2 * math.pi, n)     # twinkle phase
        self.size = rng.choice([1, 1, 1, 2], n)         # glow radius class
        # every 6th particle also draws an ASCII glyph
        lum = self.colour.mean(axis=1)
        glyphs = np.array(list(".:*+"))
        self.glyph = glyphs[np.clip((lum / 256 * len(glyphs)).astype(int),
                                     0, len(glyphs) - 1)]
        self.glyph_idx = np.arange(0, n, 9)

    def positions(self, t):
        """Particle positions + brightness at time t (seconds)."""
        p = np.clip((t - self.delay) / self.travel, 0, 1)
        ease = 1 - (1 - p) ** 3                          # ease-out cubic
        # gentle spiral on the way in
        swirl = (1 - ease) * 0.9
        dx, dy = self.tx - self.sx, self.ty - self.sy
        cos_s, sin_s = np.cos(swirl), np.sin(swirl)
        x = self.sx + (dx * cos_s - dy * sin_s) * ease + dx * (1 - ease) * 0
        # (rotate the remaining offset, then travel along it)
        rx = self.sx + dx * ease
        ry = self.sy + dy * ease
        ox, oy = self.tx - rx, self.ty - ry
        x = rx + ox * cos_s - oy * sin_s * 0.35
        y = ry + oy * cos_s + ox * sin_s * 0.35
        # once assembled, the whole bouquet breathes / sways a little
        settled = np.clip((t - 6.5) / 2.0, 0, 1)
        sway = settled * 5.0 * np.sin(t * 0.9 + self.ty / 260.0)
        bob = settled * 3.0 * math.sin(t * 1.15)
        x = x + sway * ease
        y = y + bob * ease
        # brightness: sparkle while flying, steady glow once home
        twinkle = 0.75 + 0.45 * np.sin(t * 6 + self.phase)
        bright = np.where(p < 1, twinkle, 1.0 + 0.13 * np.sin(t * 2.4 + self.phase))
        alpha = np.clip((t - self.delay + 0.35) / 0.35, 0, 1)  # fade in
        return x, y, bright * alpha


# ----------------------------------------------------------------------
# Step 3 — background starfield + vignette
# ----------------------------------------------------------------------
def make_background():
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    dist = np.sqrt(((xx - WIDTH / 2) / (WIDTH * 0.75)) ** 2 +
                   ((yy - 520) / (HEIGHT * 0.62)) ** 2)
    glow = np.clip(1 - dist, 0, 1) ** 2
    bg = np.zeros((HEIGHT, WIDTH, 3), np.float32)
    bg[..., 0] = 6 + 26 * glow        # faint warm halo behind the bouquet
    bg[..., 1] = 5 + 12 * glow
    bg[..., 2] = 14 + 34 * glow       # deep blue-black sky
    return bg


class Stars:
    def __init__(self, count=260):
        rng = np.random.default_rng(SEED + 1)
        self.x = rng.uniform(0, WIDTH, count)
        self.y = rng.uniform(0, HEIGHT, count)
        self.phase = rng.uniform(0, 2 * math.pi, count)
        self.speed = rng.uniform(0.6, 2.2, count)
        warm = rng.random(count) < 0.25
        self.colour = np.where(warm[:, None],
                               np.array([255, 214, 170], np.float32),
                               np.array([200, 216, 255], np.float32))

    def draw(self, frame, t):
        bright = 0.25 + 0.75 * (0.5 + 0.5 * np.sin(t * self.speed + self.phase)) ** 2
        splat(frame, self.x, self.y, self.colour * bright[:, None], radius=1)


def splat(frame, x, y, colour, radius=1):
    """Add glowing dots into a float frame (vectorised)."""
    xi = np.rint(x).astype(int)
    yi = np.rint(y).astype(int)
    offsets = [(0, 0, 1.0)]
    if radius >= 1:
        offsets += [(1, 0, 0.62), (-1, 0, 0.62), (0, 1, 0.62), (0, -1, 0.62)]
    if radius >= 2:
        offsets += [(1, 1, 0.2), (1, -1, 0.2), (-1, 1, 0.2), (-1, -1, 0.2),
                    (2, 0, 0.12), (-2, 0, 0.12), (0, 2, 0.12), (0, -2, 0.12)]
    for ox, oy, w in offsets:
        px, py = xi + ox, yi + oy
        ok = (px >= 0) & (px < WIDTH) & (py >= 0) & (py < HEIGHT)
        np.add.at(frame, (py[ok], px[ok]), colour[ok] * w)


# ----------------------------------------------------------------------
# Step 4 — the little code-editor window + closing message
# ----------------------------------------------------------------------
EDITOR = (56, 1006, WIDTH - 56, 1224)   # x0, y0, x1, y1
TYPE_START, TYPE_END = 0.7, 9.2         # typing window (seconds)
MSG_START = 9.4                          # message fades in from here


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def draw_editor(img, t, fonts):
    d = ImageDraw.Draw(img, "RGBA")
    x0, y0, x1, y1 = EDITOR
    # window + title bar
    d.rounded_rectangle([x0, y0, x1, y1], radius=18,
                        fill=(16, 18, 28, 235), outline=(90, 100, 140, 160),
                        width=2)
    d.rounded_rectangle([x0, y0, x1, y0 + 44], radius=18,
                        fill=(24, 27, 40, 255))
    d.rectangle([x0, y0 + 26, x1, y0 + 44], fill=(24, 27, 40, 255))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = x0 + 28 + i * 30
        d.ellipse([cx - 8, y0 + 14, cx + 8, y0 + 30], fill=c + (255,))
    d.text(((x0 + x1) / 2, y0 + 22), "rose_day.py", font=fonts["title"],
           fill=(170, 180, 205, 255), anchor="mm")

    # how many characters have been "typed" by time t?
    total_chars = sum(len(s) for line in CODE_LINES for s, _ in line) \
        + len(CODE_LINES)
    frac = np.clip((t - TYPE_START) / (TYPE_END - TYPE_START), 0, 1)
    budget = int(frac * total_chars)

    font = fonts["code"]
    line_h = 15.5
    # keep the last lines in view as the program grows
    visible = 10
    typed_lines = []
    remaining = budget
    for line in CODE_LINES:
        line_len = sum(len(s) for s, _ in line) + 1
        if remaining <= 0:
            break
        typed_lines.append((line, min(remaining, line_len)))
        remaining -= line_len
    start = max(0, len(typed_lines) - visible)

    cursor_pos = None
    for row, (line, chars) in enumerate(typed_lines[start:]):
        y = y0 + 58 + row * line_h
        # line number
        d.text((x0 + 16, y), str(start + row + 1), font=font,
               fill=(90, 100, 130, 255))
        x = x0 + 52
        left = chars
        for text, colour in line:
            if left <= 0:
                break
            piece = text[:left]
            d.text((x, y), piece, font=font, fill=hex_rgb(colour) + (255,))
            x += d.textlength(piece, font=font)
            left -= len(piece)
        cursor_pos = (x + 3, y)
    # blinking cursor
    if cursor_pos and int(t * 2) % 2 == 0:
        cx, cy = cursor_pos
        d.rectangle([cx, cy + 1, cx + 9, cy + 15], fill=(220, 228, 245, 255))


def draw_message(img, t, fonts):
    fade = np.clip((t - MSG_START) / 1.4, 0, 1)
    if fade <= 0:
        return
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    rise = (1 - fade) * 14
    d.text((WIDTH / 2, 946 - rise), MESSAGE, font=fonts["message"],
           fill=(255, 226, 233, int(255 * fade)), anchor="mm")
    d.text((WIDTH / 2, 978 - rise), SUB_MESSAGE, font=fonts["sub"],
           fill=(232, 180, 196, int(210 * fade)), anchor="mm")
    img.alpha_composite(overlay)


# ----------------------------------------------------------------------
# Step 5 — render every frame and write the video
# ----------------------------------------------------------------------
def render_frame(t, particles, stars, background, fonts):
    frame = background.copy()
    stars.draw(frame, t)
    x, y, bright = particles.positions(t)
    colour = particles.colour * bright[:, None]
    small = particles.size == 1
    splat(frame, x[small], y[small], colour[small], radius=1)
    splat(frame, x[~small], y[~small], colour[~small] * 0.8, radius=2)

    img = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)).convert("RGBA")
    # ASCII glyphs riding on a subset of the particles
    d = ImageDraw.Draw(img)
    idx = particles.glyph_idx
    for i in idx:
        if bright[i] < 0.15:
            continue
        c = tuple(int(v) for v in np.clip(colour[i] * 0.95, 0, 255))
        d.text((x[i] - 4, y[i] - 6), str(particles.glyph[i]),
               font=fonts["glyph"], fill=c + (255,))
    draw_message(img, t, fonts)
    draw_editor(img, t, fonts)
    return np.asarray(img.convert("RGB"))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    fonts = {
        "code": mono_font(15),
        "title": sans_font(16),
        "glyph": mono_font(11),
        "message": serif_font(37),
        "sub": serif_font(21, italic=True),
    }
    print("Drawing the bouquet...")
    target = draw_bouquet_target()
    particles = Particles(target)
    print(f"Sampled {len(particles.tx):,} particles.")
    stars = Stars()
    background = make_background()

    import imageio.v2 as imageio
    mp4_path = os.path.join(here, "rose_bouquet.mp4")
    writer = imageio.get_writer(
        mp4_path, fps=FPS, codec="libx264", quality=8,
        macro_block_size=16, ffmpeg_params=["-pix_fmt", "yuv420p"])
    gif_frames = []
    for f in range(TOTAL_FRAMES):
        t = f / FPS
        frame = render_frame(t, particles, stars, background, fonts)
        writer.append_data(frame)
        if f % 2 == 0:                       # GIF at half frame rate
            gif_frames.append(np.asarray(
                Image.fromarray(frame).resize((360, 640))))
        if f % 30 == 0:
            print(f"  {t:4.1f}s / {DURATION:.0f}s")
    writer.close()
    print(f"Wrote {mp4_path}")

    gif_path = os.path.join(here, "rose_bouquet.gif")
    imageio.mimsave(gif_path, gif_frames, fps=FPS // 2, loop=0)
    print(f"Wrote {gif_path}")


if __name__ == "__main__":
    main()
