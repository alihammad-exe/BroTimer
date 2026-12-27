# -*- coding: utf-8 -*-
"""BroTimer — Zero-dependency terminal timer with custom ASCII art & animations."""

import argparse
import sys
from typing import List, Optional

from bro_anim import STATIC_POSTER_FRAME, run_vibe_animation
from bro_art import (
    BROTIMER_BANNER,
    FONT_NAMES,
    THEME_NAMES,
    colorize_ascii,
    colorize_line,
    render_big_text,
    supports_color,
)
from bro_timer import (
    PRESETS,
    TWO_STEP_BREAKS,
    format_hms,
    parse_duration,
    run_pomodoro_cycle,
    run_timer_session,
    seconds_until_clock,
)


def print_banner(theme: str, use_color: bool) -> None:
    raw = "\n".join(BROTIMER_BANNER)
    colored, plain = colorize_ascii(raw, palette=theme, use_color=use_color)
    print(colored if use_color else plain)


def interactive_menu(
    font: str = "cyber",
    theme: str = "cyber",
    alarm: bool = True,
    use_color: bool = True,
) -> None:
    """Interactive terminal dashboard for BroTimer."""
    while True:
        if sys.stdout.isatty():
            sys.stdout.write("\x1b[H\x1b[2J")
            sys.stdout.flush()
        print_banner(theme=theme, use_color=use_color)
        print(
            colorize_line(
                f"  Theme: {theme}   Font: {font}   Alarm: {'ON' if alarm else 'OFF'}",
                245,
                use_color=use_color,
            )
        )
        print()
        print("  [1] Quick Countdown   (e.g. 5m, 1h30m, 90s, 02:30)")
        print("  [2] Stopwatch         (count-up live)")
        print("  [3] Pomodoro Cycle    (4 x 25m focus + breaks)")
        print("  [4] Presets           (tea, eggs, 52-17, power-nap...)")
        print("  [5] Target Clock      (countdown until HH:MM)")
        print("  [6] Vibe Mode         (ASCII terminal animation)")
        print("  [7] Cycle Theme/Font/Alarm")
        print("  [0] Exit")
        print()

        try:
            choice = input("  brotimer> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nSee ya!")
            return

        if choice == "0" or choice.lower() in ("q", "quit", "exit"):
            print("See ya!")
            return
        elif choice == "1":
            expr = input("  Duration (e.g. 5m, 90s, 01:30): ").strip()
            secs = parse_duration(expr)
            if secs is None or secs <= 0:
                input("  Invalid duration. Press Enter...")
                continue
            msg = input("  Label (optional): ").strip() or f"Countdown {format_hms(secs)}"
            run_timer_session(
                secs, mode="countdown", label=msg, font=font, theme=theme, alarm=alarm, use_color=use_color
            )
            input("\n  Press Enter to return to menu...")
        elif choice == "2":
            run_timer_session(
                0, mode="stopwatch", label="Stopwatch", font=font, theme=theme, alarm=False, use_color=use_color
            )
        elif choice == "3":
            run_pomodoro_cycle(font=font, theme=theme, alarm=alarm, use_color=use_color)
            input("\n  Pomodoro finished! Press Enter...")
        elif choice == "4":
            names = sorted(PRESETS.keys())
            print("\n  Available Presets:")
            for idx, name in enumerate(names, 1):
                _, desc, cat = PRESETS[name]
                print(f"   {idx:2d}. {name:<14} [{cat}] {desc}")
            pick = input("\n  Enter preset number or name: ").strip().lower()
            selected = None
            if pick.isdigit() and 1 <= int(pick) <= len(names):
                selected = names[int(pick) - 1]
            elif pick in PRESETS:
                selected = pick
            if not selected:
                input("  Unknown preset. Press Enter...")
                continue
            secs, desc, _ = PRESETS[selected]
            res = run_timer_session(
                secs, mode="countdown", label=desc, font=font, theme=theme, alarm=alarm, use_color=use_color
            )
            if res == "done" and selected in TWO_STEP_BREAKS:
                b_secs, b_desc = TWO_STEP_BREAKS[selected]
                input(f"\n  Press Enter to start {b_desc}...")
                run_timer_session(
                    b_secs, mode="countdown", label=b_desc, font=font, theme="matrix", alarm=alarm, use_color=use_color
                )
            else:
                input("\n  Press Enter to return to menu...")
        elif choice == "5":
            target = input("  Target time (HH:MM or HH:MM:SS): ").strip()
            secs = seconds_until_clock(target)
            if secs is None:
                input("  Invalid clock time. Press Enter...")
                continue
            run_timer_session(
                secs, mode="countdown", label=f"Until {target}", font=font, theme=theme, alarm=alarm, use_color=use_color
            )
            input("\n  Press Enter to return to menu...")
        elif choice == "6":
            v_theme = input("  Animation [plasma/matrix] (default plasma): ").strip().lower() or "plasma"
            run_vibe_animation(theme=v_theme, palette=theme, duration=5.0, use_color=use_color)
        elif choice == "7":
            sub = input("  Cycle [t]heme, [f]ont, or [a]larm? ").strip().lower()
            if sub == "t":
                theme = THEME_NAMES[(THEME_NAMES.index(theme) + 1) % len(THEME_NAMES)]
            elif sub == "f":
                font = FONT_NAMES[(FONT_NAMES.index(font) + 1) % len(FONT_NAMES)]
            elif sub == "a":
                alarm = not alarm


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="brotimer",
        description="BroTimer: Zero-dependency terminal timer with custom ASCII art & animations.",
        epilog="Examples:\n"
        "  python brotimer.py                 # Interactive launcher\n"
        "  python brotimer.py 5m              # 5-minute countdown\n"
        "  python brotimer.py stopwatch       # Live stopwatch\n"
        "  python brotimer.py pomodoro        # 4-round Pomodoro\n"
        "  python brotimer.py preset tea-bag  # Run a preset\n"
        "  python brotimer.py at 18:30        # Countdown to 18:30\n"
        "  python brotimer.py vibe            # ASCII animation demo\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("target", nargs="?", help="Duration (5m, 90s, 02:30) or command (stopwatch, pomodoro, preset, at, vibe)")
    parser.add_argument("extra", nargs="?", help="Preset name or target clock time (HH:MM)")
    parser.add_argument("-m", "--message", default="", help="Custom timer label")
    parser.add_argument("-f", "--font", choices=FONT_NAMES, default="cyber", help="ASCII digit font")
    parser.add_argument("-t", "--theme", choices=THEME_NAMES, default="cyber", help="ANSI color theme")
    parser.add_argument("--no-alarm", action="store_true", help="Disable completion sound")
    parser.add_argument("--overtime", action="store_true", help="Keep counting into +overtime after 00:00")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI colors (also honors NO_COLOR)")
    parser.add_argument("--anim-theme", choices=["plasma", "matrix"], default="plasma", help="Vibe animation style")
    parser.add_argument("--seconds", type=float, default=5.0, help="Vibe animation duration in seconds")
    parser.add_argument("--poster", action="store_true", help="Print ASCII-only static poster frame and exit")
    parser.add_argument("--preview-fonts", action="store_true", help="Preview all built-in ASCII fonts and exit")
    return parser


