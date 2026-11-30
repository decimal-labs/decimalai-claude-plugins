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
    "skills/recommend/SKILL.md",
    "skills/leaderboard/SKILL.md",
    "skills/evaluation-plan/SKILL.md",
}
API = "https://api.decimal.ai/api/v1/registry/skills?q=TOPIC&sort=recommended&limit=8&view=grid&include_unsafe=false"
RANKS_API = "https://api.decimal.ai/api/v1/registry/skills?sort=SORT&limit=8&view=ranks&include_unsafe=false"
CATALOG_SKILLS = ("search", "compare", "recommend", "leaderboard")
ALL_SKILLS = CATALOG_SKILLS + ("evaluation-plan",)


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
        self.assertEqual(entry["displayName"], manifest["displayName"])
        self.assertEqual(manifest["version"], "0.2.0")
        self.assertEqual(manifest["displayName"], "DecimalAI Skill Intelligence")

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
        for name in ALL_SKILLS:
            self.assertIn(f"/decimalai-registry:{name}", readme)
        for expected in ("https://app.decimal.ai/privacy", "90 days", "hello@decimal.ai",
                         "WebFetch", "No testing account", "pre-approved tool permissions",
                         "evaluation planner sends no network requests", "does not run tests"):
            self.assertIn(expected, readme)

    def test_prompts_only_declare_user_invoked_skills(self):
        for name in ALL_SKILLS:
            with self.subTest(skill=name):
                text = (PLUGIN / "skills" / name / "SKILL.md").read_text()
                frontmatter = text.split("---", 2)[1]
                self.assertIn(f"name: {name}\n", frontmatter)
                self.assertIn("disable-model-invocation: true", frontmatter)
                self.assertNotIn("allowed-tools", frontmatter)
                self.assertNotIn("allowedTools", frontmatter)
                self.assertNotIn("```bash", text)
                self.assertNotIn("$ARGUMENTS", text)

    def test_catalog_skills_have_fixed_read_only_scope_and_measurement_rules(self):
        for name in CATALOG_SKILLS:
            with self.subTest(skill=name):
                text = (PLUGIN / "skills" / name / "SKILL.md").read_text()
                self.assertIn(API if name != "leaderboard" else RANKS_API, text)
                self.assertIn("one anonymous GET", text)
                self.assertIn("exactly `passed`", text)
                self.assertIn("2026-08-01", text)
                self.assertIn("Do not use a shell", text)
                self.assertIn("Do not request or use credentials", text)
                self.assertIn("skill bodies or attachments", text)
                self.assertIn("Not measured", text)
                self.assertIn("effectiveness.score_components.provisional", text)
                self.assertNotIn("/bundle", text)
                self.assertNotIn("/skill-md", text)

    def test_comparison_uses_same_denominator_and_provenance(self):
        text = (PLUGIN / "skills/compare/SKILL.md").read_text()
        for field in ("lift_cases", "lift_pass_rate_pct", "pass_rate_delta_pts",
                      "benchmark_model", "regressed_cases", "completed_at"):
            self.assertIn(field, text)
        self.assertIn("never substitute", text)
        self.assertIn("controlled head-to-head", text)

    def test_recommendation_preserves_model_specific_evidence(self):
        text = (PLUGIN / "skills/recommend/SKILL.md").read_text()
        for field in ("No measured evidence on the target", "at most three",
                      "Never assume two differently named models",
                      "cannot compensate for the wrong", "recommend no selection",
                      "regressed_cases", "lift_cases"):
            self.assertIn(field, text)
        self.assertIn("Do not send the\nuser's model", text)

    def test_leaderboard_uses_exact_metric_axes_and_original_ranks(self):
        text = (PLUGIN / "skills/leaderboard/SKILL.md").read_text()
        self.assertIn(RANKS_API + "&category=CATEGORY", text)
        for expected in ("| recommended |", "| lift |", "| efficiency |",
                         "Preserve the API's returned rank and order",
                         "Do not renumber", "negative `tokens_delta_pct`",
                         "nonnegative measured `pass_rate_delta_pts`",
                         "Exclude unknown", "Do not add a search term"):
            self.assertIn(expected, text)
        self.assertNotIn("?q=", text)

    def test_evaluation_planner_is_offline_and_never_invents_results(self):
        text = (PLUGIN / "skills/evaluation-plan/SKILL.md").read_text()
        for expected in ("No web fetch, network requests", "two\n   independent runs",
                         "baseline (without the skill)", "treatment (with it)",
                         "Vary only the presence of the skill", "8–12 distinct synthetic cases",
                         "comparably graded pairs", "baseline passes and treatment fails",
                         "Not yet measured", "Do not fill them with invented data"):
            self.assertIn(expected, text)
        self.assertNotIn("https://", text)
        self.assertNotIn("WebFetch", text)

    def test_runtime_cases_cover_every_skill_and_use_narrow_tools(self):
        suite = ROOT / "tests/directory-evals"
        for name in ALL_SKILLS:
            with self.subTest(skill=name):
                prompt = (suite / name / "prompt.md").read_text()
                expected_tools = "[Skill]" if name == "evaluation-plan" else "[Skill, WebFetch]"
                self.assertIn(f"allowed_tools: {expected_tools}", prompt)
                self.assertIn(f"/decimalai-registry:{name}", prompt)
                self.assertTrue((suite / name / "graders/criteria.md").is_file())
        self.assertTrue((suite / "recommend-no-target-evidence/graders/criteria.md").is_file())


if __name__ == "__main__":
    unittest.main()
