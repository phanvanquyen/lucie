---
name: lucie-api-testing
description: Write and run API tests with the Lucie API client and its `lucie` command - checks in JavaScript (lc.test) on saved requests, suites run with `lucie run functional`, data files (CSV or Excel) for data-driven cases, negative cases, and a pass or fail verdict for people or CI. Use this whenever the user wants to test an API or an endpoint against a spec, write or fix test scripts or assertions in Lucie, run a collection or folder as a test suite or a regression or smoke test, run the same requests over rows of test data, understand why a Lucie run shows errors or failures, or wire Lucie tests into CI, even when they only say "write tests for this API" or "QA this endpoint". Not for load tests (lucie-performance-testing) and not for one-off calls (lucie-requests).
---

# Testing an API with Lucie

In Lucie a test is a saved request with a **post-response script** that holds checks (`lc.test`). A suite is a collection or a folder. `lucie run functional` goes through its requests in the order of the tree and reports each call. Everything you build is saved in the user's Lucie, so they can open the suite in the app, read the checks and run it again without you.

## Ground rules

- **The reference is in the command.** `lucie help agents`, then `lucie <command> --help` for every option. This skill covers the order to work in and the traps.
- **`--output json` on every command**: one JSON document on standard output, with `data` or `error`.
- **`id:<id>` to point at things**, in full; creating commands print it in `data.id`.
- **Exit codes:** 0 worked and every call passed; 1 a call had an error or a failure; 2 the command could not run.
- **This is the user's real data.** Build the suite as a new collection or folder. Change or delete what was already there only when asked.
- If `lucie` is not found on macOS, it is at `/Applications/Lucie.app/Contents/MacOS/lucie`. The scripts of this skill take the command from `--lucie <path>` or the `LUCIE_BIN` environment variable when it is not on PATH.

Saving requests, environments and authorization are covered by the lucie-requests skill; the short version is in the steps below.

## The one rule that decides how you write and read tests

Lucie counts two things, and keeps them apart:

- An **error** is a call with no response, with a **status of 400 or above**, or whose script stopped.
- A **failure** is a call that got a response but did not pass a check.

A status of 400 or above is an error **even when a check asked for exactly that status**. A test that a missing book gives 404 passes its check and is still counted as an error, so `data.passed` is false and the exit code is 1 for any suite that has negative cases. That is how Lucie defines the words, not a fault in your suite. Two things follow:

1. **Every request checks the status it expects**, first thing in its script. Then a wrong status always shows up as a failed check, and the only errors left with no failed check are the 4xx you asked for.
2. **Judge the run with `scripts/verdict.py`**, not with the exit code of the run. It reads the report and separates calls that passed, calls with a status of 400 or above that their own checks accepted, and real problems.

When you report numbers to the user, say this in a sentence ("14 calls, no failed check; the 5 errors are the 4xx responses the negative cases ask for"). A bare "5 errors" reads as five bugs.

## Workflow

### 1. List the cases before touching Lucie

From the spec, the code or what the user said, write down for each endpoint: the normal case, each documented error (validation, missing or wrong authorization, not found), the edges of each field (empty, zero, negative, very long, wrong type), and what must be true afterwards (a created thing can be read back; a deleted one is gone). The list is what the user reviews; the suite only implements it. A behaviour the spec leaves open goes into your report as a question, not into the suite as an assumption.

### 2. Environment

Host and credentials go in an environment, and it must be **active**, for the `{{variables}}` and because scripts can only store values (a token, a created id) in an active environment:

```bash
lucie environment create "Bookstore local" base=http://localhost:8080 user=ana --output json
lucie environment use "Bookstore local" --output json
```

`environment use` changes the selection the user sees in the app; tell them. `--collection <collection>` makes the environment private to the suite, which keeps test values out of their global one.

### 3. Build the suite in the order it must run

Requests run top to bottom, folder by folder. Put setup first and cleanup last:

```
Bookstore tests/
  Login                      stores {{token}}
  Books/
    Create book              stores {{book_id}}
    Get created book
    List books by author
    Delete created book
    Get deleted book         expects 404
  Validation/                run with a data file, see below
    Create book with bad input
```

```bash
lucie collection create "Bookstore tests" --output json
echo '{"auth":{"kind":"bearer","token":"{{token}}"}}' | lucie collection update id:<collection id> --json - --output json
lucie folder create "Bookstore tests/Books" --output json
lucie request create id:<folder id> --name "Create book" --method POST --url "{{base}}/books" \
  --header "Content-Type: application/json" --body '{"title":"{{title}}","author":"{{author}}","price":{{price}}}' --output json
```

Give the header `Content-Type: application/json` yourself whenever the body has a variable outside quotes (`"price":{{price}}`): such a body does not parse as JSON before the variables are filled in, and Lucie would send it as `text/plain`.

A suite should leave the server as it found it and not depend on what an earlier run left: create what you need, use unique values (`{{$guid}}`, `{{$timestamp}}`) where names must not repeat, delete what you created.

### 4. Write the checks in `.js` files and attach them

