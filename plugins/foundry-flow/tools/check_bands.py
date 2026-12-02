#!/usr/bin/env python3
"""Maintain's deterministic check: which band one metric reading is in, and what that band does.

Usage, from the project root:

  python3 check_bands.py <bands file> <reading>             judge the reading, log it, keep it
  python3 check_bands.py <bands file> <reading> --no-record judge it, and write nothing

The bands file is JSON (Brinn, 2026-12-02: a standard-library script cannot read YAML), laid out as
`templates/maintain/bands.json` and explained in `templates/maintain/README.md`. It names the metric,
the history file its readings are kept in, the log, the window the baseline is worked out over, which
side of the mean is bad, whether the drift rules apply, and what each band does.

The mean and the standard deviation (σ) come from the history file: every reading in the window
before this one, such as the last 30 days for `"baseline": "rolling_30d"` (Brinn, 2026-12-02). The
reading is then in one band:

  inside   within 1σ of the mean: nothing happens
  1sigma   past 1σ: logged, nothing else
  2sigma   past 2σ: the monitor diagnoses it with read-only tools
  3sigma   past 3σ: the monitor also proposes a fix, or runs a runbook approved in advance

With `"rules": "western_electric"` three drift rules can also raise the band, each counted on one
side of the mean and only when this reading is one of the readings it counts. Each is a sign the
metric has moved, as Western Electric treats it, so each raises the band one step above the
reading's own (Brinn, 2026-12-02): two of the last three readings past 2σ make it 3sigma; four of
the last five past 1σ, or the last eight all on one side, make it 2sigma. `"rules": "none"` judges
the one reading alone.

Prints the finding as one JSON object: the metric, the reading, the mean, σ, how many readings the
baseline holds, how many σ the reading is from the mean, the band, the rule that set it, and the
band's `action`, `tools` and `routes` from the bands file. `start_monitor.py` reads that object. Each
reading past 1σ is also appended to the log file, with its time, band and rule, and every reading is
appended to the history file, so the next check counts it. While the window holds fewer readings
than `min_readings`, the reading is kept, the band is `inside` and the rule says the baseline is
still being built.

This script never starts an agent: the job that runs it starts `start_monitor.py` next, which starts
the monitor only past 2σ. Detection stays here, with no model involved (playbook p.49).

Exits 0 when the reading was judged, whatever its band, and 2 when it could not be: the bands file
or the reading is wrong, or the history file holds a line it cannot read. Standard library only.
"""
from __future__ import annotations

import json
import math
import re
import statistics
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

BANDS = ("inside", "1sigma", "2sigma", "3sigma")
DEFAULT_ACTIONS = {"inside": "none", "1sigma": "log", "2sigma": "diagnose", "3sigma": "propose"}
DIRECTIONS = ("up", "down", "both")
RULES = ("none", "western_electric")
BASELINE_RE = re.compile(r"^rolling_(\d+)d$")


class BandsError(Exception):
    """The bands file, the reading or the history cannot be read."""


@dataclass(frozen=True)
class Bands:
    """What the bands file says."""

    path: Path
    metric: str
    history: Path
    log: Path
    window: timedelta
    min_readings: int
    min_sigma: float
    direction: str
    rules: str
    tiers: dict


def _number(value: object, what: str) -> float:
    """A finite number, or BandsError naming what was wrong."""
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        raise BandsError(f"{what} must be a number, not {value!r}") from None
    if not math.isfinite(number):
        raise BandsError(f"{what} must be a finite number, not {value!r}")
    return number


