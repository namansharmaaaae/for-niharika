# For Niharika 🌹

A little bouquet, made with code — an animated gift page in five scenes:

1. **ASCII portrait** — her face formed from tiny characters
   ("when a techie falls in love…")
2. **Sealed envelope** — golden ASCII envelope with a wax heart seal
3. **Opening letter** — the flap opens, the letter rises:
   *"My dear Niharika, some words fade, but this one stays…"*
4. **Blooming rose** — a single rose grows and unfolds with a red glow
5. **3D bouquet finale** — 14 roses in a silver wrap assemble from
   sparkles and rotate in real 3D (WebGL). Drag to rotate it.

A fake code editor at the bottom types the Python for each scene as it plays.
Total run time is about 34 seconds. Tap to skip a scene, tap at the end to replay.

## Run it on your laptop (Windows)

No installs needed — Python's standard library only.

1. Unzip this folder anywhere.
2. Open the folder, click the address bar, type `cmd`, press Enter.
3. Run:

```
py rose_day.py
```

Your browser opens the animation automatically.
Press `Ctrl+C` in the black window to stop the server.

## Add her photo (ASCII portrait)

Put a photo named exactly **`portrait.jpg`** in this folder, next to
`index.html`. The first scene will use it automatically.
A clear, well-lit portrait works best. Without a photo, the scene
shows an ASCII heart instead — the page still works.

## Send it as a link

Host `index.html` (and `portrait.jpg`, if you add one) on any static
host — e.g. GitHub Pages — and send her the link. The animation
starts by itself when the page opens. No build step, no dependencies.

## Personalise

- Name and letter text: top of the `<script>` in `index.html`
  (`NAME`, `LETTER_LINES`).
- Scene timings: the `SCENES` array in `index.html`.

## Files

- `index.html` — the whole animation (Canvas 2D ASCII scenes +
  WebGL 3D bouquet, no external dependencies)
- `rose_day.py` — local launcher (stdlib HTTP server + browser open)
- `portrait.jpg` — optional, you add this
