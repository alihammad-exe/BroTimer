# -*- coding: utf-8 -*-
"""BroTimer ASCII art fonts, banners, and ANSI 256 colorizer (zero dependencies)."""

import os
import re
import sys
from typing import Dict, List, Tuple

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")

# Palettes in ANSI 256 color codes
PALETTES: Dict[str, List[int]] = {
    "cyber": [51, 45, 39, 33, 69, 105, 141, 177, 213, 207],
    "sunset": [226, 220, 214, 208, 202, 196, 197, 198, 199, 205],
    "matrix": [22, 28, 34, 40, 46, 82, 118, 154, 118, 82],
    "ocean": [17, 18, 19, 20, 21, 27, 33, 39, 45, 51],
    "rainbow": [196, 208, 226, 46, 51, 21, 93, 201],
    "mono": [],
}

THEME_NAMES = ["cyber", "sunset", "matrix", "ocean", "rainbow", "mono"]

BROTIMER_BANNER = [
    r" ____  ____   ___ _____ ___ __  __ _____ ____  ",
    r"| __ )|  _ \ / _ \_   _|_ _|  \/  | ____|  _ \ ",
    r"|  _ \| |_) | | | || |  | || |\/| |  _| | |_) |",
    r"| |_) |  _ <| |_| || |  | || |  | | |___|  _ < ",
    r"|____/|_| \_\\___/ |_| |___|_|  |_|_____|_| \_\\",
]

DONE_ART = [
    r"  _____ ___ __  __ _____ _   _   _ ____  _ ",
    r" |_   _|_ _|  \/  | ____| | | | | |  _ \| |",
    r"   | |  | || |\/| |  _| | | | | | | |_) | |",
    r"   | |  | || |  | | |___| |_| |_| |  __/|_|",
    r"   |_| |___|_|  |_|_____|\___/\___/|_|   (_)",
]

# 4 custom built-in ASCII digit fonts (0-9, :, +, -)
FONTS: Dict[str, Dict[str, List[str]]] = {
    "block": {
        "0": [" ███ ", "█   █", "█   █", "█   █", " ███ "],
        "1": ["  █  ", " ██  ", "  █  ", "  █  ", "█████"],
        "2": ["████ ", "    █", " ███ ", "█    ", "█████"],
        "3": ["████ ", "    █", " ███ ", "    █", "████ "],
        "4": ["█   █", "█   █", "█████", "    █", "    █"],
        "5": ["█████", "█    ", "████ ", "    █", "████ "],
        "6": [" ███ ", "█    ", "████ ", "█   █", " ███ "],
        "7": ["█████", "    █", "   █ ", "  █  ", "  █  "],
        "8": [" ███ ", "█   █", " ███ ", "█   █", " ███ "],
        "9": [" ███ ", "█   █", " ████", "    █", " ███ "],
        ":": ["   ", " █ ", "   ", " █ ", "   "],
        "+": ["     ", "  █  ", "█████", "  █  ", "     "],
        "-": ["     ", "     ", "█████", "     ", "     "],
        " ": ["  ", "  ", "  ", "  ", "  "],
    },
    "cyber": {
        "0": ["╔═══╗", "║╔═╗║", "║║ ║║", "║╚═╝║", "╚═══╝"],
        "1": [" ╔╗  ", "╔╝║  ", "  ║  ", "  ║  ", "╔═╩═╗"],
        "2": ["╔═══╗", "╚══╗║", "╔══╝║", "║╔══╝", "╚═══╝"],
        "3": ["╔═══╗", "╚══╗║", " ╔═╝║", "╚══╗║", "╔═══╝"],
        "4": ["╔╗ ╔╗", "║║ ║║", "║╚═╝║", "╚══╗║", "   ╚╝"],
        "5": ["╔═══╗", "║╔══╝", "║╚══╗", "╚══╗║", "╔═══╝"],
        "6": ["╔═══╗", "║╔══╝", "║╚══╗", "║╔═╗║", "╚═══╝"],
        "7": ["╔═══╗", "╚═╗╔╝", "  ║║ ", "  ║║ ", "  ╚╝ "],
        "8": ["╔═══╗", "║╔═╗║", "╠╬═╬╣", "║╚═╝║", "╚═══╝"],
        "9": ["╔═══╗", "║╔═╗║", "╚══╣║", "╔══╝║", "╚═══╝"],
        ":": ["   ", " ◈ ", "   ", " ◈ ", "   "],
        "+": ["     ", "  ║  ", "══╬══", "  ║  ", "     "],
        "-": ["     ", "     ", "═════", "     ", "     "],
        " ": ["  ", "  ", "  ", "  ", "  "],
    },
    "lean": {
        "0": ["  ___  ", " / _ \\ ", "| | | |", "| |_| |", " \\___/ "],
        "1": ["  __ ", " /_ |", "  | |", "  | |", "  |_|"],
        "2": [" ___  ", "|__ \\ ", "   ) |", "  / / ", " /___|"],
        "3": [" ____ ", "|___ \\", "  __) |", " |__ <", "|____/"],
        "4": [" _  _  ", "| || | ", "| || |_", "|__   _|", "   |_| "],
        "5": [" _____ ", "| ____|", "| |__  ", "|___ \\ ", "|____/ "],
        "6": ["  __   ", " / /_  ", "| '_ \\ ", "| (_) |", " \\___/ "],
        "7": [" ______ ", "|____  |", "    / / ", "   / /  ", "  /_/   "],
        "8": ["  ___  ", " ( _ ) ", " / _ \\ ", "| (_) |", " \\___/ "],
        "9": ["  ___  ", " / _ \\ ", "| (_) |", " \\__, |", "   /_/ "],
        ":": ["   ", " _ ", "(_)", " _ ", "(_)"],
        "+": ["     ", "  _  ", "_|_|_", " |_| ", "     "],
        "-": ["     ", "     ", "_____", "     ", "     "],
        " ": ["  ", "  ", "  ", "  ", "  "],
    },
    "mini": {
        "0": ["┌─┐", "│ │", "└─┘"],
        "1": [" ┐ ", " │ ", " ┴ "],
        "2": ["┌─┐", "┌─┘", "└─┘"],
        "3": ["┌─┐", " ─┤", "└─┘"],
        "4": ["┐ ┐", "└─┤", "  ┘"],
        "5": ["┌─┐", "└─┐", "└─┘"],
        "6": ["┌─┐", "├─┐", "└─┘"],
        "7": ["┌─┐", "  │", "  │"],
        "8": ["┌─┐", "├─┤", "└─┘"],
        "9": ["┌─┐", "└─┤", "└─┘"],
        ":": [" ", "·", "·"],
        "+": ["   ", "─┼─", "   "],
        "-": ["   ", "───", "   "],
        " ": [" ", " ", " "],
    },
}

