# timestep

Unix/ISO timestamp converter and time math. Convert formats, calculate diffs, do date arithmetic.

## Usage

```bash
# Current time in all formats
python3 timestep.py now

# Convert to Unix timestamp
python3 timestep.py to-unix "2026-03-28T12:00:00Z"

# Convert from Unix timestamp
python3 timestep.py from-unix 1743163200

# Time difference
python3 timestep.py diff "2026-01-01" "2026-12-31"

# Date arithmetic
python3 timestep.py add "2026-03-28" 30d
python3 timestep.py add "2026-03-28T10:00:00" 2h30m
```

## Supported Formats
- ISO 8601 (`2026-03-28T12:00:00Z`)
- Date only (`2026-03-28`)
- US format (`03/28/2026`)
- Unix seconds and milliseconds
- Human durations (`2h30m`, `7d`, `1w2d`, `3mo`)

## Zero dependencies. Single file. Python 3.8+.
