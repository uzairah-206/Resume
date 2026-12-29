import unittest
from pathlib import Path

from src.match import compare_keywords, keyword_gap
from src.report import build_report


class AnalysisTests(unittest.TestCase):
    def test_sample_job(self):
        job = Path(__file__).with_name("sample_data").joinpath("jd_swe_intern.txt").read_text(encoding="utf-8")
        matched, gaps = compare_keywords(job, "Python. SQL, ReactJS, REST APIs, NodeJS and Amazon Web Services.")
        self.assertEqual(set(matched), {"Python", "SQL", "React", "RESTful APIs", "Node.js", "AWS"})
        self.assertIn("JavaScript", gaps)
        self.assertIn("TypeScript", gaps)
        self.assertIn("problem-solving", gaps)
        self.assertNotIn("Software Engineer", gaps)
        self.assertEqual(keyword_gap(job, "Python SQL React REST Node.js AWS", 3), gaps[:3])

    def test_download(self):
        matched, gaps = compare_keywords("C++/C#/.NET, CI/CD and Go", "C++ and CI/CD")
        self.assertEqual(matched, ["C++", "CI/CD"])
        self.assertEqual(set(gaps), {"C#", ".NET", "Go"})
        report = build_report(0.412, gaps, [], matched, 80)
        for text in ("41.2 / 100", "2 of 5", "C++", "C#", "Suggested edits"):
            self.assertIn(text, report)
        self.assertIn("No missing terms detected", build_report(1, [], []))
