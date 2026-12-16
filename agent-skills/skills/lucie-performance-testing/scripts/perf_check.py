#!/usr/bin/env python3
"""Check the result of a Lucie performance run against limits, request by request.

    lucie run performance id:<collection id> --users 20 --duration 60 --report perf.json --yes --output json > perf.out.json
    python3 perf_check.py perf.out.json --max-p95 300 --max-error-rate 1
    python3 perf_check.py perf.json --max-p95 300 --limit "Search books:p95=800" --json

Why this exists: "lucie run performance" exits with 0 whenever the run lasted its whole duration,
whatever the response times and the error rate were. Whether the run met its limits is for the caller
to decide, and this does it the same way every time.

It reads either the JSON the command printed (--output json) or the file it wrote (--report <file.json>).

Limits, each one optional, apply to every request and to the total:
  --max-avg, --max-p50, --max-p90, --max-p95, --max-p99    response time, in milliseconds
  --max-error-rate, --max-failure-rate                     in percent (1 means 1%)
  --min-throughput                                         calls per second, checked on the total only
  --limit "<request name>:p95=800,error-rate=5"            other limits for one request; can be repeated

A run that stopped early, or during which the computer that sent the load could not keep up, is
reported and makes the verdict FAIL unless --allow-incomplete is given: its numbers do not describe
the load that was asked for.

Exit code: 0 when every limit is met, 1 when one is not, 2 when the result cannot be read.
"""
import argparse
import json
import sys

TIME_LIMITS = ("avg", "p50", "p90", "p95", "p99")
RATE_LIMITS = {"error-rate": "errorRate", "failure-rate": "failureRate"}


def stop(message):
    print("perf_check: " + message, file=sys.stderr)
    sys.exit(2)


def load(path):
    try:
        document = json.load(sys.stdin if path == "-" else open(path, encoding="utf-8"))
    except (OSError, ValueError) as error:
        stop("cannot read the result: %s" % error)
    if document.get("format") == "lucie-cli":
        if "error" in document:
            stop("the run did not happen: " + str(document["error"].get("message", document["error"])))
        data = document.get("data") or {}
        if data.get("run") != "performance":
            stop('this is not the result of "lucie run performance"')
        return data, data.get("requests") or [], data.get("total") or {}
    if document.get("format") == "lucie-performance-run":
        summary = document.get("summary") or {}
        return document, summary.get("requests") or [], summary.get("total") or {}
    stop('not a performance run: expected the output of "lucie run performance --output json" or its --report file')


def parse_limit(text):
    name, separator, rest = text.rpartition(":")
    if not separator or not name:
        stop('--limit is "<request name>:p95=800,error-rate=5", got "%s"' % text)
    limits = {}
    for part in rest.split(","):
        key, equals, value = part.partition("=")
        key = key.strip()
        if not equals or key not in TIME_LIMITS + tuple(RATE_LIMITS):
            stop('unknown limit "%s" in --limit; use %s' % (part, ", ".join(TIME_LIMITS + tuple(RATE_LIMITS))))
        try:
            limits[key] = float(value)
        except ValueError:
            stop('the value of "%s" in --limit is not a number' % part)
    return name, limits


def check(row, limits):
    """The limits one row does not meet, as readable sentences."""
    broken = []
    for key in TIME_LIMITS:
        if key in limits and row.get("responseTime", {}).get(key, 0) > limits[key]:
            broken.append("%s response time %.1f ms is above %g ms" % (key, row["responseTime"][key], limits[key]))
    for key, field in RATE_LIMITS.items():
        if key in limits and row.get(field, 0) > limits[key]:
            broken.append("%s %.2f%% is above %g%%" % (key.replace("-", " "), row[field], limits[key]))
    return broken


