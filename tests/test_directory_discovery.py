"""Static pre-flight for the prose-only Anthropic directory submission."""

import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/decimalai-registry"
EXPECTED = {
    ".claude-plugin/plugin.json",
    ".claude-plugin/icon.png",
    "LICENSE",
    "README.md",
    "skills/search/SKILL.md",
    "skills/compare/SKILL.md",
}
API = "https://api.decimal.ai/api/v1/registry/skills?q=TOPIC&sort=recommended&limit=8&view=grid&include_unsafe=false"


class DirectoryPackageTest(unittest.TestCase):
    def test_only_expected_prose_manifest_and_icon_ship(self):
        files = {str(p.relative_to(PLUGIN)) for p in PLUGIN.rglob("*") if p.is_file()}
        self.assertEqual(files, EXPECTED)
        self.assertFalse(any(p.is_symlink() for p in PLUGIN.rglob("*")))

    def test_manifest_has_no_executable_components_or_permissions(self):
        manifest = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(manifest["name"], "decimalai-registry")
        self.assertEqual(manifest["license"], "MIT")
        self.assertEqual(manifest["author"]["email"], "hello@decimal.ai")
        for key in ("hooks", "mcpServers", "lspServers", "settings", "executable",
                    "allowedTools", "allowed-tools", "userConfig"):
            self.assertNotIn(key, manifest)
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        entry = next(p for p in market["plugins"] if p["name"] == manifest["name"])
        self.assertEqual(entry["version"], manifest["version"])
        self.assertEqual(entry["source"], "./plugins/decimalai-registry")

    def test_icon_is_square_png(self):
        data = (PLUGIN / ".claude-plugin/icon.png").read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        width, height = struct.unpack("!II", data[16:24])
        self.assertEqual((width, height), (512, 512))
        self.assertLess(len(data), 2_000_000)

    def test_readme_documents_behavior_examples_and_privacy(self):
        readme = (PLUGIN / "README.md").read_text()
        prose = re.sub(r"```.*?```", "", readme, flags=re.S)
        self.assertGreaterEqual(len(prose.split()), 40)
        self.assertGreaterEqual(readme.count("/decimalai-registry:"), 3)
        for expected in ("https://app.decimal.ai/privacy", "90 days", "hello@decimal.ai",
                         "WebFetch", "No testing account", "pre-approved tool permissions"):
            self.assertIn(expected, readme)

    def test_prompts_only_declare_user_invoked_skills(self):
        for name in ("search", "compare"):
            with self.subTest(skill=name):
                text = (PLUGIN / "skills" / name / "SKILL.md").read_text()
                frontmatter = text.split("---", 2)[1]
                self.assertIn("disable-model-invocation: true", frontmatter)
                self.assertNotIn("allowed-tools", frontmatter)
                self.assertNotIn("allowedTools", frontmatter)
                self.assertNotIn("```bash", text)
                self.assertNotIn("$ARGUMENTS", text)
                self.assertIn(API, text)
                self.assertIn("exactly `passed`", text)
                self.assertIn("2026-08-01", text)
                self.assertIn("Do not use a shell", text)
                self.assertIn("Do not request or use credentials", text)
                self.assertIn("skill bodies or attachments", text)
                self.assertIn("Not measured", text)
                self.assertIn("effectiveness.score_components.provisional", text)

    def test_comparison_uses_same_denominator_and_provenance(self):
        text = (PLUGIN / "skills/compare/SKILL.md").read_text()
        for field in ("lift_cases", "lift_pass_rate_pct", "pass_rate_delta_pts",
                      "benchmark_model", "regressed_cases", "completed_at"):
            self.assertIn(field, text)
        self.assertIn("never substitute", text)
        self.assertIn("controlled head-to-head", text)


if __name__ == "__main__":
    unittest.main()
