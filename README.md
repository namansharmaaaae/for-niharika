# Rose Bouquet — drawn with code

An animated bouquet of red roses in silver-white wrap, materialising out of
sparkles on a black starfield while a little code-editor window types the
Python program that is drawing it. Made as a monthly-anniversary gift.

Everything is procedural — there are no image files. The code first paints
the bouquet (roses are layered petals with spiral hearts, the wrap is a
folded paper cone), samples that painting into ~9,000 glowing particles,
and flies them in from scattered sparkles. A subset of the particles also
draw ASCII glyphs (`. : * +`) for that code-art feel.

## Two ways to use it

### 1. Send a link (web version)

`index.html` is a single self-contained file — no libraries, no internet
needed. Host it anywhere static (GitHub Pages, Netlify Drop, Vercel…) and
send the link: the animation autoplays when she opens it, and tapping the
screen replays it. It is designed portrait-first for phones.

You can also just double-click `index.html` to preview it in your browser.

### 2. Run the Python source (video version)

On Windows, from this folder:

```
py -m pip install -r requirements.txt
py rose_day.py
```

That renders, next to the script:

- `rose_bouquet.mp4` — 720×1280 portrait video, 12 seconds, ready to send
  on WhatsApp/Instagram
- `rose_bouquet.gif` — smaller looping version

Rendering takes about a minute. Requirements: Python 3.9+, Pillow, numpy,
imageio (+ imageio-ffmpeg, which bundles its own ffmpeg — nothing else to
install).

## Make it yours

In `rose_day.py`, the first lines are the ones to change:

```python
NAME = "Niharika"
MESSAGE = f"Happy Monthly Anniversary, {NAME}"
SUB_MESSAGE = "every month with you blooms brighter"
```

For the web version, edit the same name/message in `index.html`
(the `<h1>` text and the `NAME` constant in the script).

Other easy tweaks in `rose_day.py`:

- `DURATION` / `FPS` — length and smoothness of the video
- `SEED` — a different random bouquet arrangement and sparkle pattern
- `PARTICLE_STEP` — smaller = denser particles (slower), larger = sparser
- `CODE_LINES` — the fake program typed in the editor window

## How it works, in four steps

1. **Paint** — `draw_bouquet_target()` draws the bouquet with Pillow:
   petal ellipses and spiral hearts for the roses, fold-shaded polygons
   for the paper wrap, a ribbon bow.
2. **Sample** — `Particles` reads that painting on a grid; every coloured
   pixel becomes a particle with a target position and a glow colour.
3. **Fly** — each particle starts scattered in a halo, then spirals home
   with an ease-out curve, twinkling as it travels. The wrap gathers
   first, the roses bloom last, then the whole bouquet sways gently.
4. **Type** — the editor window reveals the program character by
   character, and the anniversary message fades in near the end.
