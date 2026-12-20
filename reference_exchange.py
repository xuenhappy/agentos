"""Chapter 155. A deliberately small, non-actuating exchange test.

All coordinates use one fixed right-handed body frame and a common clock.
The returned verdict applies only to the supplied frozen test snapshot.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction

@dataclass(frozen=True)
class Snapshot:
    major: int
    frame: str
    clock: str
    stamp_ms: int
    until_ms: int
    status: str
    position_mm: tuple | None
    quality: str | None
    limits: frozenset


def metric_driver(fields):
    """Driver A emits signed integer millimetres in xyz order."""
    raw = fields["xyz"]
    if raw is not None and (type(raw) is not tuple or len(raw) != 3
                            or any(type(v) is not int for v in raw)):
        raise ValueError("expected three exact integer millimetres")
    return Snapshot(position_mm=raw, **fields["meta"])


def _metres(text):
    if type(text) is not str or len(text)>24:
        raise ValueError("expected a short decimal string")
    try:
        value = Decimal(text)
    except InvalidOperation as err:
        raise ValueError("invalid coordinate") from err
    if not value.is_finite() or not -9 <= value.as_tuple().exponent <= 6:
        raise ValueError("invalid coordinate")
    mm = Fraction(value)*1000
    if mm.denominator != 1:
        raise ValueError("submillimetre precision unsupported")
    return int(mm)


def named_driver(fields):
    """Driver B reports metres as named decimal strings."""
    raw = fields["point"]
    if raw is None:
        point = None
    elif type(raw) is dict and set(raw)=={"forward", "left", "up"}:
        point = tuple(_metres(raw[i]) for i in ("forward", "left", "up"))
    else:
        raise ValueError("three named axes are required")
    return Snapshot(position_mm=point, **fields["meta"])


def compare(snapshot, now_ms, granted, current_writer):
    """An illustrative compatibility decision, never a real safety check."""
    s = snapshot
    if type(s.major) is not int or s.major != 1:
        return "reject-version"
    if (s.frame,s.clock)!=("body-v1","bench-ms"):
        return "reject-frame-clock"
    if any(type(v) is not int for v in (s.stamp_ms, now_ms, s.until_ms)) or not (
            s.stamp_ms <= now_ms < s.until_ms):
        return "reject-time"
    if s.status != "observed" or s.position_mm is None:
        return "reject-evidence"
    if type(s.limits) is not frozenset or not {"collision","thermal"} <= s.limits:
        return "reject-constraint"
    if granted is not True or current_writer is not True:
        return "reject-authority"
    if s.quality is None:
        return "limited"
    if s.quality != "fine":
        return "reject-unknown-quality"
    return "compatible"
