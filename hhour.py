#!/usr/bin/env python3
"""h-hour: a full-screen terminal countdown to a target time.

Like a D-day counter, but in hours: "H-3" means three hours to go.

Usage:
    h-hour 18:30                 # today at 18:30 (tomorrow if already past)
    h-hour 18:30:15
    h-hour "2026-12-31 23:59"
    h-hour +90m                  # relative: 90 minutes from now
    h-hour +1h30m -t "Launch"    # with a title
"""

from __future__ import annotations

import argparse
import curses
import locale
import re
import sys
import time
import unicodedata
from datetime import datetime, timedelta

__version__ = "0.1.0"

# 5x5 bitmap font. '#' is a filled pixel.
FONT = {
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", "###", "..#", "###"],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "5": ["###", "#..", "###", "..#", "###"],
    "6": ["###", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", "..#", "..#", "..#"],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"],
    ":": [".", "#", ".", "#", "."],
    "-": ["...", "...", "###", "...", "..."],
    "+": ["...", ".#.", "###", ".#.", "..."],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "O": ["###", "#.#", "#.#", "#.#", "###"],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    " ": ["..", "..", "..", "..", ".."],
}
GLYPH_ROWS = 5
GAP = 1  # empty pixel columns between glyphs


# ---------------------------------------------------------------- parsing

_REL_RE = re.compile(r"^\+(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$")
_ABS_FORMATS = (
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%dT%H:%M",
    "%m-%d %H:%M",
    "%m/%d %H:%M",
)
_TIME_FORMATS = ("%H:%M:%S", "%H:%M")


def parse_target(text: str, now: datetime | None = None) -> datetime:
    """Turn user input into an absolute datetime in local time."""
    now = now or datetime.now()
    s = text.strip()

    m = _REL_RE.match(s.lower())
    if m and any(m.groups()):
        d, h, mi, se = (int(g) if g else 0 for g in m.groups())
        return now + timedelta(days=d, hours=h, minutes=mi, seconds=se)

    for fmt in _TIME_FORMATS:
        try:
            t = datetime.strptime(s, fmt).time()
        except ValueError:
            continue
        target = datetime.combine(now.date(), t)
        if target <= now:
            target += timedelta(days=1)
        return target

    for fmt in _ABS_FORMATS:
        try:
            target = datetime.strptime(s, fmt)
        except ValueError:
            continue
        if "%Y" not in fmt:
            target = target.replace(year=now.year)
            if target <= now:
                target = target.replace(year=now.year + 1)
        return target

    raise ValueError(
        f"Can't understand '{text}'. Try 18:30, '2026-12-31 23:59' or +1h30m."
    )


# ---------------------------------------------------------------- rendering

def fmt_hm(minutes: int) -> str:
    h, m = divmod(minutes, 60)
    return f"{h:02d}:{m:02d}"


def fmt_hms(seconds: int) -> str:
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def big_lines(text: str, scale: int) -> list[str]:
    """Render text with FONT. Each pixel is 2*scale cols by scale rows."""
    rows = []
    for r in range(GLYPH_ROWS):
        line = ""
        for i, ch in enumerate(text):
            glyph = FONT.get(ch, FONT[" "])
            if i:
                line += " " * (GAP * 2 * scale)
            line += "".join(("█" if p == "#" else " ") * (2 * scale) for p in glyph[r])
        rows.extend([line] * scale)
    return rows


def big_width(text: str, scale: int) -> int:
    px = sum(len(FONT.get(c, FONT[" "])[0]) for c in text) + GAP * (len(text) - 1)
    return px * 2 * scale


def pick_scale(text: str, max_w: int, max_h: int) -> int:
    scale = 0
    while big_width(text, scale + 1) <= max_w and GLYPH_ROWS * (scale + 1) <= max_h:
        scale += 1
    return scale  # 0 means "doesn't fit, use plain text"


def put(win, y: int, x: int, text: str, attr: int = 0) -> None:
    h, w = win.getmaxyx()
    if y < 0 or y >= h or x >= w:
        return
    if x < 0:
        text, x = text[-x:], 0
    text = text[: max(0, w - x - (1 if y == h - 1 else 0))]
    try:
        win.addstr(y, x, text, attr)
    except curses.error:
        pass


def display_width(text: str) -> int:
    """Terminal columns used by text (CJK and other wide chars take 2)."""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def put_center(win, y: int, text: str, attr: int = 0) -> None:
    w = win.getmaxyx()[1]
    put(win, y, max(0, (w - display_width(text)) // 2), text, attr)


def put_pixels(win, y: int, line: str, attr: int) -> None:
    """Draw a big_lines row as reverse-video spaces.

    Filled cells become solid background color, so there are no gaps from
    the font's line spacing like there are with the full block glyph.
    """
    w = win.getmaxyx()[1]
    x0 = max(0, (w - len(line)) // 2)
    for m in re.finditer("█+", line):
        put(win, y, x0 + m.start(), " " * len(m.group()), attr | curses.A_REVERSE)


def progress_bar(width: int, frac: float) -> str:
    frac = min(1.0, max(0.0, frac))
    filled = int(round(width * frac))
    return "█" * filled + "░" * (width - filled)


def draw(
    win, target: datetime, start: datetime, title: str | None, show_seconds: bool = True
) -> None:
    now = datetime.now()
    remaining = (target - now).total_seconds()
    passed = remaining <= 0
    secs = int(-remaining) if passed else int(remaining + 0.999)  # ceil while counting down

    if passed:
        tag = "H-HOUR" if secs < 60 and secs % 2 == 0 else f"H+{secs // 3600}"
        clock = "+" + (fmt_hms(secs) if show_seconds else fmt_hm(secs // 60))
    elif show_seconds:
        tag = f"H-{secs // 3600}"
        clock = fmt_hms(secs)
    else:
        # Round up to the minute so the clock reads 00:00 exactly at the target,
        # and derive H-N from the shown value so the two never disagree.
        mins = (secs + 59) // 60
        tag = f"H-{mins // 60}"
        clock = fmt_hm(mins)

    color_attr = curses.A_BOLD
    if curses.has_colors():
        if passed:
            color_attr |= curses.color_pair(3)
        elif secs <= 60:
            color_attr |= curses.color_pair(3)
        elif secs <= 600:
            color_attr |= curses.color_pair(2)
        else:
            color_attr |= curses.color_pair(1)

    win.erase()
    h, w = win.getmaxyx()

    # Layout: title / big tag / big clock / target line / progress / hint
    usable_h = h - 6
    clock_scale = pick_scale(clock, w - 4, max(1, usable_h * 3 // 5))
    tag_scale = max(1, clock_scale // 2) if clock_scale else 0
    if tag_scale and big_width(tag, tag_scale) > w - 4:
        tag_scale = pick_scale(tag, w - 4, GLYPH_ROWS)

    blocks: list[tuple[list[str], int, bool]] = []  # (lines, attr, is_pixels)
    if title:
        blocks.append(([title], curses.A_BOLD, False))
    if tag_scale:
        blocks.append((big_lines(tag, tag_scale), color_attr, True))
    else:
        blocks.append(([tag], color_attr, False))
    if clock_scale:
        blocks.append((big_lines(clock, clock_scale), color_attr, True))
    else:
        blocks.append(([clock], color_attr, False))

    target_label = target.strftime("%Y-%m-%d %a %H:%M:%S" if show_seconds else "%Y-%m-%d %a %H:%M")
    blocks.append(([f"→ {target_label}"], curses.A_DIM, False))

    total = (target - start).total_seconds()
    frac = 1.0 if total <= 0 else (now - start).total_seconds() / total
    bar_w = max(10, min(60, w - 10))
    blocks.append(([f"{progress_bar(bar_w, frac)} {min(100, int(frac * 100)):3d}%"], 0, False))

    spacing = 1
    content_h = sum(len(b[0]) for b in blocks) + spacing * (len(blocks) - 1)
    y = max(0, (h - content_h) // 2)
    for lines, attr, is_pixels in blocks:
        for line in lines:
            if is_pixels:
                put_pixels(win, y, line, attr)
            else:
                put_center(win, y, line, attr)
            y += 1
        y += spacing

    put(win, h - 1, 1, "q: quit", curses.A_DIM)
    win.noutrefresh()
    curses.doupdate()


def run(
    stdscr, target: datetime, title: str | None, bell: bool, show_seconds: bool = True
) -> None:
    curses.curs_set(0)
    stdscr.nodelay(True)
    if curses.has_colors():
        curses.start_color()
        try:
            curses.use_default_colors()
            bg = -1
        except curses.error:
            bg = curses.COLOR_BLACK
        curses.init_pair(1, curses.COLOR_CYAN, bg)
        curses.init_pair(2, curses.COLOR_YELLOW, bg)
        curses.init_pair(3, curses.COLOR_RED, bg)

    start = datetime.now()
    rang = False
    while True:
        draw(stdscr, target, start, title, show_seconds)
        if bell and not rang and datetime.now() >= target:
            curses.beep()
            rang = True

        # Sleep until the next whole second, but stay responsive to keys.
        deadline = time.time() + (1 - (time.time() % 1))
        while time.time() < deadline:
            ch = stdscr.getch()
            if ch in (ord("q"), ord("Q"), 27):
                return
            if ch == curses.KEY_RESIZE:
                break
            time.sleep(0.03)


# ---------------------------------------------------------------- cli

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="h-hour",
        description="Full-screen terminal countdown to a target time.",
        epilog="examples: h-hour 18:30 | h-hour '2026-12-31 23:59' | h-hour +1h30m -t Launch",
    )
    parser.add_argument("target", nargs="*", help="end time: HH:MM[:SS], 'YYYY-MM-DD HH:MM', MM-DD HH:MM or +1h30m")
    parser.add_argument("-t", "--title", help="text shown above the clock")
    parser.add_argument("--no-bell", action="store_true", help="don't beep at H-hour")
    parser.add_argument("-s", "--no-seconds", action="store_true", help="show hours and minutes only")
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    raw = " ".join(args.target).strip()
    if not raw:
        try:
            raw = input("End time (e.g. 18:30, 2026-12-31 23:59, +1h30m): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 1

    try:
        target = parse_target(raw)
    except ValueError as e:
        print(f"h-hour: {e}", file=sys.stderr)
        return 2

    locale.setlocale(locale.LC_ALL, "")
    try:
        curses.wrapper(run, target, args.title, not args.no_bell, not args.no_seconds)
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
