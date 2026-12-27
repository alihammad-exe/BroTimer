# -*- coding: utf-8 -*-
"""BroTimer terminal ASCII animations (zero dependencies, TTY-safe)."""

import math
import random
import shutil
import sys
import time
from typing import List

from bro_art import DONE_ART, colorize_ascii, colorize_line

# Brightness ramp (dark to light)
RAMP = " .:-=+*#%@"

STATIC_POSTER_FRAME = r"""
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
""".strip("\n")


def _terminal_size(max_w: int = 76, max_h: int = 20) -> tuple[int, int]:
    cols, rows = shutil.get_terminal_size((80, 24))
    return min(max_w, max(30, cols - 4)), min(max_h, max(10, rows - 6))


def render_plasma_frame(width: int, height: int, t: float) -> str:
    """Render a deterministic generative sine-wave ASCII frame at time t."""
    lines: List[str] = []
    for y in range(height):
        row_chars: List[str] = []
        for x in range(width):
            v = (
                math.sin(x * 0.18 + t * 2.2)
                + math.sin(y * 0.32 + t * 1.7)
                + math.sin((x + y) * 0.12 + t * 1.3)
            )
            lum = (v + 3.0) / 6.0
            idx = max(0, min(len(RAMP) - 1, round(lum * (len(RAMP) - 1))))
            row_chars.append(RAMP[idx])
        lines.append("".join(row_chars))
    return "\n".join(lines)


def run_vibe_animation(
    theme: str = "plasma",
    palette: str = "cyber",
    duration: float = 5.0,
    fps: int = 14,
    use_color: bool = True,
) -> None:
    """
    Run an explicit, short, low-flicker terminal ASCII animation.

    Skips animation in non-interactive / redirected output and prints the
    ASCII-only static poster frame instead.
    """
    if not sys.stdout.isatty():
        print(STATIC_POSTER_FRAME)
        return

    width, height = _terminal_size()
    frame_delay = 1.0 / max(1, min(24, fps))
    start = time.monotonic()

    # Matrix rain state (for theme == "matrix")
    rng = random.Random(42)
    drops = [rng.randint(0, height) for _ in range(width)]
    matrix_chars = "01BROTIMER*+#@"

    sys.stdout.write("\x1b[?25l\x1b[2J")
    sys.stdout.flush()
    try:
        while True:
            now = time.monotonic()
            elapsed = now - start
            if duration > 0 and elapsed >= duration:
                break

            if theme == "matrix":
                grid = [[" " for _ in range(width)] for _ in range(height)]
                for x in range(width):
                    head = drops[x] % height
                    for tail in range(5):
                        y = (head - tail) % height
                        grid[y][x] = matrix_chars[(x + y + int(elapsed * 10)) % len(matrix_chars)]
                    drops[x] += 1
                raw = "\n".join("".join(r) for r in grid)
                active_palette = "matrix" if palette == "cyber" else palette
            else:
                raw = render_plasma_frame(width, height, elapsed)
                active_palette = palette

            colored, plain = colorize_ascii(raw, palette=active_palette, use_color=use_color)
            frame_text = colored if use_color else plain

            remaining = max(0.0, duration - elapsed)
            footer = colorize_line(
                f"  BroTimer Vibe ({theme})  |  {remaining:0.1f}s left  |  Ctrl+C to stop",
                245,
                use_color=use_color,
            )
            sys.stdout.write("\x1b[H" + frame_text + "\n" + footer + "\x1b[K")
            sys.stdout.flush()

            spent = time.monotonic() - now
            if spent < frame_delay:
                time.sleep(frame_delay - spent)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[?25h\x1b[2J\x1b[H")
        sys.stdout.flush()


def play_completion_burst(palette: str = "sunset", use_color: bool = True) -> None:
    """Play a brief 1.8-second celebration animation when a timer finishes."""
    if not sys.stdout.isatty():
        print("\n".join(DONE_ART))
        return

    banner = "\n".join(DONE_ART)
    frames = 14
    sys.stdout.write("\x1b[?25l")
    sys.stdout.flush()
    try:
        for i in range(frames):
            spark = "  " + ("* . + * . + " * 4)[i % 4 : i % 4 + 44]
            art_block = f"{spark}\n{banner}\n{spark}"
            pal = "rainbow" if i % 2 == 0 else palette
            colored, plain = colorize_ascii(art_block, palette=pal, use_color=use_color)
            sys.stdout.write("\x1b[H\x1b[2J" + (colored if use_color else plain) + "\n")
            sys.stdout.flush()
            time.sleep(0.12)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[?25h")
        sys.stdout.flush()
