# What a Lucie script can use

A request has two scripts: `preRequest` runs before the variables are filled in (what it sets is used by that same call), `postResponse` runs when the response has arrived. Collections and folders have no scripts. The language is JavaScript with the objects below and nothing else: no network, no files, no timers, no modules. A loop that runs too long is stopped and reported as a script error.

Contents: [Checks](#checks) · [pm.expect](#pmexpect) · [Response](#response) · [Request](#request) · [Variables](#variables) · [Other](#other) · [Coming from Postman](#coming-from-postman)

## Checks

```javascript
pm.test("name shown in the report", () => {
  // throws -> the check fails with the message of the error
});
```

- The function runs at once and must be synchronous. There is no `done` callback and no `async`.
- A check that fails does not stop the script; the next `pm.test` still runs.
- An error thrown **outside** `pm.test` stops the script. The call then counts as an error (`scriptError`), and later checks never run.

## pm.expect

`pm.expect(value)` followed by a chain. These words do nothing and only make it read well: `to`, `be`, `been`, `have`, `and`, `deep`. `not` reverses what follows.

| Form | Passes when |
|---|---|
| `.equal(x)`, `.equals(x)` | `value === x` |
| `.eql(x)` | same content, compared as JSON text; use it for objects and arrays (the order of the keys counts) |
| `.above(n)`, `.below(n)`, `.least(n)`, `.most(n)` | `>`, `<`, `>=`, `<=` |
| `.include(x)`, `.contain(x)` | a string contains the text `x`, or an array contains the item `x` (`indexOf`) |
| `.property("name")` | the object has that key of its own |
| `.lengthOf(n)`, `.length(n)` | `value.length === n` |
| `.oneOf([a, b])` | the list contains `value` |
| `.match(/re/)` | the regular expression matches |
| `.a("type")`, `.an("type")` | `"array"` for arrays; otherwise `typeof value === type` (`"string"`, `"number"`, `"boolean"`, `"object"`, `"undefined"`) |
| `.ok`, `.true`, `.false`, `.null`, `.undefined`, `.exist`, `.empty` | truthy; exactly true; exactly false; null; undefined; neither null nor undefined; no keys or zero length |

Traps, each of which makes a check pass or fail for the wrong reason:

- `.deep.equal(obj)` is `.equal(obj)`: `deep` does nothing, so two objects with the same content are **not** equal. Use `.eql`.
- `.property("name", value)` ignores `value`. Check the value separately: `pm.expect(body.name).to.equal(value)`.
- `.include({...})` on an object and `.keys(...)`, `.members(...)`, `.closeTo(...)`, `.string(...)`, `.within(...)`, `.lengthOf.above(...)`, `.throw()` do not exist: the call throws a TypeError and the check fails with a message about a function that is not there.
- `.a("object")` is true for `null` and for arrays, as `typeof` says. Use `.a("array")` for arrays, and pair `"object"` with `.exist` or a check of a key.
- `.a("number")` is true for `NaN`. `Number("abc")` is `NaN`.
- After `.not`, everything later in the same chain stays reversed. Start a new `pm.expect` instead of chaining on.

## Response

Only in `postResponse`.

| | |
|---|---|
| `pm.response.code` | status as a number, e.g. `201` |
| `pm.response.status` | status text, e.g. `"Created"` |
| `pm.response.responseTime` | milliseconds until the last byte arrived |
| `pm.response.responseSize` | size of the body in bytes |
| `pm.response.text()` | body as text |
| `pm.response.json()` | body parsed as JSON; throws when it is not JSON (an empty 204 body, an HTML error page) |
| `pm.response.headers.get(name)`, `.has(name)`, `.toObject()`, `.all()` | header names are matched without regard to case |
| `pm.response.to.have.status(201)` or `("Created")` | throws unless the status is that code or that text |
| `pm.response.to.have.header(name)` | throws unless the header is there |
| `pm.response.to.be.ok` | throws unless the status is 2xx |

There is no `pm.response.to.have.jsonBody`, `.to.be.success`, `.to.be.json` or `pm.cookies`. Read a cookie from the `Set-Cookie` header.

## Request

| | |
|---|---|
| `pm.request.method` | read anywhere; assign it in `preRequest` to change the method |
| `pm.request.url` | the URL as saved, variables not filled in; read only |
| `pm.request.headers.get(name)`, `.has(name)`, `.toObject()`, `.all()` | |
| `pm.request.headers.add(name, value)`, `.upsert(name, value)`, `.remove(name)` | `preRequest` only; elsewhere they throw |
| `pm.request.body.raw` | read anywhere; assign it in `preRequest` (an object is turned into JSON text) |

## Variables

`{{name}}` in a request, and `pm.variables.get(name)` in a script, take the first value found in this order: variables set by a script for this call, the data file, `--var` of the run, the active private environment of the collection, the active global environment. A name that is found nowhere stays as the text `{{name}}` and is listed in `unresolved`.

| | |
|---|---|
| `pm.variables.get(name)`, `.has(name)`, `.toObject()` | read through the order above |
| `pm.variables.set(name, value)`, `.unset(name)` | lives for **this call only**: set in `preRequest`, it is used by the request and visible in its `postResponse`, and gone for the next request |
| `pm.variables.replaceIn("text with {{name}}")` | fills variables into a text |
| `pm.environment.get/has/set/unset/toObject`, `pm.environment.name` | the active private environment of the collection; when the collection has none active, the active global environment |
| `pm.globals.get/has/set/unset/toObject` | the active global environment |
| `pm.iterationData.get(name)`, `.has(name)`, `.toObject()` | the line of the data file for this iteration; every value is text |

- **To pass a value to a later request, use `pm.environment.set`.** `pm.variables.set` does not reach it.
- Writing needs an active environment. With none, `set` throws `no active Environment to write to` and the script stops.
- Values are stored as text: `set("n", 5)` stores `"5"`, an object is stored as its JSON text. Convert when reading: `Number(pm.environment.get("n"))`, `JSON.parse(...)`.
- In a run with a concurrency above 1, and in every performance run, what a script sets is seen only by that iteration (or that virtual user) and is not saved.
- Dynamic variables, new at every use: `{{$guid}}`, `{{$timestamp}}` (seconds), `{{$isoTimestamp}}`, `{{$randomInt}}` (0 to 1000). In a script: `pm.variables.replaceIn("{{$guid}}")`.

## Other

| | |
|---|---|
| `console.log`, `.info`, `.debug`, `.warn`, `.error` | shown in `data.console` of `request send` and in the Console of the app |
| `pm.info.requestName` | name of the request |
| `pm.info.iteration` | iteration of the run, **starting at 0** (the report numbers them from 1) |
| `pm.info.eventName` | `"prerequest"` or `"test"` |
| `crypto.randomUUID()`, `require("uuid").v4()` | a new UUID |
| `btoa(text)`, `atob(text)` | base64, for Latin-1 text |

## Coming from Postman

`lucie import` keeps the scripts of the requests as they are, removes the scripts of the collection and its folders, turns collection variables into a private environment (not active until `lucie environment use <name> --collection <collection>`), and lists all of this in `data.report`. These are the lines that then fail when a kept script runs, and what to write instead:

| Postman | In Lucie |
|---|---|
| `pm.sendRequest(...)` | Not supported; it throws. Make the call a request of its own earlier in the tree and pass its result on with `pm.environment.set`. |
| `pm.collectionVariables.*` | Does not exist. Use `pm.environment` with a private environment of the collection. |
| `postman.setNextRequest(...)`, `pm.execution.*` | Does not exist. Requests run in the order of the tree; choose requests with `--request`. |
| Scripts on a collection or folder | Do not exist. Put the lines in the requests that need them. |
| `require("crypto-js")`, `require("lodash")`, `moment`, `cheerio`, `xml2js`, `tv4`, `ajv` | Only `require("uuid")`. Use plain JavaScript (`Date`, `JSON`, array methods). There is no JSON-schema check: check the keys and types you care about one by one. |
| `tests["name"] = condition`, `responseBody`, `responseCode.code` | Old style, not supported. `pm.test("name", () => pm.expect(condition).to.be.true)`, `pm.response.text()`, `pm.response.code`. |
| `pm.response.to.have.jsonBody(...)`, `pm.expect(...).to.have.keys(...)`, `.members`, `.closeTo` | Not supported; see the list of `pm.expect` forms above. |
| `setTimeout`, `setInterval`, promises that wait | No timers. Use `--delay <ms>` of the run for a pause between calls. |
| `{{$randomFirstName}}` and the other faker variables | Only the four dynamic variables above. Put test data in a data file. |