```javascript
// create-book.js
lc.test("status is 201", () => lc.response.to.have.status(201));
const book = lc.response.json();
lc.test("returns the book with an id", () => {
  lc.expect(book.id).to.be.a("number");
  lc.expect(book.title).to.equal(lc.variables.get("title"));
});
lc.test("Location points at the new book", () => lc.expect(lc.response.headers.get("Location")).to.equal("/books/" + book.id));
lc.environment.set("book_id", book.id);
```

```bash
python3 scripts/set_script.py id:<request id> --post create-book.js
```

Use the script and not `lucie request update --json` with a file that holds only the scripts: `--json` replaces the whole request, and such a file resets its method, URL, headers and body.

How to write checks that tell the truth:

- One `lc.test` per thing that can be wrong, named as a fact ("status is 201", "total counts the items"). The name is what the report shows when it fails.
- Code outside `lc.test` that throws **stops the script**: the checks after it never run, and the call becomes an error with `scriptError`. Parse the body after the status check, and keep risky reads inside a `lc.test`.
- Check the content, not only the status: a 200 with the wrong body is the bug that status-only suites miss.
- The script language is a **subset of Postman's**. `lc.sendRequest`, `lc.collectionVariables`, `postman.setNextRequest`, `require` (except `uuid`) and timers do not exist, and several `lc.expect` forms differ, some silently: `.deep.equal` compares like `.equal` (use `.eql` for objects and arrays), and `.property("a", 1)` ignores the value. **Read `references/script-api.md` before writing anything beyond status and simple equality**; it is the complete list.

### 5. Send each request once, alone

```bash
lucie request send id:<request id> --output json
```

Read `data.checks` (name and passed), `data.console` (what `console.log` printed), `data.scriptError` and `data.unresolved`. Fix the test here, where one call is in front of you, not in the middle of a run. A check that has never failed proves little: for an important one, break the expectation once and see it fail.

### 6. Run the suite, with a report

```bash
lucie run functional id:<collection id> --report run.json --output json
python3 scripts/verdict.py run.json
```

The command prints the numbers and `data.notPassed` (iteration, request, status, `reasons`, `failedChecks`), without bodies. `--report run.json` writes every call as it was sent with its response; `.csv` gives a table instead. Useful options: `--request <path>` runs only some requests (the order of the tree is kept), `--var KEY=value` sets a variable for this run, `--stop-on-failure`, `--delay <ms>`, `--iterations <n>`.

With the default concurrency of 1, scripts write to the active environment (that is how `{{token}}` reaches the next request) and those values stay there after the run. Above 1, each iteration works on its own copy and nothing is kept, so only raise `--concurrency` for suites whose iterations do not depend on each other.

### 7. Data-driven cases

A data file (`.csv` or `.xlsx`) has the variable names on the first line and one iteration per line after it. The run goes through **all** the requests of the target once per line, so put the data-driven request in its own folder and run that folder:

```csv
case,title,price,expected_status
missing title,,9.5,422
price is text,Dune,abc,422
negative price,Dune,-1,422
valid,Dune,9.5,201
```

```javascript
// bad-input.js
const expected = Number(lc.iterationData.get("expected_status"));
lc.test(lc.iterationData.get("case") + ": status is " + expected, () => lc.response.to.have.status(expected));
```

```bash
lucie run functional id:<validation folder id> --data cases.csv --report validation.json --output json
python3 scripts/verdict.py validation.json
```

- Every value from a data file is **text**: compare with `Number(...)` where you mean a number. An empty cell is an empty string.
- A column wins over `--var`, which wins over the private environment, which wins over the global one. A column named like an environment variable hides it for that run.
- Keeping the expected result in a column lets one request cover a table of cases, and the case name in the check name makes the report readable.
- The folder still needs what the requests need: if they use `{{token}}`, run the login first (the token stays in the environment), or put a login request in the folder.

### 8. Report to the user

Give the verdict first, then what they need to act on:

- The verdict and the numbers, with the sentence about expected 4xx when there are any.
- **Each mismatch between the spec and the server**: the request, the data of that iteration, what the spec says, what the server answered. `verdict.py` prints the data of the iteration with each problem; the body is in the report file.
- What you could not test and why, and questions the spec leaves open.
- Where the suite is (collection path) and the exact commands to run it again.

If you leave a script that runs the suite again, copy `verdict.py` next to it and call that copy: the folder of this skill may not exist where the user or their CI runs it.

A failed check means the server and the test disagree. Before calling it a bug, make sure the test is the one that is right: re-read the spec line, and look at the response in the report.

## In CI

```bash
lucie run functional "Bookstore tests" --var base="$API_URL" --report run.json --output json > run.out.json
code=$?
[ "$code" -eq 2 ] && exit 2                      # the run could not be done
python3 scripts/verdict.py run.json              # exit 0 pass, 1 problems
```

Keep the suite in the repository as a file (`lucie collection export "Bookstore tests" --file tests.lucie.json`, which includes its private environments and their values, secrets too) and load it on the CI machine with `lucie import tests.lucie.json`. An import always creates a new collection, so run it on a machine that starts clean, and pass what differs with `--var`.

## Reference

- `references/script-api.md`: everything a script can use, and what differs from Postman. Read it before writing scripts beyond the basics, and when a script from Postman misbehaves.
- `scripts/set_script.py`: attach `.js` files to a saved request without touching the rest of it.
- `scripts/verdict.py`: judge a functional run report by the checks of each call; `--json` for programs.