FONT_NAMES = list(FONTS.keys())


def supports_color(no_color_flag: bool = False) -> bool:
    """Return True if ANSI color output should be enabled."""
    if no_color_flag:
        return False
    if os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    return sys.stdout.isatty()


def strip_ansi(text: str) -> str:
    """Return plain-text fallback by stripping ANSI escape codes."""
    return ANSI_RE.sub("", text)


def render_big_text(text: str, font_name: str = "cyber") -> str:
    """Render time string (e.g. '05:20') using one of the built-in ASCII fonts."""
    font = FONTS.get(font_name, FONTS["cyber"])
    height = len(font["0"])
    rows = [""] * height
    for ch in text:
        glyph = font.get(ch, font[" "])
        # Normalize glyph line widths within the same character
        width = max(len(line) for line in glyph)
        for r in range(height):
            rows[r] += glyph[r].ljust(width) + " "
    return "\n".join(line.rstrip() for line in rows)


def colorize_ascii(
    text: str,
    palette: str = "cyber",
    direction: str = "leftToRight",
    use_color: bool = True,
) -> Tuple[str, str]:
    """
    Apply alignment-safe ANSI 256 gradient to non-space characters only.

    Returns (coloredText, plainTextFallback).
    """
    plain_text = strip_ansi(text)
    codes = PALETTES.get(palette, PALETTES["cyber"])
    if not use_color or not codes or palette == "mono":
        return plain_text, plain_text

    lines = plain_text.splitlines()
    if not lines:
        return plain_text, plain_text

    max_cols = max((len(line) for line in lines), default=1) or 1
    total_rows = len(lines) or 1
    out_lines: List[str] = []

    for r_idx, line in enumerate(lines):
        out_chars: List[str] = []
        for c_idx, ch in enumerate(line):
            if ch == " ":
                # Alignment-safe rule: never colorize spaces
                out_chars.append(" ")
                continue
            if direction == "topToBottom":
                ratio = r_idx / max(1, total_rows - 1)
            else:
                ratio = c_idx / max(1, max_cols - 1)
            color_idx = min(len(codes) - 1, int(ratio * len(codes)))
            out_chars.append(f"\x1b[38;5;{codes[color_idx]}m{ch}")
        if out_chars:
            out_chars.append("\x1b[0m")
        out_lines.append("".join(out_chars))

    return "\n".join(out_lines), plain_text


def colorize_line(text: str, color_code: int, use_color: bool = True) -> str:
    """Colorize a single informational line if color is enabled."""
    if not use_color:
        return text
    return f"\x1b[38;5;{color_code}m{text}\x1b[0m"
