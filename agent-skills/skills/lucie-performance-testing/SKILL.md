---
name: lucie-performance-testing
description: Load-test an API with the Lucie API client and its `lucie run performance` command - virtual users sending the requests of a collection or folder for a set time - and turn the result into a pass or fail against limits on response time (p95, p99), latency, throughput and error rate. Use this whenever the user wants a load, stress, soak or performance test or a benchmark of an HTTP API with Lucie, asks how many users or requests per second an endpoint can take, wants to compare response times before and after a change, needs a performance gate in CI, or wants help reading a Lucie performance run, even when they only say "check if this endpoint holds up under load". Not for checking that an API behaves correctly (lucie-api-testing).
---

# Load-testing an API with Lucie

`lucie run performance` starts a number of **virtual users**. Each one goes through the selected requests in the order of the tree, again and again, for the duration of the run, with its own variables, cookies and connections. Lucie measures every call: response time, latency (time to the first byte), throughput, errors and failures.

## Before any load is sent

A performance run puts real load on a real server. It can slow a service down for its users, fill a database with test rows, trip rate limits and alerts, and cost money.

- Run it only against a server the user has told you they own or are allowed to load-test. A URL found in a collection is not that permission. When the target is shared or looks like production, ask before sending anything.
- The command asks for confirmation, and with nobody at the terminal it refuses unless `--yes` is given. Add `--yes` when the user asked for this load test on this target, and for the size you are about to send.
- Requests that create, change or delete data do so thousands of times. Say what will be written before the run, or keep to reads.
- Start small (a few users, 10 to 30 seconds) and read the result before sending the load that was asked for.

## Ground rules

- **The reference is in the command.** `lucie help agents` and `lucie run performance --help` have every option. This skill covers the order to work in and how to read the numbers.
- **`--output json` on every command**: one JSON document on standard output, with `data` or `error`. **`id:<id>`** to point at things.
- If `lucie` is not found on macOS, it is at `/Applications/Lucie.app/Contents/MacOS/lucie`.
- A performance run writes nothing to the environments, the cookie jar or the history.

## Workflow

### 1. Make the requests work once

The run uses saved requests (the lucie-requests skill covers saving them). Put the ones for this test in a collection or folder of their own, then prove that each of them works:

```bash
lucie run functional id:<folder id> --output json      # data.errors and data.failures must be 0
```

A load test of requests that answer 401 measures how fast the server says no. Check authorization, variables and bodies here, with one call each, not in the result of a 60-second run.

**Tokens and other values from a login:** a virtual user starts with the variables of the active environments as they are when the run begins. Send the login request once before the run so that `{{token}}` is stored in the environment, and leave the login out of the run (`--request` picks what runs) unless logging in is what you want to load. What a script sets during the run is seen only by its own virtual user and is not saved.

### 2. Decide the load and write it down

| Option | Meaning |
|---|---|
| `--users <n>` | Virtual users at the same time, 1 to 1000 (default 10) |
| `--duration <seconds>` | 10 to 3600 (default 60) |
| `--ramp-up-from <n>`, `--ramp-up-period <seconds>` | Start with that many users and grow evenly to `--users`; the period defaults to half the duration |
| `--delay <ms>` | Pause between two calls of the same virtual user (default 0: as fast as the server answers) |
| `--request <path>` | Run only these requests; can be repeated |
| `--data <file>` | CSV or Excel; every iteration of any virtual user takes the next line and starts over at the end |
| `--no-scripts` | Do not run the scripts of the requests |
| `--stop-on-error-rate <percent>` | Stop when the errors of the last 10 seconds go above this |
| `--timeout <ms>` | Give up on a call after this long |

Things to know when choosing:

- **Users are not requests per second.** Each user waits for its answer before sending the next call, so throughput is about `users / (response time + delay)`. With no delay, 20 users against a 5 ms endpoint send about 4000 calls a second. To aim at a rate, set `--delay`: 50 users with `--delay 1000` send a little under 50 calls a second.
- **All selected requests run in turn in every user**, so a slow request holds back the fast ones in the same run: next to a 250 ms call, a 5 ms endpoint gets about 4 calls a second from each user instead of 200. When the question is whether each endpoint holds up under N users, run each one alone (`--request`); run them together when the question is about a user journey.
- **Scripts cost time on the computer that sends the load**, not on the server. Keep them when a check is part of what you measure; use `--no-scripts` to measure raw capacity. Without scripts no call can be a failure.
- **A ramp-up** shows at which number of users the response time starts to climb, and lets caches and connection pools warm before the full load.
- `--stop-on-error-rate` is the safety net for a server that starts to fall over: use it on anything that is not yours alone.