def read_bands(path: Path) -> Bands:
    """The bands file, checked; paths in it are read from the folder the job runs in."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise BandsError(f"{path}: cannot be read: {error}") from None
    except json.JSONDecodeError as error:
        raise BandsError(f"{path}: not valid JSON: {error}") from None
    if not isinstance(data, dict):
        raise BandsError(f"{path}: must hold one JSON object")
    for key in ("metric", "history", "log", "baseline"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise BandsError(f"{path}: `{key}` must be a non-empty string")
    window = BASELINE_RE.match(data["baseline"])
    if window is None or int(window.group(1)) < 1:
        raise BandsError(f"{path}: `baseline` must be rolling_<days>d, such as rolling_30d, "
                         f"not {data['baseline']!r}")
    min_readings = data.get("min_readings", 10)
    if not isinstance(min_readings, int) or isinstance(min_readings, bool) or min_readings < 2:
        raise BandsError(f"{path}: `min_readings` must be a whole number, 2 or more")
    min_sigma = _number(data.get("min_sigma", 0), f"{path}: `min_sigma`")
    if min_sigma < 0:
        raise BandsError(f"{path}: `min_sigma` must not be below 0")
    direction = data.get("direction", "both")
    if direction not in DIRECTIONS:
        raise BandsError(f"{path}: `direction` must be one of {', '.join(DIRECTIONS)}")
    rules = data.get("rules", "none")
    if rules not in RULES:
        raise BandsError(f"{path}: `rules` must be one of {', '.join(RULES)}, not {rules!r}")
    tiers = data.get("tiers", {})
    if not isinstance(tiers, dict) or any(key not in BANDS[1:] or not isinstance(value, dict)
                                          for key, value in tiers.items()):
        raise BandsError(f"{path}: `tiers` must map 1sigma, 2sigma or 3sigma to an object")
    return Bands(path=path, metric=data["metric"], history=Path(data["history"]),
                 log=Path(data["log"]), window=timedelta(days=int(window.group(1))),
                 min_readings=min_readings, min_sigma=min_sigma, direction=direction, rules=rules,
                 tiers=tiers)


def read_history(path: Path) -> list[tuple[datetime, float]]:
    """Each reading kept so far, oldest first: one `time,value` line each, the time in ISO 8601."""
    if not path.is_file():
        return []
    readings: list[tuple[datetime, float]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        when, _, value = line.partition(",")
        when = when.strip()
        # Python before 3.11, such as the Mac's own 3.9, reads no trailing `Z`, the form most metric
        # stores write for UTC; `+00:00` means the same and every version reads it.
        if when.endswith(("Z", "z")):
            when = when[:-1] + "+00:00"
        try:
            moment = datetime.fromisoformat(when)
        except ValueError:
            raise BandsError(f"{path}:{number}: `{when}` is not an ISO 8601 time") from None
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=timezone.utc)
        readings.append((moment, _number(value.strip(), f"{path}:{number}: the value")))
    return sorted(readings, key=lambda item: item[0])


def counts(side: int, direction: str) -> bool:
    """True when a reading on this side of the mean (1 above, -1 below) is a bad one."""
    return side != 0 and (direction == "both" or (direction == "up") == (side > 0))


def single_band(z: float, direction: str) -> str:
    """The band one reading is in, from how many σ it lies from the mean."""
    side = (z > 0) - (z < 0)
    if not counts(side, direction):
        return "inside"
    size = abs(z)
    return "3sigma" if size > 3 else "2sigma" if size > 2 else "1sigma" if size > 1 else "inside"


def drift(zs: list[float], direction: str) -> tuple[str, str]:
    """The band the drift rules give, and the rule that gave it, for readings oldest first with this
    reading last. Each rule counts readings on one side of the mean and needs this reading among
    them, so one pattern is reported once, when it forms."""
    best = ("inside", "")
    current = zs[-1]
    side = (current > 0) - (current < 0)
    if not counts(side, direction):
        return best
    where = "above" if side > 0 else "below"

    def past(z: float, limit: float) -> bool:
        return z * side > limit

    last3, last5, last8 = zs[-3:], zs[-5:], zs[-8:]
    if len(last3) == 3 and past(current, 2) and sum(past(z, 2) for z in last3) >= 2:
        return "3sigma", f"two of the last three readings past 2σ, {where} the mean"
    if len(last5) == 5 and past(current, 1) and sum(past(z, 1) for z in last5) >= 4:
        best = ("2sigma", f"four of the last five readings past 1σ, {where} the mean")
    elif len(last8) == 8 and all(past(z, 0) for z in last8):
        best = ("2sigma", f"the last eight readings all {where} the mean")
    return best


def judge(bands: Bands, reading: float, now: datetime) -> dict:
    """The finding for one reading, judged against the history in the window before it."""
    history = read_history(bands.history)
    window = [value for moment, value in history if now - bands.window <= moment < now]
    finding: dict = {"metric": bands.metric, "time": now.isoformat(timespec="seconds"),
                     "reading": reading, "readings": len(window), "bands": bands.path.as_posix()}
    if len(window) < bands.min_readings:
        finding.update(mean=None, sigma=None, z=None, band="inside",
                       rule=f"the baseline is still being built: {len(window)} of "
                            f"{bands.min_readings} readings in the window")
    else:
        mean = statistics.fmean(window)
        sigma = max(statistics.pstdev(window), bands.min_sigma)
        if sigma == 0:
            z = 0.0 if reading == mean else math.copysign(math.inf, reading - mean)
        else:
            z = (reading - mean) / sigma
        band = single_band(z, bands.direction)
        rule = f"one reading past {band[0]}σ" if band != "inside" else "within 1σ"
        if bands.rules == "western_electric" and sigma > 0:
            recent = [value for moment, value in history if moment < now][-7:]
            drift_band, drift_rule = drift([(value - mean) / sigma for value in recent] + [z],
                                           bands.direction)
            if BANDS.index(drift_band) > BANDS.index(band):
                band, rule = drift_band, drift_rule
        finding.update(mean=round(mean, 6), sigma=round(sigma, 6),
                       z=round(z, 3) if math.isfinite(z) else None, band=band, rule=rule)
        if sigma == 0 and reading != mean:
            finding["rule"] += "; every reading in the window is the same, so set `min_sigma`"
    tier = bands.tiers.get(finding["band"], {}) if finding["band"] != "inside" else {}
    finding["action"] = tier.get("action", DEFAULT_ACTIONS[finding["band"]])
    finding["tools"] = tier.get("tools", "")
    finding["routes"] = tier.get("routes", [])
    return finding


def record(bands: Bands, finding: dict) -> None:
    """Keep the reading in the history file, and log it when it is past 1σ."""
    bands.history.parent.mkdir(parents=True, exist_ok=True)
    with bands.history.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(f"{finding['time']},{finding['reading']}\n")
    if finding["band"] != "inside":
        bands.log.parent.mkdir(parents=True, exist_ok=True)
        with bands.log.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(finding, ensure_ascii=False) + "\n")


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4) or (len(argv) == 4 and argv[3] != "--no-record"):
        print("usage: check_bands.py <bands file> <reading> [--no-record]", file=sys.stderr)
        return 2
    try:
        bands = read_bands(Path(argv[1]))
        reading = _number(argv[2], "the reading")
        finding = judge(bands, reading, datetime.now(timezone.utc))
        if len(argv) == 3:
            record(bands, finding)
    except BandsError as error:
        print(f"check_bands: {error}", file=sys.stderr)
        return 2
    print(json.dumps(finding, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
