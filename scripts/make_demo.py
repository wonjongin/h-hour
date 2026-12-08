#!/usr/bin/env python3
"""Generate assets/demo.svg, the terminal screenshot shown in the README.

Uses the same bitmap font as the app, so the image matches what you see.
Run from the repository root:  python3 scripts/make_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import hhour  # noqa: E402

CELL_W, CELL_H = 9, 18  # one terminal cell, in SVG units
COLS, ROWS = 120, 28
BAR_H = 34  # window title bar
BG, FG, DIM, ACCENT = "#0d1117", "#e6edf3", "#7d8590", "#2ec4cc"


def pixels(lines: list[str], top_row: int, color: str) -> list[str]:
    out = []
    for r, line in enumerate(lines):
        x0 = (COLS - len(line)) // 2
        c = 0
        while c < len(line):
            if line[c] != "█":
                c += 1
                continue
            start = c
            while c < len(line) and line[c] == "█":
                c += 1
            out.append(
                f'<rect x="{(x0 + start) * CELL_W}" y="{BAR_H + (top_row + r) * CELL_H}" '
                f'width="{(c - start) * CELL_W}" height="{CELL_H}" fill="{color}"/>'
            )
    return out


def text(row: int, s: str, color: str, size: int = 15, weight: str = "normal") -> str:
    y = BAR_H + row * CELL_H + CELL_H * 0.75
    return (
        f'<text x="{COLS * CELL_W / 2}" y="{y}" fill="{color}" font-size="{size}" '
        f'font-weight="{weight}" text-anchor="middle">{s}</text>'
    )


def main() -> None:
    tag, clock = "H-8", "08:15:51"
    tag_lines = hhour.big_lines(tag, 1)
    clock_lines = hhour.big_lines(clock, 2)

    w, h = COLS * CELL_W, BAR_H + ROWS * CELL_H
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" shape-rendering="crispEdges">',
        f'<rect width="{w}" height="{h}" rx="10" fill="{BG}"/>',
        f'<rect width="{w}" height="{BAR_H}" rx="10" fill="#161b22"/>',
        f'<rect y="{BAR_H - 10}" width="{w}" height="10" fill="#161b22"/>',
        '<circle cx="20" cy="17" r="6" fill="#ff5f57"/>',
        '<circle cx="40" cy="17" r="6" fill="#febc2e"/>',
        '<circle cx="60" cy="17" r="6" fill="#28c840"/>',
        f'<text x="{w / 2}" y="22" fill="{DIM}" font-size="13" text-anchor="middle">'
        "h-hour 10:30 -t \"Final Exam\"</text>",
    ]

    row = 3
    parts.append(text(row, "Final Exam", FG, 16, "bold"))
    row += 2
    parts += pixels(tag_lines, row, ACCENT)
    row += len(tag_lines) + 1
    parts += pixels(clock_lines, row, ACCENT)
    row += len(clock_lines) + 1
    parts.append(text(row, "→ 2026-12-09 Wed 10:30:00", DIM))
    row += 2

    bar_cols, filled = 60, 9
    bx = (COLS - bar_cols - 5) // 2 * CELL_W
    by = BAR_H + row * CELL_H + 4
    parts.append(f'<rect x="{bx}" y="{by}" width="{bar_cols * CELL_W}" height="{CELL_H - 8}" fill="#21262d"/>')
    parts.append(f'<rect x="{bx}" y="{by}" width="{filled * CELL_W}" height="{CELL_H - 8}" fill="{FG}"/>')
    parts.append(
        f'<text x="{bx + (bar_cols + 5) * CELL_W}" y="{by + CELL_H - 9}" fill="{FG}" '
        f'font-size="15" text-anchor="end">15%</text>'
    )
    parts.append(f'<text x="{CELL_W}" y="{h - 8}" fill="{DIM}" font-size="13">q: quit</text>')
    parts.append("</svg>")

    out = ROOT / "assets" / "demo.svg"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
