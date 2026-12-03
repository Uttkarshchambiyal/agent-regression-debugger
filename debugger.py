"""Record a demo run and turn it into an offline regression check."""
import argparse
import json
from pathlib import Path

from planner import baseline, plan


def mock_calendar():
    return {"status": "error", "reason": "timeout"}


def record(check_calendar=mock_calendar):
    checkpoint = {"duration_minutes": 45}
    calendar_result = check_calendar()
    return {
        "version": 1,
        "checkpoint": checkpoint,
        "events": [
            {"kind": "tool_result", "tool": "calendar", "result": calendar_result},
            {"kind": "reply", "result": baseline(checkpoint, calendar_result)},
        ],
    }


def make_case(trace, expected):
    if trace["version"] != 1:
        raise ValueError("Unsupported trace version")
    saved_result = next(
        event["result"] for event in trace["events"]
        if event["kind"] == "tool_result" and event["tool"] == "calendar"
    )
    return {
        "checkpoint": trace["checkpoint"],
        "recorded_tool_result": saved_result,
        "expected": expected,
    }


def check(case, planner=plan):
    # Reuse the recorded tool result; no calendar is called in a regression test.
    actual = planner(case["checkpoint"], case["recorded_tool_result"])
    return actual == case["expected"], actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    record_cmd = commands.add_parser("record")
    record_cmd.add_argument("path", type=Path)
    case_cmd = commands.add_parser("make-case")
    case_cmd.add_argument("trace", type=Path)
    case_cmd.add_argument("expected", type=Path, help="JSON file with the correct result")
    case_cmd.add_argument("output", type=Path)
    check_cmd = commands.add_parser("check")
    check_cmd.add_argument("path", type=Path)
    check_cmd.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    try:
        if args.command in {"record", "make-case"}:
            if args.command == "record":
                result, output = record(), args.path
            else:
                result = make_case(json.loads(args.trace.read_text()), json.loads(args.expected.read_text()))
                output = args.output
            # Exclusive creation prevents accidentally overwriting the original trace.
            with output.open("x", encoding="utf-8") as file:
                json.dump(result, file, indent=2)
                file.write("\n")
            print(f"Saved {output}")
            return 0
        case = json.loads(args.path.read_text())
        passed, actual = check(case, baseline if args.baseline else plan)
        print("PASS" if passed else "FAIL")
        print("Expected:", json.dumps(case["expected"], sort_keys=True))
        print("Actual:  ", json.dumps(actual, sort_keys=True))
        return 0 if passed else 1
    except (OSError, ValueError, KeyError, StopIteration, TypeError) as exc:
        parser.exit(2, f"Cannot complete request: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
