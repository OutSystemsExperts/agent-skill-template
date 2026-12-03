import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import check_skill  # noqa: E402

SKILL = os.path.join("skills", "check-before-you-share", "SKILL.md")


class CheckSkillTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.root = os.path.join(self.temp, "agent-skill-template")
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
        self.addCleanup(shutil.rmtree, self.temp, True)

    def edit(self, relative, old, new):
        path = os.path.join(self.root, relative)
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn(old, text)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text.replace(old, new, 1))

    def failed_rules(self):
        report = check_skill.run_checks(self.root)
        return [line.split()[2] for line in report.lines if line.startswith("FAIL")]

    def test_template_passes(self):
        self.assertEqual(self.failed_rules(), [])

    def test_missing_plugin_json(self):
        os.remove(os.path.join(self.root, ".claude-plugin", "plugin.json"))
        self.assertIn("1", self.failed_rules())

    def test_name_not_folder(self):
        self.edit(SKILL, "name: check-before-you-share", "name: something-else")
        self.assertIn("2", self.failed_rules())

    def test_plugin_name_not_kebab(self):
        self.edit(".claude-plugin/plugin.json", '"agent-skill-template"', '"Agents Skill"')
        self.assertIn("3", self.failed_rules())

    def test_extra_front_matter_key(self):
        self.edit(SKILL, "name: check-before-you-share", "name: check-before-you-share\nversion: 1.0.0")
        self.assertIn("4", self.failed_rules())

    def test_description_without_use_when(self):
        self.edit(SKILL, "Use when someone says", "Someone may say")
        self.assertIn("5", self.failed_rules())

    def test_unlinked_reference_and_script(self):
        skill_dir = os.path.join(self.root, "skills", "check-before-you-share")
        for sub in ("references", "scripts"):
            with open(os.path.join(skill_dir, sub, "orphan.txt"), "w") as handle:
                handle.write("x\n")
        failed = self.failed_rules()
        self.assertIn("6", failed)
        self.assertIn("12", failed)

    def test_own_mcp_server(self):
        with open(os.path.join(self.root, ".mcp.json"), "w") as handle:
            json.dump({}, handle)
        self.assertIn("9", self.failed_rules())

    def test_secret_and_local_path_outside_examples(self):
        with open(os.path.join(self.root, "notes.md"), "w") as handle:
            handle.write("password = abcdefgh1234\nsee C:\\Users\\someone\\Desktop\\x\n")
        self.assertEqual(self.failed_rules().count("10"), 2)

    def test_hard_coded_python3(self):
        self.edit(SKILL, "python <this skill's folder>/scripts/scan.py <path> --names <names file>\n",
                  "python3 scan.py\n")
        self.assertIn("13", self.failed_rules())

    def test_version_format(self):
        self.edit(".claude-plugin/plugin.json", '"0.1.0"', '"one"')
        self.assertIn("15", self.failed_rules())

    def test_build_refuses_when_a_rule_fails(self):
        self.edit(SKILL, "name: check-before-you-share", "name: something-else")
        result = subprocess.run([sys.executable, os.path.join(self.root, "build_zip.py")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertFalse(os.path.exists(os.path.join(self.root, "dist")))

    def test_build_plugin_and_single_skill(self):
        build = os.path.join(self.root, "build_zip.py")
        plugin = subprocess.run([sys.executable, build], capture_output=True, text=True)
        self.assertIn("  .claude-plugin/plugin.json", plugin.stdout.splitlines())
        single = subprocess.run([sys.executable, build, "--skill", "check-before-you-share"],
                                capture_output=True, text=True)
        self.assertIn("  SKILL.md", single.stdout.splitlines())
        self.assertNotIn("plugin.json", single.stdout.split("FILES:")[1])


if __name__ == "__main__":
    unittest.main()
