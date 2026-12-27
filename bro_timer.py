# -*- coding: utf-8 -*-
"""BroTimer core timer engine (zero external dependencies)."""

import datetime
import os
import re
import shutil
import sys
import time
from typing import Dict, Optional, Tuple

from bro_anim import play_completion_burst
from bro_art import (
    FONT_NAMES,
    THEME_NAMES,
    colorize_ascii,
    colorize_line,
    render_big_text,
)

# Presets inspired by mytimer, organized for quick interactive selection
PRESETS: Dict[str, Tuple[int, str, str]] = {
    "pomodoro": (25 * 60, "Pomodoro Focus (25m)", "focus"),
    "52-17": (52 * 60, "52/17 Deep Work (52m)", "focus"),
    "112-26": (112 * 60, "112/26 Ultra Block (112m)", "focus"),
    "animedoro": (40 * 60, "Animedoro Sprint (40m)", "focus"),
    "short-break": (5 * 60, "Short Break (5m)", "break"),
    "coffee-break": (10 * 60, "Coffee Break (10m)", "break"),
    "long-break": (30 * 60, "Long Break (30m)", "break"),
    "power-nap": (20 * 60, "Power Nap (20m)", "break"),
    "meditation": (20 * 60, "Meditation (20m)", "break"),
    "eye-break": (2 * 60, "20-20-20 Eye Break (2m)", "break"),
    "tea-bag": (2 * 60, "Tea Bag Steep (2m)", "kitchen"),
    "green-tea": (3 * 60, "Green Tea (3m, 75-85C)", "kitchen"),
    "black-tea": (5 * 60, "Black Tea (5m, 95C)", "kitchen"),
    "french-press": (4 * 60, "French Press Coffee (4m)", "kitchen"),
    "soft-egg": (5 * 60, "Soft-Boiled Egg (5m)", "kitchen"),
    "hard-egg": (10 * 60, "Hard-Boiled Egg (10m)", "kitchen"),
    "pasta": (8 * 60, "Pasta Al Dente (8m)", "kitchen"),
    "noodle": (3 * 60, "Instant Noodles (3m)", "kitchen"),
    "pizza": (12 * 60, "Pizza Baking (12m)", "kitchen"),
}

TWO_STEP_BREAKS: Dict[str, Tuple[int, str]] = {
    "52-17": (17 * 60, "52/17 Break (17m)"),
    "112-26": (26 * 60, "112/26 Break (26m)"),
    "animedoro": (20 * 60, "Animedoro Break (20m)"),
}


def parse_duration(expr: str) -> Optional[int]:
    """
    Parse human duration strings into total seconds.

    Supports: '90', '90s', '5m', '1h30m', '1h2m3s', '05:30', '1:02:03'.
    """
    s = expr.strip().lower()
    if not s:
        return None

    if ":" in s:
        parts = s.split(":")
        if not all(p.isdigit() for p in parts) or len(parts) not in (2, 3):
            return None
        nums = [int(p) for p in parts]
        if len(nums) == 2:
            return nums[0] * 60 + nums[1]
        return nums[0] * 3600 + nums[1] * 60 + nums[2]

    if s.isdigit():
        return int(s)

    pattern = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", s)
    if not pattern or not any(pattern.groups()):
        return None
    h = int(pattern.group(1) or 0)
    m = int(pattern.group(2) or 0)
    sec = int(pattern.group(3) or 0)
    return h * 3600 + m * 60 + sec


def format_hms(total_seconds: int, show_hours: bool = True) -> str:
    """Format seconds as HH:MM:SS or MM:SS."""
    sign = "-" if total_seconds < 0 else ""
    total = abs(int(total_seconds))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if show_hours or h > 0:
        return f"{sign}{h:02d}:{m:02d}:{s:02d}"
    return f"{sign}{m:02d}:{s:02d}"


