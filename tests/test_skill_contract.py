from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "sunarp-property-lookup"
SKILL_MD = SKILL_DIR / "SKILL.md"


def parse_frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
    if not m:
        raise AssertionError("missing YAML frontmatter")
    data: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"')
    return data


class TestSkillContract(unittest.TestCase):
    def test_frontmatter_budget_and_triggers(self) -> None:
        fm = parse_frontmatter(SKILL_MD.read_text(encoding="utf-8"))
        self.assertEqual(fm["name"], "sunarp-property-lookup")
        self.assertEqual(fm["plane"], "capability")
        desc = fm["description"]
        self.assertLessEqual(len(desc), 300)
        self.assertIn("Does NOT", desc)
        for trig in [t.strip() for t in fm["trigger"].split(",") if t.strip()]:
            self.assertIn(trig.lower(), desc.lower(), f"trigger {trig!r} missing from description")

    def test_no_pii_or_captcha_click_regression(self) -> None:
        forbidden_tokens = [
            "ROSMERI",
            "ROSMERY",
            "P16101477",
            "P16101346",
            "P16101410",
            "click it once and wait",
        ]
        for path in ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.parts or path.name == "test_skill_contract.py":
                continue
            if path.suffix in {".md", ".py", ".json", ".yml", ".yaml", ".sh"}:
                content = path.read_text(encoding="utf-8")
                for tok in forbidden_tokens:
                    self.assertNotIn(tok.lower(), content.lower(), f"forbidden token {tok!r} in {path}")

    def test_no_auxiliary_docs_inside_skill_dir(self) -> None:
        for bad in ("README.md", "CHANGELOG.md", "INSTALLATION_GUIDE.md"):
            self.assertFalse((SKILL_DIR / bad).exists(), f"auxiliary doc not allowed in skill dir: {bad}")

    def test_json_manifests_parse(self) -> None:
        for rel in (
            ".claude-plugin/plugin.json",
            ".claude-plugin/marketplace.json",
            "adapters/antigravity/plugin.json",
        ):
            data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
            self.assertEqual(data["name"], "peru-predio-check")


if __name__ == "__main__":
    unittest.main()
