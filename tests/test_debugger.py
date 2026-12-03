import copy
import unittest

from debugger import check, make_case, record
from planner import baseline, plan


class RegressionTests(unittest.TestCase):
    def test_calendar_timeout_fails_on_baseline_and_passes_after_fix(self):
        calls = []

        def calendar():
            calls.append("lookup")
            return {"status": "error", "reason": "timeout"}

        trace = record(calendar)
        original = copy.deepcopy(trace)
        case = make_case(trace, {"status": "unavailable", "reason": "timeout"})
        self.assertEqual(check(case, baseline), (False, {"status": "no_slot"}))
        self.assertTrue(check(case)[0])
        self.assertEqual(trace, original)
        self.assertEqual(calls, ["lookup"])

    def test_empty_calendar_is_not_a_timeout(self):
        self.assertEqual(
            plan({"duration_minutes": 45}, {"status": "ok", "slots": []}),
            {"status": "no_slot"},
        )

    def test_valid_slot_uses_requested_duration(self):
        self.assertEqual(
            plan({"duration_minutes": 45}, {"status": "ok", "slots": [[1140, 1200]]}),
            {"status": "scheduled", "start": 1140, "end": 1185},
        )
