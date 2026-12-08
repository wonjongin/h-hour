<div align="center">

# ⏳ h-hour

**A full-screen terminal countdown to a target time.**<br>
Like a D-day counter, but in hours: `H-3` means three hours to go.

[![License: MIT](https://img.shields.io/github/license/wonjongin/h-hour?color=2ec4cc)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab?logo=python&logoColor=white)](https://www.python.org/)
[![Zero dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)](pyproject.toml)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey)](#-install)
[![Last commit](https://img.shields.io/github/last-commit/wonjongin/h-hour)](https://github.com/wonjongin/h-hour/commits/main)
[![Stars](https://img.shields.io/github/stars/wonjongin/h-hour?style=social)](https://github.com/wonjongin/h-hour/stargazers)

**English** · [한국어](README.ko.md)

<img src="assets/demo.svg" alt="h-hour counting down to an exam" width="820">

</div>

## ✨ Features

- **Big, full-screen clock.** Block digits scale to fit your terminal and re-layout when you resize it.
- **H-hour at a glance.** `H-8` on top, the exact `HH:MM:SS` below, plus a progress bar.
- **Flexible time input.** `18:30`, `"2026-12-31 23:59"`, `"12-25 10:00"` or relative `+1h30m`.
- **Color cues.** Cyan normally, yellow at 10 minutes left, red at the last minute.
- **Keeps going after zero.** Beeps, flashes `H-HOUR`, then counts up as `H+0`.
- **No dependencies.** A single file using only the Python standard library.

## 📦 Install

```bash
pipx install git+https://github.com/wonjongin/h-hour
```

Or with [uv](https://docs.astral.sh/uv/):

```bash
uv tool install git+https://github.com/wonjongin/h-hour
```

Or just run the file:

```bash
git clone https://github.com/wonjongin/h-hour && cd h-hour
python3 hhour.py 18:30
```

> [!NOTE]
> On Windows, install `windows-curses` first: `pip install windows-curses`.

## 🚀 Usage

```bash
h-hour 18:30                    # today at 18:30 (tomorrow if it has passed)
h-hour 18:30:15
h-hour "2026-12-31 23:59"
h-hour "12-25 10:00"            # this year (next year if it has passed)
h-hour +90m                     # relative to now
h-hour +1h30m -t "Launch"       # with a title
h-hour 10:30 -s                 # hours and minutes only
h-hour                          # asks for the time
```

### Options

| Option | Description |
| --- | --- |
| `-t`, `--title TEXT` | Text shown above the clock |
| `-s`, `--no-seconds` | Show hours and minutes only (`08:16`), rounded up to the minute |
| `--no-bell` | Don't beep when time is up |
| `-V`, `--version` | Print the version |

### Keys

| Key | Action |
| --- | --- |
| `q` / `Esc` | Quit |

## 🎨 Colors

| Time left | Color |
| --- | --- |
| More than 10 minutes | Cyan |
| 10 minutes or less | Yellow |
| 1 minute or less, and after H-hour | Red |

## 📄 License

[MIT](LICENSE)
