from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

MOD_PATH = Path(__file__).resolve().parents[1] / "skills" / "sunarp-property-lookup" / "scripts" / "name_variants.py"
SPEC = importlib.util.spec_from_file_location("name_variants", MOD_PATH)
nv = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(nv)


class TestNameVariants(unittest.TestCase):
    def test_normalize_strips_accents_and_extra_spaces(self) -> None:
        self.assertEqual(nv.normalize_name("  josé   maría  "), "JOSE MARIA")

    def test_suggest_variants_uses_synthetic_name_and_warns_quota(self) -> None:
        out = nv.suggest_variants("Pérez", "Gómez", "Valery", max_variants=2)
        self.assertEqual(out["canonical"]["nombres"], "VALERY")
        self.assertEqual(out["daily_free_quota"], 2)
        self.assertTrue(any(v["nombres"] == "VALERI" for v in out["optional_variants"]))
        self.assertIn("2/day", out["warning"])


if __name__ == "__main__":
    unittest.main()