### 3. Run it, and keep the files

```bash
lucie run performance id:<folder id> --users 20 --duration 60 \
  --report perf.json --yes --output json > perf.out.json
```

Standard output is the summary. `--report perf.json` also writes the measures of each second and samples of the errors (format `lucie-performance-run`); `.csv` writes the table of measures. Keep both files: they are the evidence, and the app's own Download results button writes the same report.

Exit code: 0 when the run lasted its whole duration, **whatever the response times and the error rate were**; 1 when it stopped itself because of `--stop-on-error-rate`; 2 when it could not run or was not confirmed. An exit code of 0 says the run finished, not that the server did well.

### 4. Read the result

In `data` of the output (the report file has the same rows under `summary`):

| Field | Meaning |
|---|---|
| `requests[]`, `total` | One row for each request, and one for all of them |
| `calls`, `throughput` | Calls finished, and calls per second, errors included |
| `responseTime`, `latency` | Milliseconds: `avg`, `min`, `max`, `p50`, `p90`, `p95`, `p99`. Response time runs to the last byte; latency to the first |
| `errors`, `errorRate` | Calls with no response, a status of 400 or above, or a script that stopped. The rate is in **percent** |
| `failures`, `failureRate` | Calls that got a response but did not pass a check of their script |
| `errors[]` at the top of `data` | The errors by kind (`status:401`, timeouts, connection errors), with the requests they hit |
| `stop` | Why the run stopped itself, when it did, and with how many users; null when it ran to the end |
| `overloadedAtMs` | When the computer **sending** the load could not keep up; null when it never happened |
| `config` | The load that was really used; quote it in the report |

How to read them:

- **Look at the errors before the times.** Failed calls are often fast, so a run full of errors can show beautiful response times. A response time means something only next to its error rate.
- **Use percentiles, not the average.** `p95` is the time that 95 of 100 calls stayed under. The average hides the slow tail that users notice; `max` is a single call and mostly noise.
- **`overloadedAtMs` set means the numbers after that moment are too pessimistic**: the limit was this computer, not the server. Run again with fewer users, a delay, or `--no-scripts`, or say plainly that the server's limit was not reached.
- **A response time much larger than the latency** points at large bodies or a slow network rather than slow server work.
- **One run is one sample.** For a comparison (before and after a change, or two endpoints) use the same configuration and the same data, run each side more than once, and only call a difference real when it is larger than the spread between runs of the same side.

### 5. Check the limits with the script

```bash
python3 scripts/perf_check.py perf.out.json --max-p95 300 --max-error-rate 1
python3 scripts/perf_check.py perf.out.json --max-p95 300 --limit "Search books:p95=800" --min-throughput 100
```

It prints one row for each request with the limits it did not meet, warns when the run stopped early or overloaded this computer (and then fails the verdict, because such numbers do not describe the load that was asked for), and exits with 0 or 1, which is what a CI step needs. `--json` prints the same as one JSON document. `--help` lists every limit. Limits come from the user; when they gave none, report the numbers and ask what is acceptable instead of inventing a limit.

### 6. Report

Lead with the answer to the question that was asked, for each endpoint. Then:

- The load: users, duration, ramp-up, delay, with or without scripts, and the target host.
- A row for each request: calls, throughput, p50, p95, p99, error rate, and which limit it missed.
- What the errors were (`status:500`, timeouts) and on which requests.
- Anything that weakens the result: an early stop, `overloadedAtMs`, a server on the same computer as the load generator (they compete for the CPU), a short duration, a single run.
- Where the files are (`perf.out.json`, `perf.json`) and the exact commands, so the run and the check can be repeated. If the commands use `perf_check.py`, copy it next to the results: the folder of this skill may not exist where the user runs them.

Say what the run showed and no more: "p95 stayed under 200 ms with 20 users for 60 seconds" is a result; "the API can handle production traffic" is not.
