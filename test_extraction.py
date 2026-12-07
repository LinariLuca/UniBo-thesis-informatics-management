"""Tests for ESTRAZIONE.py on small repositories created on the fly (no internet needed)."""

import json
import os
import subprocess
import tempfile
import unittest
from unittest import mock

import Estra1
import ESTRAZIONE


def git(folder, *args, when=None):
    env = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_COMMITTER_NAME="T", GIT_AUTHOR_EMAIL="t@x.it", GIT_COMMITTER_EMAIL="t@x.it")
    if when:
        env.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    subprocess.run(["git", "-C", folder, *args], check=True, capture_output=True, env=env)


def make_repo(root, name, commits):
    """commits: list of (file name, date); every commit adds a line to that file."""
    folder = os.path.join(root, name)
    os.makedirs(folder)
    git(folder, "init", "-q")
    for number, (filename, when) in enumerate(commits):
        with open(os.path.join(folder, filename), "a") as f:
            f.write(f"line {number}\n")
        git(folder, "add", ".")
        git(folder, "commit", "-qm", f"commit {number}", when=when)
    return folder


class ExtractionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.repo = make_repo(self.root, "demo", [("a.txt", "2021-01-01T10:00:00"), ("README.md", "2021-01-03T10:00:00"),
                                                  ("a.txt", "2021-02-03T11:00:00"), ("readme.txt", "2021-02-04T11:00:00")])

    def tearDown(self):
        self.tmp.cleanup()

    def test_counts_and_selected_commits(self):
        data = ESTRAZIONE.analyze_repository(self.repo, "README")  # the filter is case-insensitive
        self.assertEqual(data["project"], "demo")
        self.assertEqual(data["number_of_commits"], 4)
        self.assertEqual(data["number_of_SELECTED_commits"], 2)
        self.assertEqual([c["progressive_commit_number"] for c in data["SELECTED_commits"]], [2, 4])
        self.assertEqual((data["number_of_authors"], data["number_of_author_selected"]), (1, 1))
        self.assertEqual((data["first-commit-timestamp"], data["last-commit-timestamp"]), ("2021-01-01 00:00:00", "2021-02-04 00:00:00"))

    def test_a_filter_that_matches_nothing(self):
        data = ESTRAZIONE.analyze_repository(self.repo, "license")
        self.assertEqual((data["number_of_SELECTED_commits"], data["SELECTED_commits"]), (0, []))

    def test_each_repository_has_its_own_counters(self):
        other = make_repo(self.root, "other", [("a.txt", "2021-05-01T10:00:00")])
        self.assertEqual(ESTRAZIONE.analyze_repository(self.repo, "readme")["number_of_commits"], 4)
        self.assertEqual(ESTRAZIONE.analyze_repository(other, "readme")["number_of_commits"], 1)

    def test_extraction_writes_one_json_per_repository_and_survives_a_broken_one(self):
        urls = os.path.join(self.root, "urls.txt")
        with open(urls, "w") as f:
            f.write(f"{self.repo}\n\n/does/not/exist\n")  # blank line and a broken repository
        out = os.path.join(self.root, "out")
        fine = mock.Mock(status_code=200)
        with mock.patch("ESTRAZIONE.requests.get", return_value=fine):
            ESTRAZIONE.extraction(urls, out, "readme", assume_yes=True)
        self.assertEqual(os.listdir(out), ["demo.json"])
        with open(os.path.join(out, "demo.json")) as f:
            self.assertEqual(json.load(f)["number_of_commits"], 4)

    def test_existing_output_folder_is_kept_if_the_user_says_no(self):
        out = os.path.join(self.root, "out")
        os.makedirs(out)
        keep = os.path.join(out, "keep.json")
        open(keep, "w").close()
        urls = os.path.join(self.root, "urls.txt")
        with open(urls, "w") as f:
            f.write(self.repo + "\n")
        with mock.patch("builtins.input", return_value="n"), self.assertRaises(SystemExit):
            ESTRAZIONE.extraction(urls, out, "readme")
        self.assertTrue(os.path.exists(keep))

    def test_estra1_counters_restart_for_every_repository(self):
        other = make_repo(self.root, "other", [("a.txt", "2021-05-01T10:00:00"), ("README.md", "2021-05-02T10:00:00")])
        urls = os.path.join(self.root, "urls.txt")
        with open(urls, "w") as f:
            f.write(f"{self.repo}\n{other}\n")  # "demo" has 4 commits, "other" has 2
        out = os.path.join(self.root, "out")
        with mock.patch("Estra1.requests.get", return_value=mock.Mock(status_code=200)):
            Estra1.extraction(urls, out)
        counts = {}
        for name in ("demo", "other"):
            with open(os.path.join(out, name + ".json")) as f:
                data = json.load(f)
            counts[name] = (data["number_of_commits"], data["number_of_README_commits"])
        self.assertEqual(counts, {"demo": (4, 2), "other": (2, 1)})


if __name__ == "__main__":
    unittest.main()