def main(argv: Optional[List[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    use_color = supports_color(no_color_flag=args.no_color)
    alarm = not args.no_alarm

    if args.poster:
        print(STATIC_POSTER_FRAME)
        return

    if args.preview_fonts:
        for fname in FONT_NAMES:
            print(f"--- Font: {fname} ---")
            art = render_big_text("12:34:56", font_name=fname)
            colored, plain = colorize_ascii(art, palette=args.theme, use_color=use_color)
            print(colored if use_color else plain)
            print()
        return

    if not args.target:
        interactive_menu(font=args.font, theme=args.theme, alarm=alarm, use_color=use_color)
        return

    cmd = args.target.lower()
    if cmd == "stopwatch":
        run_timer_session(
            0, mode="stopwatch", label=args.message or "Stopwatch",
            font=args.font, theme=args.theme, alarm=False, use_color=use_color,
        )
    elif cmd == "pomodoro":
        run_pomodoro_cycle(font=args.font, theme=args.theme, alarm=alarm, use_color=use_color)
    elif cmd == "vibe":
        run_vibe_animation(
            theme=args.anim_theme, palette=args.theme, duration=args.seconds, use_color=use_color
        )
    elif cmd == "preset":
        if not args.extra or args.extra.lower() not in PRESETS:
            print("Available presets:")
            for name in sorted(PRESETS):
                _, desc, cat = PRESETS[name]
                print(f"  {name:<14} [{cat}] {desc}")
            return
        secs, desc, _ = PRESETS[args.extra.lower()]
        run_timer_session(
            secs, mode="countdown", label=args.message or desc,
            font=args.font, theme=args.theme, alarm=alarm, overtime=args.overtime, use_color=use_color,
        )
    elif cmd == "at":
        if not args.extra:
            print("Usage: python brotimer.py at HH:MM")
            return
        secs = seconds_until_clock(args.extra)
        if secs is None:
            print("Invalid clock time. Use HH:MM or HH:MM:SS.")
            return
        run_timer_session(
            secs, mode="countdown", label=args.message or f"Until {args.extra}",
            font=args.font, theme=args.theme, alarm=alarm, overtime=args.overtime, use_color=use_color,
        )
    else:
        secs = parse_duration(args.target)
        if secs is None:
            print(f"Unknown command or invalid duration: '{args.target}'")
            parser.print_help()
            return
        run_timer_session(
            secs, mode="countdown", label=args.message or f"Countdown {format_hms(secs)}",
            font=args.font, theme=args.theme, alarm=alarm, overtime=args.overtime, use_color=use_color,
        )


if __name__ == "__main__":
    main()
