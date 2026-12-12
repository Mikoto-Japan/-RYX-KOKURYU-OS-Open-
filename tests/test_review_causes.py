import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from review_causes import summarize


class ReviewCauses(unittest.TestCase):
    base = dict(case_id="R1", revision="v2", target="winner", outcome="hit",
                evidence="pre-2 / result-1")

    def test_separate_targets(self):
        result = summarize([self.base, dict(self.base, target="ticket", outcome="pending"),
                            dict(self.base, target="front_place", outcome="miss", cause="pace")])
        self.assertEqual(result["winner"]["hit"], 1)
        self.assertEqual(result["ticket"]["pending"], 1)
        self.assertEqual(result["front_place"]["causes"], {"pace": 1})

    def test_distinguish_unknown_and_pending(self):
        group = summarize([dict(self.base, outcome="miss", cause="unknown"),
                           dict(self.base, case_id="R2", outcome="pending"),
                           dict(self.base, case_id="R3", outcome="miss", cause="position")])["winner"]
        self.assertEqual(group, dict(total=3, hit=0, miss=2, pending=1,
                                     causes={"unknown": 1, "position": 1}))

    def test_different_revision_is_still_duplicate(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            summarize([self.base, dict(self.base, revision="v1")])

    def test_reject_unsupported_attribution(self):
        for changes in (dict(outcome="pending", cause="pace"), dict(outcome="miss"),
                        dict(outcome="miss", cause="luck"), dict(evidence=" "), dict(target="")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                summarize([dict(self.base, **changes)])


if __name__ == "__main__":
    unittest.main()
