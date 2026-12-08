# h-hour

A full-screen terminal countdown to a target time. Like a D-day counter, but in hours: `H-3` means three hours to go.

```
            ██  ██          ██  ██
            ██  ██          ██  ██
            ██████  ██████  ██████
            ██  ██              ██
            ██  ██              ██

██████  ██  ██      ██████  ██████      ██████  ██████
██  ██  ██  ██  ██      ██  ██  ██  ██  ██      ██  ██
██  ██  ██████      ██████  ██████      ██████  ██████
██  ██      ██  ██  ██          ██  ██      ██      ██
██████      ██      ██████  ██████      ██████  ██████
```

No dependencies. Only the Python 3.9+ standard library (`curses`).

## Install

```bash
pipx install git+https://github.com/<you>/h-hour
```

Or run it directly:

```bash
python3 hhour.py 18:30
```

## Usage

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

| Option | Meaning |
| --- | --- |
| `-t`, `--title` | Text shown above the clock |
| `--no-bell` | Don't beep when time is up |
| `-s`, `--no-seconds` | Show hours and minutes only (`08:16`), rounded up to the minute |

Press `q` or `Esc` to quit.

The clock changes from cyan to yellow at 10 minutes left and to red at 1 minute. When time is up it flashes `H-HOUR` and then counts up (`H+0`, `+00:01:23`).

Windows needs `pip install windows-curses`.

## License

MIT