def seconds_until_clock(target_str: str) -> Optional[int]:
    """Compute seconds from now until HH:MM or HH:MM:SS today (or tomorrow)."""
    parts = target_str.strip().split(":")
    if len(parts) not in (2, 3) or not all(p.isdigit() for p in parts):
        return None
    h, m = int(parts[0]), int(parts[1])
    s = int(parts[2]) if len(parts) == 3 else 0
    if not (0 <= h < 24 and 0 <= m < 60 and 0 <= s < 60):
        return None
    now = datetime.datetime.now()
    target = now.replace(hour=h, minute=m, second=s, microsecond=0)
    if target <= now:
        target += datetime.timedelta(days=1)
    return int((target - now).total_seconds())


def play_alarm_sound(tone: int = 1, repeat: int = 1) -> None:
    """Play a .wav tone from sounds/ using stdlib winsound, or bell fallback."""
    sound_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "sounds", f"{tone}.wav"
    )
    if sys.platform == "win32" and os.path.isfile(sound_path):
        try:
            import winsound

            for _ in range(max(1, repeat)):
                winsound.PlaySound(sound_path, winsound.SND_FILENAME)
            return
        except Exception:
            pass
    # Cross-platform zero-dependency fallback
    for _ in range(max(1, repeat)):
        sys.stdout.write("\a")
        sys.stdout.flush()
        time.sleep(0.25)


class _KeyReader:
    """Cross-platform non-blocking single-key reader using stdlib only."""

    def __init__(self) -> None:
        self._is_win = sys.platform == "win32"
        self._posix_fd = None
        self._old_term = None

    def __enter__(self) -> "_KeyReader":
        if not sys.stdin.isatty():
            return self
        if not self._is_win:
            import termios
            import tty

            self._posix_fd = sys.stdin.fileno()
            self._old_term = termios.tcgetattr(self._posix_fd)
            tty.setcbreak(self._posix_fd)
        return self

    def __exit__(self, *args) -> None:
        if not self._is_win and self._old_term is not None and self._posix_fd is not None:
            import termios

            termios.tcsetattr(self._posix_fd, termios.TCSADRAIN, self._old_term)

    def read_key(self) -> Optional[str]:
        if not sys.stdin.isatty():
            return None
        if self._is_win:
            import msvcrt

            if msvcrt.kbhit():
                ch = msvcrt.getwch()
                return ch.lower()
            return None
        import select

        if self._posix_fd is None:
            return None
        ready, _, _ = select.select([sys.stdin], [], [], 0)
        if ready:
            return sys.stdin.read(1).lower()
        return None


def _progress_bar(ratio: float, width: int = 34) -> str:
    ratio = max(0.0, min(1.0, ratio))
    filled = round(ratio * width)
    return "[" + "#" * filled + "." * (width - filled) + f"] {int(ratio * 100):3d}%"


def _pulse_bar(tick: int, width: int = 34) -> str:
    pos = tick % width
    chars = ["."] * width
    for offset in range(4):
        chars[(pos + offset) % width] = "="
    return "[" + "".join(chars) + "] LIVE"


