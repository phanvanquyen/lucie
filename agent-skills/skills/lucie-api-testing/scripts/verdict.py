#!/usr/bin/env python3
"""Decide whether a Lucie functional run passed, judging each call by its own checks.

    lucie run functional id:<collection id> --report run.json --output json
    python3 verdict.py run.json            # text for people
    python3 verdict.py run.json --json     # one JSON document

Why this exists: Lucie counts every call with a status of 400 or above as an error, also when a check
of that call asked for exactly that status (a test that a missing book gives 404). The exit code of
"lucie run functional" is therefore 1 for any suite that has negative cases. This reads the report
(--report, format "lucie-run") and sorts the calls:

  passed            status below 400, no check failed
  expected status   status 400 or above, and every check of the call passed (at least one check ran)
  problem           a check failed, a script stopped, there was no response, a {{variable}} had no
                    value, or the status is 400 or above and no check of the call ran to accept it

It only works when each request checks the status it expects: a call whose only check is unrelated to
the status would be accepted here with any status.

Exit code: 0 when there is no problem, 1 when there is at least one, 2 when the report cannot be read.
"""
import argparse
import json
import sys


def problems_of(result):
    """The reasons one call of the report is a problem; an empty list when it is fine."""
    reasons = []
    script = result.get("script") or {}
    logs = script.get("logs") or []
    response = result.get("response")
    passed_checks = sum(1 for line in logs if line.get("level") == "pass")

    if result.get("error"):
        error = result["error"]
        reasons.append("no response: " + (error.get("message", str(error)) if isinstance(error, dict) else str(error)))
    elif not response:
        reasons.append("no response")
    for name in result.get("unresolved") or []:
        reasons.append("variable with no value: {{%s}}" % name)
    if script.get("error"):
        error = script["error"]
        reasons.append("script stopped: " + (error.get("message", str(error)) if isinstance(error, dict) else str(error)).splitlines()[0])
    for line in logs:
        if line.get("level") == "fail":
            reasons.append("check not passed: " + line.get("message", ""))
    if response and response.get("status", 0) >= 400 and passed_checks == 0 and not reasons:
        reasons.append("status %s %s, and no check of this call accepts it" % (response["status"], response.get("statusText", "")))
    return reasons


def describe(result):
    request = result.get("request") or {}
    response = result.get("response") or {}
    return {
        "iteration": result.get("iteration"),
        "request": result.get("name"),
        "method": request.get("method"),
        "url": request.get("url"),
        "status": response.get("status"),
        "data": result.get("data") or {},
    }


def main():
    parser = argparse.ArgumentParser(description="Judge a Lucie functional run by the checks of each call.")
    parser.add_argument("report", help='the file written by "lucie run functional --report <file.json>"; - for standard input')
    parser.add_argument("--json", action="store_true", help="print one JSON document instead of text")
    args = parser.parse_args()

    try:
        document = json.load(sys.stdin if args.report == "-" else open(args.report, encoding="utf-8"))
    except (OSError, ValueError) as error:
        print("verdict: cannot read the report: %s" % error, file=sys.stderr)
        sys.exit(2)
    if document.get("format") == "lucie-cli":
        print('verdict: this is the output of the command, not the report. Run with "--report run.json" and give that file.', file=sys.stderr)
        sys.exit(2)
    if document.get("format") != "lucie-run" or not isinstance(document.get("results"), list):
        print('verdict: not a functional run report (format "lucie-run"). Write one with "lucie run functional ... --report run.json".', file=sys.stderr)
        sys.exit(2)

    passed, expected, problems = [], [], []
    for result in document["results"]:
        entry = describe(result)
        reasons = problems_of(result)
        if reasons:
            entry["reasons"] = reasons
            problems.append(entry)
        elif (entry["status"] or 0) >= 400:
            expected.append(entry)
        else:
            passed.append(entry)

    verdict = "PASS" if not problems else "FAIL"
    if not document["results"]:
        verdict = "FAIL"
        problems.append({"request": None, "reasons": ["the run made no call"]})

    if args.json:
        json.dump(
            {
                "verdict": verdict,
                "run": document.get("name"),
                "calls": len(document["results"]),
                "passed": len(passed),
                "expectedStatus": expected,
                "problems": problems,
            },
            sys.stdout,
            indent=1,
        )
        print()
    else:
        print('Functional run "%s": %d calls' % (document.get("name"), len(document["results"])))
        print("  passed            %d" % len(passed))
        print("  expected status   %d   (status 400 or above, accepted by the checks of the call)" % len(expected))
        print("  problems          %d" % len(problems))
        if problems:
            print("\nProblems:")
            for entry in problems:
                if entry["request"] is None:
                    print("  " + entry["reasons"][0])
                    continue
                print("  [%s] %s  %s %s -> %s" % (entry["iteration"], entry["request"], entry["method"], entry["url"], entry["status"] or "no response"))
                for reason in entry["reasons"]:
                    print("      " + reason)
                if entry["data"]:
                    print("      data: " + ", ".join("%s=%s" % pair for pair in entry["data"].items()))
        if expected:
            print("\nExpected status (Lucie counts these as errors):")
            for entry in expected:
                print("  [%s] %s -> %s" % (entry["iteration"], entry["request"], entry["status"]))
        print("\nVERDICT: " + verdict)

    sys.exit(0 if verdict == "PASS" else 1)


if __name__ == "__main__":
    main()
