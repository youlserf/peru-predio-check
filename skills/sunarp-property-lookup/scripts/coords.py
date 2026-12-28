#!/usr/bin/env python3
"""Pure-stdlib coordinate helper for SUNARP BGR lookups.

Prevents the BGR GMS strict-mode eval() octal literal bug by stripping leading
zeros from minutes and seconds, validates Peru bounding-box sanity, and converts
between signed decimal WGS84 and DMS.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys

PERU_LAT_MIN = -18.5
PERU_LAT_MAX = 0.2
PERU_LON_MIN = -81.5
PERU_LON_MAX = -68.5

_NUM_RE = re.compile(r"^[+-]?\d+(?:\.\d+)?$")


def _strip_leading_zero_number(raw: str | int | float, *, field: str) -> str:
    """Format a non-negative minutes/seconds value without leading zeros.

    SUNARP BGR passes GMS fields through JavaScript eval() in strict mode,
    so values like "06" fail with SyntaxError: Octal literals are not allowed.
    """
    text = str(raw).strip().replace(",", ".")
    if not _NUM_RE.match(text):
        raise ValueError(f"invalid {field} value: {raw!r}")
    value = float(text)
    if not math.isfinite(value) or value < 0 or value >= 60:
        raise ValueError(f"{field} must be in [0, 60), got {raw!r}")
    if value == int(value):
        return str(int(value))
    # Preserve decimal precision while stripping redundant integer leading zeros
    # (e.g. "06.50" -> "6.5", "00.25" -> "0.25").
    formatted = f"{value:.6f}".rstrip("0").rstrip(".")
    return formatted


def parse_degrees(raw: str | int | float, *, limit: int) -> int:
    text = str(raw).strip()
    if not re.match(r"^[+-]?\d+$", text):
        raise ValueError(f"degrees must be an integer, got {raw!r}")
    value = int(text, 10)
    if abs(value) > limit:
        raise ValueError(f"degrees out of range [-{limit}, {limit}], got {value}")
    return value


def dms_to_decimal(deg: str | int, minutes: str | int | float, seconds: str | int | float, *, limit: int) -> dict:
    d = parse_degrees(deg, limit=limit)
    m_str = _strip_leading_zero_number(minutes, field="minutes")
    s_str = _strip_leading_zero_number(seconds, field="seconds")
    m = float(m_str)
    s = float(s_str)
    sign = -1.0 if (str(deg).strip().startswith("-") or d < 0) else 1.0
    decimal = sign * (abs(d) + m / 60.0 + s / 3600.0)
    if abs(decimal) > limit:
        raise ValueError(f"computed decimal {decimal} exceeds +/-{limit}")
    return {
        "decimal": round(decimal, 7),
        "bgr_dms": {
            "degrees": d,
            "minutes": m_str,
            "seconds": s_str,
        },
    }


def decimal_to_dms(value: float, *, limit: int) -> dict:
    if not math.isfinite(value) or abs(value) > limit:
        raise ValueError(f"decimal must be finite and in [-{limit}, {limit}], got {value!r}")
    sign = -1 if value < 0 else 1
    abs_val = abs(value)
    deg = int(math.floor(abs_val))
    rem_min = (abs_val - deg) * 60.0
    minutes = int(math.floor(rem_min))
    seconds = round((rem_min - minutes) * 60.0, 4)
    if seconds >= 60.0:
        seconds -= 60.0
        minutes += 1
    if minutes >= 60:
        minutes -= 60
        deg += 1
    deg_signed = sign * deg
    return {
        "decimal": round(value, 7),
        "bgr_dms": {
            "degrees": deg_signed,
            "minutes": _strip_leading_zero_number(minutes, field="minutes"),
            "seconds": _strip_leading_zero_number(seconds, field="seconds"),
        },
    }


def in_peru_bbox(lat: float, lon: float) -> bool:
    return (PERU_LAT_MIN <= lat <= PERU_LAT_MAX) and (PERU_LON_MIN <= lon <= PERU_LON_MAX)


def utm_zone_for_lon(lon: float) -> int:
    return int(math.floor((lon + 180.0) / 6.0)) + 1


def build_result(lat_info: dict, lon_info: dict) -> dict:
    lat = lat_info["decimal"]
    lon = lon_info["decimal"]
    inside = in_peru_bbox(lat, lon)
    warnings: list[str] = []
    if not inside:
        warnings.append(
            "Coordinate falls outside Peru bounding box "
            f"(lat [{PERU_LAT_MIN}, {PERU_LAT_MAX}], lon [{PERU_LON_MIN}, {PERU_LON_MAX}]). "
            "Verify W/S negative signs."
        )
    return {
        "wgs84": {"lat": lat, "lon": lon},
        "bgr_decimal_order": {"lon": lon, "lat": lat},
        "bgr_dms": {
            "lat": lat_info["bgr_dms"],
            "lon": lon_info["bgr_dms"],
        },
        "utm_zone_hint": f"{utm_zone_for_lon(lon)}{'S' if lat < 0 else 'N'}",
        "in_peru_bbox": inside,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert and sanitize coordinates for SUNARP BGR lookups."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--decimal",
        nargs=2,
        type=float,
        metavar=("LAT", "LON"),
        help="Signed WGS84 decimal latitude and longitude (W/S negative).",
    )
    group.add_argument(
        "--dms",
        nargs=6,
        metavar=("LAT_D", "LAT_M", "LAT_S", "LON_D", "LON_M", "LON_S"),
        help="Signed degrees with positive minutes/seconds (e.g. -12 06 08.5 -75 09 04.2).",
    )
    group.add_argument(
        "--sanitize-gms",
        nargs="+",
        metavar="VALUE",
        help="Strip leading zeros from minutes/seconds values for BGR eval() safety.",
    )
    args = parser.parse_args(argv)

    try:
        if args.decimal is not None:
            lat, lon = args.decimal
            out = build_result(
                decimal_to_dms(lat, limit=90),
                decimal_to_dms(lon, limit=180),
            )
        elif args.dms is not None:
            lat_d, lat_m, lat_s, lon_d, lon_m, lon_s = args.dms
            out = build_result(
                dms_to_decimal(lat_d, lat_m, lat_s, limit=90),
                dms_to_decimal(lon_d, lon_m, lon_s, limit=180),
            )
        else:
            out = {
                "sanitized": [
                    _strip_leading_zero_number(v, field="gms_component")
                    for v in args.sanitize_gms
                ]
            }
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1

    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
