# Agent Regression Debugger

Turn a failed workflow run into an offline regression test. The first prototype uses a rule-based study planner and a mock calendar, so it needs no API key or third-party Python packages.

## The failure

The planner tries to find 45 minutes for a study session. Its calendar call times out, but the old planner reports “no slot.” A failed lookup and an empty calendar are different outcomes. The fixed planner reports that the calendar is unavailable.

## How the debugger works

1. Record the workflow checkpoint, the tool response, and the actual reply.
2. Define the expected result independently of that reply.
3. Reuse the recorded tool response as a fixture and run the planner again without calling the calendar.
4. Compare expected and actual results. A failed check exits with status 1 so it can fail CI.

## Run the prototype

These commands are for the prototype source package once it is added to the repository. Use Python 3.10 or newer.

```sh
python3 debugger.py check examples/timeout-case.json --baseline
python3 debugger.py check examples/timeout-case.json
python3 -m unittest discover -s tests -v
```

The baseline check should fail; the fixed check and test suite should pass. The checks cover a timeout, an empty calendar, and a usable slot.

## Scope

This project starts with one deterministic workflow. It does not claim to diagnose arbitrary agents automatically. A future model-backed integration will need to expose the tool responses and workflow state required for each test.
