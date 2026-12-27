# BroTimer

A lightweight, zero-dependency terminal timer with custom ASCII art fonts, ANSI 256-color gradients, live keyboard controls, and optional terminal ASCII animations.

Built using **Python standard library only** (`python >= 3.8`) — no `pip install` or external packages required.

## Snapshots

### Interactive Launcher
![BroTimer Interactive Launcher](snapshots/menu.svg)

### Themes & ASCII Fonts

| Cyber Theme (`cyber` font) | Sunset Theme (`block` font) |
| :---: | :---: |
| ![Cyber Theme](snapshots/theme-cyber.svg) | ![Sunset Theme](snapshots/theme-sunset.svg) |

| Matrix Theme (`lean` font) | Rainbow Theme (`cyber` font) |
| :---: | :---: |
| ![Matrix Theme](snapshots/theme-matrix.svg) | ![Rainbow Theme](snapshots/theme-rainbow.svg) |

### Vibe Mode (ASCII Terminal Animation)
![Vibe Mode Plasma](snapshots/vibe-plasma.svg)

<details>
<summary>Plain-Text Static Poster (ASCII-only, copy/paste safe)</summary>

```text
+----------------------------------------------------+
|   ____  ____   ___ _____ ___ __  __ _____ ____     |
|  | __ )|  _ \ / _ \_   _|_ _|  \/  | ____|  _ \    |
|  |  _ \| |_) | | | || |  | || |\/| |  _| | |_) |   |
|  | |_) |  _ <| |_| || |  | || |  | | |___|  _ <    |
|  |____/|_| \_\\___/ |_| |___|_|  |_|_____|_| \_\   |
|                                                    |
|       +---+ +---+   +---+ +---+                    |
|       |   | |       |   | |   |                    |
|       |   | +---+ * |   | |   |                    |
|       |   |     | * |   | |   |                    |
|       +---+ +---+   +---+ +---+                    |
|                                                    |
|   [################....]  80%   STAY LOCKED IN     |
+----------------------------------------------------+
```

</details>

## Files Used to Run

| File | Purpose |
| :--- | :--- |
| `brotimer.py` | Main CLI entry point and interactive launcher menu |
| `bro_timer.py` | Core timer engine (countdown, stopwatch, Pomodoro, presets, keyboard controls) |
| `bro_art.py` | Built-in ASCII digit fonts (`block`, `cyber`, `lean`, `mini`) & ANSI 256 colorizer |
| `bro_anim.py` | Terminal ASCII animations (`plasma`, `matrix`, completion burst, static poster) |
| `sounds/` | Alarm `.wav` tone (`1.wav`, played via Python's built-in `winsound` on Windows, or terminal bell `\a` elsewhere) |
| `snapshots/` | Terminal SVG snapshots used in this README |

## How to Run

No installation or dependencies needed—just run with Python 3:

```bash
# 1. Interactive menu (recommended)
python brotimer.py

# 2. Quick countdown (supports s, m, h, or MM:SS / HH:MM:SS)
python brotimer.py 5m
python brotimer.py 1h30m
python brotimer.py 02:30 -m "Tea ready"

# 3. Choose a theme and font directly
python brotimer.py 10m -t sunset -f block
python brotimer.py 25m -t matrix -f lean

# 4. Stopwatch (count-up)
python brotimer.py stopwatch

# 5. Full 4-round Pomodoro (25m work / 5m short / 15m long break)
python brotimer.py pomodoro

# 6. Presets (list all or run one)
python brotimer.py preset
python brotimer.py preset tea-bag

# 7. Countdown to a specific clock time
python brotimer.py at 18:30

# 8. ASCII terminal animation demo
python brotimer.py vibe --anim-theme plasma --seconds 5
python brotimer.py vibe --anim-theme matrix --seconds 5
```

## Live Controls (While Timer is Running)

- `Space` — Pause / Resume
- `R` — Reset timer
- `T` — Cycle color theme (`cyber`, `sunset`, `matrix`, `ocean`, `rainbow`, `mono`)
- `F` — Cycle ASCII font (`cyber`, `block`, `lean`, `mini`)
- `Q` or `Ctrl+C` — Quit

## Plain-Text & No-Color Mode

- Pass `--no-color` or set `NO_COLOR=1` in your environment to disable ANSI colors cleanly.
- Animations and ANSI cursor loops automatically disable themselves when output is redirected (non-TTY), printing the ASCII-only static poster frame instead.