def main():
    parser = argparse.ArgumentParser(description="Check a Lucie performance run against limits.")
    parser.add_argument("result", help="output of the command (--output json) or its --report file; - for standard input")
    for key in TIME_LIMITS:
        parser.add_argument("--max-" + key, type=float, metavar="MS")
    parser.add_argument("--max-error-rate", type=float, metavar="PERCENT")
    parser.add_argument("--max-failure-rate", type=float, metavar="PERCENT")
    parser.add_argument("--min-throughput", type=float, metavar="PER_SECOND")
    parser.add_argument("--limit", action="append", default=[], metavar="NAME:KEY=VALUE,...")
    parser.add_argument("--allow-incomplete", action="store_true", help="do not fail a run that stopped early or overloaded this computer")
    parser.add_argument("--json", action="store_true", help="print one JSON document instead of text")
    args = parser.parse_args()

    run, requests, total = load(args.result)
    common = {key: getattr(args, "max_" + key) for key in TIME_LIMITS if getattr(args, "max_" + key) is not None}
    if args.max_error_rate is not None:
        common["error-rate"] = args.max_error_rate
    if args.max_failure_rate is not None:
        common["failure-rate"] = args.max_failure_rate
    special = dict(parse_limit(text) for text in args.limit)
    names = [row.get("name") for row in requests]
    for name in special:
        if name not in names:
            stop('--limit names "%s", but the run has: %s' % (name, ", ".join('"%s"' % n for n in names)))
    if not common and not special and args.min_throughput is None:
        stop("no limit given, so there is nothing to check; see --help")

    rows = []
    for row in requests + [dict(total, name="TOTAL")]:
        limits = dict(common, **special.get(row.get("name"), {}))
        broken = check(row, limits) if row.get("calls") else ["no call was made"]
        rows.append({"name": row.get("name"), "row": row, "broken": broken})
    if args.min_throughput is not None and total.get("throughput", 0) < args.min_throughput:
        rows[-1]["broken"].append("throughput %.1f/s is below %g/s" % (total.get("throughput", 0), args.min_throughput))

    warnings = []
    config = run.get("config") or {}
    stopped = run.get("stop")
    if stopped:
        warnings.append(
            "the run stopped itself after %.1f s of %s s (%s)"
            % ((stopped.get("atMs") or 0) / 1000, config.get("durationS", "?"), stopped.get("reason", "unknown reason"))
        )
    elif run.get("status") not in (None, "done"):
        warnings.append("the run did not finish: status %s" % run.get("status"))
    if run.get("overloadedAtMs") is not None:
        warnings.append(
            "the computer sending the load could not keep up from %.1f s on: numbers after that are too pessimistic. "
            "Use fewer virtual users, a delay, or --no-scripts." % (run["overloadedAtMs"] / 1000)
        )

    limits_met = not any(entry["broken"] for entry in rows)
    verdict = "PASS" if limits_met and (args.allow_incomplete or not warnings) else "FAIL"

    if args.json:
        json.dump(
            {
                "verdict": verdict,
                "virtualUsers": config.get("virtualUsers"),
                "durationS": config.get("durationS"),
                "warnings": warnings,
                "requests": [
                    {
                        "name": entry["name"],
                        "calls": entry["row"].get("calls"),
                        "throughput": entry["row"].get("throughput"),
                        "responseTime": entry["row"].get("responseTime"),
                        "errorRate": entry["row"].get("errorRate"),
                        "failureRate": entry["row"].get("failureRate"),
                        "passed": not entry["broken"],
                        "limitsNotMet": entry["broken"],
                    }
                    for entry in rows
                ],
            },
            sys.stdout,
            indent=1,
        )
        print()
    else:
        print("Performance run: %s virtual users, %s s" % (config.get("virtualUsers", "?"), config.get("durationS", "?")))
        width = max(len(str(entry["name"])) for entry in rows)
        print("  %-*s  %8s  %8s  %8s  %8s  %8s  %7s  %s" % (width, "request", "calls", "per s", "avg ms", "p95 ms", "p99 ms", "errors", "result"))
        for entry in rows:
            row, time = entry["row"], entry["row"].get("responseTime", {})
            print(
                "  %-*s  %8s  %8.1f  %8.1f  %8.1f  %8.1f  %6.2f%%  %s"
                % (width, entry["name"], row.get("calls", 0), row.get("throughput", 0), time.get("avg", 0), time.get("p95", 0), time.get("p99", 0), row.get("errorRate", 0), "ok" if not entry["broken"] else "NOT MET")
            )
            for sentence in entry["broken"]:
                print("  %-*s    %s" % (width, "", sentence))
        for warning in warnings:
            print("\nWarning: " + warning)
        print("\nVERDICT: " + verdict)

    sys.exit(0 if verdict == "PASS" else 1)


if __name__ == "__main__":
    main()