def run_timer_session(
    total_seconds: int = 0,
    mode: str = "countdown",
    label: str = "BroTimer",
    font: str = "cyber",
    theme: str = "cyber",
    alarm: bool = True,
    tone: int = 1,
    overtime: bool = False,
    use_color: bool = True,
) -> str:
    """
    Run an interactive countdown or stopwatch session.

    Returns 'done', 'quit', or 'interrupted'.
    """
    is_tty = sys.stdout.isatty()
    if mode == "countdown" and total_seconds <= 0:
        print("Duration must be greater than 0 seconds.")
        return "quit"

    # Non-interactive fallback: simple line output without ANSI cursor loops
    if not is_tty:
        print(f"[{mode.upper()}] {label} ({format_hms(total_seconds)})")
        return "done"

    cur_font = font if font in FONT_NAMES else "cyber"
    cur_theme = theme if theme in THEME_NAMES else "cyber"
    paused = False
    elapsed = 0.0
    last_tick = time.monotonic()
    frame_idx = 0

    sys.stdout.write("\x1b[?25l\x1b[2J")
    sys.stdout.flush()

    try:
        with _KeyReader() as keys:
            while True:
                now = time.monotonic()
                dt = now - last_tick
                last_tick = now
                if not paused:
                    elapsed += dt

                key = keys.read_key()
                if key == "q":
                    return "quit"
                if key == " ":
                    paused = not paused
                elif key == "r":
                    elapsed = 0.0
                    paused = False
                elif key == "t":
                    cur_theme = THEME_NAMES[(THEME_NAMES.index(cur_theme) + 1) % len(THEME_NAMES)]
                elif key == "f":
                    cur_font = FONT_NAMES[(FONT_NAMES.index(cur_font) + 1) % len(FONT_NAMES)]

                if mode == "countdown":
                    remaining = int(round(total_seconds - elapsed))
                    if remaining <= 0 and not overtime:
                        break
                    display_secs = remaining
                    show_hours = total_seconds >= 3600 or abs(remaining) >= 3600
                    bar = _progress_bar(elapsed / total_seconds) if remaining > 0 else "[OVERTIME]"
                    if remaining < 0:
                        time_str = "+" + format_hms(abs(remaining), show_hours=show_hours)
                    else:
                        time_str = format_hms(display_secs, show_hours=show_hours)
                else:
                    display_secs = int(elapsed)
                    show_hours = display_secs >= 3600
                    time_str = format_hms(display_secs, show_hours=show_hours)
                    bar = _pulse_bar(frame_idx)

                big_clock = render_big_text(time_str, font_name=cur_font)
                colored_clock, plain_clock = colorize_ascii(
                    big_clock, palette=cur_theme, use_color=use_color
                )
                clock_out = colored_clock if use_color else plain_clock

                cols = shutil.get_terminal_size((80, 24)).columns
                pad = max(0, (cols - max((len(l) for l in plain_clock.splitlines()), default=20)) // 2)
                indent = " " * pad
                indented_clock = "\n".join(indent + line for line in clock_out.splitlines())

                now_wall = datetime.datetime.now().strftime("%H:%M:%S  %a %b %d")
                status_tag = " [PAUSED]" if paused else ""
                header = colorize_line(
                    f"  BROTIMER // {label}{status_tag}    |    {now_wall}",
                    39 if cur_theme != "mono" else 250,
                    use_color=use_color,
                )
                bar_line = colorize_line(f"  {bar}", 214 if paused else 46, use_color=use_color)
                controls = colorize_line(
                    f"  [Space] {'Resume' if paused else 'Pause'}   [R] Reset   [T] Theme:{cur_theme}   [F] Font:{cur_font}   [Q] Quit",
                    245,
                    use_color=use_color,
                )

                screen = (
                    "\x1b[H\x1b[2J\n"
                    + header
                    + "\n\n"
                    + indented_clock
                    + "\n\n"
                    + indent
                    + bar_line.strip()
                    + "\n\n"
                    + controls
                    + "\n"
                )
                sys.stdout.write(screen)
                sys.stdout.flush()

                frame_idx += 1
                time.sleep(0.15)
    except KeyboardInterrupt:
        return "interrupted"
    finally:
        sys.stdout.write("\x1b[?25h")
        sys.stdout.flush()

    play_completion_burst(palette=cur_theme, use_color=use_color)
    if alarm:
        play_alarm_sound(tone=tone, repeat=1)
    return "done"


def run_pomodoro_cycle(
    font: str = "cyber",
    theme: str = "cyber",
    alarm: bool = True,
    use_color: bool = True,
) -> None:
    """Run a 4-round Pomodoro cycle (25m work / 5m short / 15m long break)."""
    for rnd in range(1, 5):
        res = run_timer_session(
            25 * 60,
            mode="countdown",
            label=f"Pomodoro Work {rnd}/4",
            font=font,
            theme=theme,
            alarm=alarm,
            use_color=use_color,
        )
        if res != "done":
            return
        if rnd < 4:
            input("\nPress Enter to start 5m Short Break (or Ctrl+C to stop)...")
            res = run_timer_session(
                5 * 60,
                mode="countdown",
                label=f"Short Break {rnd}/3",
                font=font,
                theme="matrix",
                alarm=alarm,
                use_color=use_color,
            )
            if res != "done":
                return
            input("\nPress Enter to start next Work round...")
        else:
            input("\nPress Enter to start 15m Long Break...")
            run_timer_session(
                15 * 60,
                mode="countdown",
                label="Pomodoro Long Break",
                font=font,
                theme="ocean",
                alarm=alarm,
                use_color=use_color,
            )
