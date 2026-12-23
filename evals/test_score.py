import unittest

import score


class EvaluationTests(unittest.TestCase):
    def test_signals_do_not_count_plain_emphasis_as_labels(self):
        result = score.signals(["**원인:** 확인이 필요합니다.\n**기한**: 내일", "**두 사람**이 우편을 통해 보냈습니다."])
        self.assertEqual(result, dict(translation=1, meta=1, labels=2, words_per_sentence=3.3))

    def test_registered_cases(self):
        criteria = score.load_criteria()
        self.assertEqual(set(criteria), {p.stem for p in score.CASES.glob("*.md")})
        ids = set()
        for case, items in criteria.items():
            self.assertTrue(score.read(score.CASES / f"{case}.md").strip())
            for item in items:
                self.assertNotIn(item["id"], ids)
                ids.add(item["id"])
                self.assertIn(item["group"], {"improvement", "regression", "facts", "style", "guide"})
                if "auto" in item:
                    score.auto_check(item["auto"], "", "")

    def test_model_gates(self):
        def passed(base=19, candidate=20, control=20, runs=("1", "2"), critical=True,
                   weak=False, guide=True):
            rows = []
            for name, count in [("base", base), ("candidate", candidate), ("control", control)]:
                for run in runs if name == "control" else ("1", "2"):
                    for i in range(12):
                        rows.append(dict(variant=name, run=run, group="improvement", id=str(i),
                                         critical=False, ok=i + 12 * (int(run) - 1) < count))
                    rows.append(dict(variant=name, run=run, group="facts", id="fact",
                                     critical=True, ok=critical if name == "candidate" else True))
                    for i in range(5):
                        rows.append(dict(variant=name, run=run, group="guide", id=str(i),
                                         critical=False, ok=guide or i != 0 or run != "2"))
                    for case in ("S1", "S2", "S3", "S4"):
                        for i in range(2):
                            ok = not (weak and case == "S3" and i == 0)
                            rows.append(dict(variant=name, run=run, group="style", case=case,
                                             id=str(i), critical=False, ok=ok))
            return score.evaluate(rows, "base", "candidate", "control")["passed"]

        self.assertTrue(passed())
        self.assertFalse(passed(base=20))
        self.assertFalse(passed(control=21))
        self.assertFalse(passed(base=18, candidate=19, control=19))
        self.assertFalse(passed(runs=("1",)))
        self.assertFalse(passed(critical=False))
        self.assertFalse(passed(weak=True))
        self.assertFalse(passed(guide=False))
