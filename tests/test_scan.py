import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "check-before-you-share")
SCAN = os.path.join(SKILL, "scripts", "scan.py")
SAMPLE = os.path.join(SKILL, "examples", "sample-folder")
NAMES = os.path.join(SKILL, "examples", "names.txt")


def run(*args):
    return subprocess.run([sys.executable, SCAN] + list(args), capture_output=True, text=True)


class ScanTest(unittest.TestCase):
    def test_sample_matches_expected_output(self):
        result = run(SAMPLE, "--names", NAMES)
        with open(os.path.join(SKILL, "examples", "expected-output.txt")) as handle:
            self.assertEqual(result.stdout, handle.read())

    def test_finds_every_kind_and_masks_the_secret(self):
        text = run(SAMPLE, "--names", NAMES).stdout
        for kind in ("client-name", "email", "secret", "tenant", "ip-address"):
            self.assertIn("  " + kind + "  ", text)
        self.assertNotIn("not-a-real-key", text)

    def test_without_names_says_so(self):
        text = run(SAMPLE).stdout
        self.assertNotIn("client-name", text)
        self.assertIn("NOTE: no names file", text)

    def test_clean_copy_has_no_hits_and_original_is_unchanged(self):
        with open(os.path.join(SAMPLE, "readme.txt")) as handle:
            before = handle.read()
        with tempfile.TemporaryDirectory() as temp:
            target = os.path.join(temp, "clean")
            run(SAMPLE, "--names", NAMES, "--clean-to", target)
            self.assertTrue(run(target, "--names", NAMES).stdout.startswith("HITS: 0\n"))
            self.assertNotEqual(run(target, "--names", NAMES, "--clean-to", target).returncode, 0)
        with open(os.path.join(SAMPLE, "readme.txt")) as handle:
            self.assertEqual(before, handle.read())

    def test_output_is_ascii(self):
        with tempfile.TemporaryDirectory() as temp:
            with open(os.path.join(temp, "a.txt"), "w", encoding="utf-8") as handle:
                handle.write("contacto: josé@café.example -> a\n")
            run(temp).stdout.encode("ascii")


if __name__ == "__main__":
    unittest.main()
