from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

MOD_PATH = Path(__file__).resolve().parents[1] / "skills" / "sunarp-property-lookup" / "scripts" / "coords.py"
SPEC = importlib.util.spec_from_file_location("coords", MOD_PATH)
coords = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(coords)


class TestCoords(unittest.TestCase):
    def test_dms_strips_leading_zeros_for_bgr_eval_safety(self) -> None:
        lat = coords.dms_to_decimal("-12", "06", "08.50", limit=90)
        lon = coords.dms_to_decimal("-77", "03", "04.00", limit=180)
        self.assertEqual(lat["bgr_dms"], {"degrees": -12, "minutes": "6", "seconds": "8.5"})
        self.assertEqual(lon["bgr_dms"], {"degrees": -77, "minutes": "3", "seconds": "4"})
        self.assertAlmostEqual(lat["decimal"], -12.1023611, places=6)
        self.assertAlmostEqual(lon["decimal"], -77.0511111, places=6)

    def test_decimal_to_dms_roundtrip_and_peru_bbox(self) -> None:
        out = coords.build_result(
            coords.decimal_to_dms(-12.046374, limit=90),
            coords.decimal_to_dms(-77.042793, limit=180),
        )
        self.assertTrue(out["in_peru_bbox"])
        self.assertEqual(out["utm_zone_hint"], "18S")
        self.assertEqual(out["bgr_decimal_order"], {"lon": -77.042793, "lat": -12.046374})
        self.assertFalse(out["bgr_dms"]["lat"]["minutes"].startswith("0") and len(out["bgr_dms"]["lat"]["minutes"]) > 1)

    def test_positive_sign_warns_outside_peru_bbox(self) -> None:
        out = coords.build_result(
            coords.decimal_to_dms(12.046374, limit=90),
            coords.decimal_to_dms(77.042793, limit=180),
        )
        self.assertFalse(out["in_peru_bbox"])
        self.assertTrue(len(out["warnings"]) == 1)

    def test_invalid_minutes_rejected(self) -> None:
        with self.assertRaises(ValueError):
            coords.dms_to_decimal("-12", "65", "0", limit=90)

    def test_cli_sanitize_gms(self) -> None:
        rc = coords.main(["--sanitize-gms", "06", "00", "08.50"])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
