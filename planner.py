"""The demo workflow. No model or real calendar access."""

def baseline(checkpoint, calendar_result):
    """Old behavior: collapses a timeout into an empty calendar."""
    if calendar_result["status"] == "error":
        return {"status": "no_slot"}
    return plan(checkpoint, calendar_result)


def plan(checkpoint, calendar_result):
    """Fixed behavior: distinguish a failed lookup from no availability."""
    if calendar_result["status"] == "error":
        return {"status": "unavailable", "reason": calendar_result["reason"]}
    duration = checkpoint["duration_minutes"]
    for start, end in sorted(calendar_result["slots"]):
        if end - start >= duration:
            return {"status": "scheduled", "start": start, "end": start + duration}
    return {"status": "no_slot"}
