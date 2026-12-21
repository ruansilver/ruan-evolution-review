"""Distribution checks. No user installation or project fixtures are touched."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
NAME = "ruan-evolution-review"


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.skills = self.base / "local skills"
        self.target = self.skills / NAME
        self.package = self.base / "install"
        shutil.copytree(ROOT / "install", self.package)

    def invoke(self, *args, succeeds=True):
        result = subprocess.run(
            [sys.executable, "-B", self.package / "install.py", "--skills-dir", self.skills, *args],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, succeeds, result.stderr)

    def test_check_is_read_only_and_install_is_idempotent(self):
        self.invoke("--check", succeeds=False)
        self.assertFalse(self.skills.exists())
        self.invoke()
        entry = self.target / "SKILL.md"
        before = entry.stat()
        self.invoke()
        self.invoke("--check")
        self.assertEqual(before.st_ino, entry.stat().st_ino)
        self.assertEqual(before.st_mtime_ns, entry.stat().st_mtime_ns)
        self.assertEqual(self.files(self.target), self.files(ROOT / "src" / NAME))

    @staticmethod
    def files(root):
        return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    def test_changed_package_rejected_before_install(self):
        (self.package / NAME / "references/intent.md").unlink()
        self.invoke(succeeds=False)
        self.assertFalse(self.target.exists())

    def test_modified_target_is_preserved(self):
        self.invoke()
        extra = self.target / "user.md"
        extra.write_text("local", encoding="utf-8")
        before = self.files(self.target)
        self.invoke(succeeds=False)
        self.invoke("--check", succeeds=False)
        self.assertEqual(before, self.files(self.target))

    def test_neighbour_and_redirected_target_are_preserved(self):
        other = self.skills / "another-skill"
        other.mkdir(parents=True)
        (other / "SKILL.md").write_text("local", encoding="utf-8")
        before = self.files(other)
        self.target.symlink_to(other, target_is_directory=True)
        self.invoke(succeeds=False)
        self.assertTrue(self.target.is_symlink())
        self.assertEqual(before, self.files(other))
