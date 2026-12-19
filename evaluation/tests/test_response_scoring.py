"""Unit tests for scoring responses against XML evaluation datasets."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dataset_parser import XMLDatasetParser, score_response


DATASET_DIR = Path(__file__).resolve().parents[1] / "dataset"


class TestResponseScoring(unittest.TestCase):
    def test_literal_version_requires_exact_match(self):
        task = XMLDatasetParser().parse(DATASET_DIR / "evaluation_ping.xml")[0]
        for response, expected_score in (
            ("v1.0.0.143", 1),
            ("v1-0-0-143", 0),
            ("The version is v1.0.0.143", 0),
        ):
            with self.subTest(response=response):
                self.assertEqual(score_response(task, response), expected_score)

    def test_response_pattern_still_matches_substrings(self):
        task = XMLDatasetParser().parse(DATASET_DIR / "evaluation_packages.xml")[0]
        self.assertEqual(score_response(task, "Answer: YES"), 1)
