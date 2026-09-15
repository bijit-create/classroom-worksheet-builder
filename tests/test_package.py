"""Check install metadata and references after renaming the plugin."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


class PackageReferences(unittest.TestCase):
    def test_marketplace_resolves_to_plugin(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])
        self.assertEqual((ROOT / market["plugins"][0]["source"]).resolve(), ROOT)
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+(-[a-z0-9.-]+)?$")

    def test_command_and_skill_names_do_not_collide(self):
        commands = {p.stem for p in (ROOT / "commands").glob("*.md")}
        skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
        self.assertFalse(commands & skills)
        self.assertEqual(len(commands), 3)
        self.assertEqual(len(skills), 4)

    def test_skills_and_agents_declare_their_actual_name(self):
        paths = list((ROOT / "skills").glob("*/SKILL.md")) + list((ROOT / "agents").glob("*.md"))
        for path in paths:
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                front = text.split("---", 2)[1]
                expected = path.parent.name if path.name == "SKILL.md" else path.stem
                self.assertRegex(front, rf"(?m)^name: {re.escape(expected)}$")
                self.assertRegex(front, r"(?m)^description: .+")

    def test_markdown_file_links_exist(self):
        for path in ROOT.rglob("*.md"):
            if any(part in (".git", "trial-demo") for part in path.relative_to(ROOT).parts):
                continue
            text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
            for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
                link = link.strip("<>").split("#", 1)[0]
                if not link or "://" in link or link.startswith("mailto:"):
                    continue
                with self.subTest(page=path, link=link):
                    self.assertTrue((path.parent / unquote(link)).exists(), link)

    def test_commands_point_to_existing_full_workflows(self):
        for path in (ROOT / "commands").glob("*.md"):
            text = path.read_text(encoding="utf-8")
            targets = re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^`\s]+\.md)", text)
            self.assertTrue(targets, path.name)
            for target in targets:
                self.assertTrue((ROOT / target).is_file(), target)

    def test_each_skill_retains_its_complete_workflow(self):
        for path in (ROOT / "skills").glob("*/SKILL.md"):
            self.assertIn("references/detailed-workflow.md", path.read_text(encoding="utf-8"))
            self.assertTrue((path.parent / "references/detailed-workflow.md").is_file())


if __name__ == "__main__":
    unittest.main()
