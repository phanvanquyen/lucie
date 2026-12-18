---
name: lucie-requests
description: Call, debug and organize HTTP APIs with the `lucie` command of the Lucie API client, on the same data the Lucie desktop app shows. Use this whenever the user wants to send or try an API request, see why a call fails (401, 404, timeout, wrong body), save requests into Lucie collections or folders, set up environments and {{variables}}, configure authorization or a login-then-token flow, or bring a Postman collection or a cURL command into Lucie, including when they only say "call this endpoint", "set this API up for me" or "put it in Lucie" without naming the command. For writing checks and running test suites use lucie-api-testing; for load tests use lucie-performance-testing.
---

# Working with API requests in Lucie

Lucie is a desktop API client. Its command, `lucie`, works on the same data as the app: a request you save shows up in the user's window, and what they saved is there for you to send. That is the reason to use it instead of `curl`: the work stays with the user afterwards, organized, re-sendable and ready to become tests.

A workspace holds collections; a collection holds folders and requests; environments hold variables, written `{{name}}` inside a request.

## Ground rules

- **The reference is in the command.** `lucie help agents` is a one-page guide for agents; `lucie <command> --help` has every option with examples. Read them instead of guessing an option. This skill covers what they do not: the order to work in, and the traps.
- **Add `--output json` to every command.** Standard output is then one JSON document: `{"format":"lucie-cli","version":1,"data":{...}}` or `{... "error":{"kind","message"}}`.
- **Point at things with `id:<id>`**, written in full. Every command that creates something prints its id in `data.id`. Names can repeat and people rename things.
- **Exit codes:** 0 worked; 1 the call was sent but got no response, a status of 400 or above, or a check that did not pass (the result is still printed in full); 2 the command could not run.
- **This is the user's real data.** Add new collections, requests and environments freely; change or delete what was already there only when asked. Deleting needs `--yes`, and you add it only when the user asked for that deletion.
- **Secrets are not hidden.** Variables, tokens and cookies are stored and printed as plain text. Do not paste the output of `environment show`, `history show` or `cookie list` into a place others can read.

If `lucie` is not found: on macOS the command is inside the app, at `/Applications/Lucie.app/Contents/MacOS/lucie`, and the app links it to `/usr/local/bin/lucie` the first time it opens (or from Settings, under Command line). On Windows and Linux the installer puts it on PATH; a terminal opened before the install does not see it yet. The command exists from Lucie 1.1.0.

## Send a call

A one-off call (a draft: nothing is saved to a collection, but it is recorded in the history):

```bash
lucie request GET https://api.example.com/users --query page=2 --output json
lucie request POST https://api.example.com/users --header "Content-Type: application/json" --body '{"name":"Ana"}' --output json
```

A saved request: `lucie request send id:<id> --output json`.

Read the result in this order, because each line explains the next:

| Field in `data` | What it tells you |
|---|---|
| `unresolved` | Names of `{{variables}}` that had no value. They were sent as the literal text `{{name}}`, which is the usual cause of a strange URL or a 401. Fix this first. |
| `error` | Set when there was no response: `error.kind` (for example `connect`) and `error.message`. `response` is then null. |
| `request` | The call exactly as it left: final URL, and headers as `{"name","value"}`. Compare it with what you meant to send. |
| `response` | `status`, `statusText`, `headers`, and `body` as text (`bodyEncoding` says `base64` for binary). |
| `checks`, `console`, `scriptError` | What the scripts of the request did. |
| `passed` | true when the exit code is 0. |

A draft belongs to no collection, so only the active **global** environment applies to it; a saved request also gets the active private environment of its collection.

To look at an earlier call again, including the ones the user sent from the app: `lucie history list --search "POST orders" --output json`, then `lucie history show id:<id> --output json`.

## Save requests so the user can keep using them

```bash
lucie collection create Bookstore --output json                      # data.id
lucie folder create "Bookstore/Books" --output json                 # optional grouping
lucie request create id:<collection or folder id> --name "List books" --url "{{base}}/books" --output json
lucie request create id:<id> --name "Create book" --method POST --url "{{base}}/books" \
  --header "Content-Type: application/json" --body '{"title":"{{title}}","price":{{price}}}' --output json
```

Things that go wrong here:

- A place given as `id:<id>` needs `--name`. Without `--method` the request is a GET.
- **Say the Content-Type yourself when a JSON body has a variable outside quotes** (`"price":{{price}}`). Lucie sends a body as `application/json` on its own only when the text parses as JSON, and with a bare `{{price}}` in it, it does not: the body would go out as `text/plain`.
- Put what differs between machines or stages (host, credentials, ids) in variables, not in the URL. A request with `https://staging…` typed into it has to be edited again for every other stage.

Send each request once after saving it. A request that was never sent is a guess.

## Environments and variables

```bash
lucie environment create Local base=http://localhost:8080 user=ana --output json
lucie environment use Local --output json
lucie environment set Local base=http://localhost:9090 --output json
```

- **A new environment is not active.** Until `environment use`, its variables resolve to nothing and show up in `unresolved`.
- A **global** environment applies to every call of the workspace. A **private** one (`--collection <collection>`) belongs to one collection and wins over the global one for the same name. One of each kind can be active.
- `environment use` changes what the user sees selected in the app too. If they had another environment active, say that you switched it.
- One environment per stage (Local, Staging) with the same variable names is what lets the same requests run anywhere.

## Authorization

Set it once on the collection (or a folder); requests are created with the kind `inherit` and pick it up:

```bash
echo '{"auth":{"kind":"bearer","token":"{{token}}"}}' | lucie collection update id:<id> --json - --output json
```

Kinds and their fields: `bearer` (`token`), `basic` (`username`, `password`), `apiKey` (`key`, `value`, `addTo`: `header` or `query`), `none`, `inherit`, and `oauth2` (set that one up in the app). A request that must go without the collection's authorization, such as the login call itself, gets `{"auth":{"kind":"none"}}` in its own definition.

### Log in, then use the token everywhere

The login request stores the token in a variable from its post-response script, and the collection's authorization reads that variable:

```javascript
// login.js
lc.test("login worked", () => lc.response.to.have.status(200));
lc.environment.set("token", lc.response.json().token);
```

```bash
python3 scripts/set_script.py id:<login request id> --post login.js
lucie request send id:<login request id> --output json     # stores {{token}}
```

`lc.environment.set` writes to the active private environment of the collection, or to the active global one when there is none. **With no active environment the script stops with an error**, so make one active before sending the login. The script language is a subset of Postman's `pm`; the lucie-api-testing skill has the full list.

## Change a saved request

For a small change, flags are enough and leave the rest alone:

```bash
lucie request update id:<id> --url "{{base}}/v2/books" --header "Accept: application/json" --output json
```

For anything the flags do not cover (authorization, form-data, scripts, settings), `--json` takes a full definition, and **it replaces the whole request**: a file with only the part you care about resets the method to GET and empties the URL, headers and body. So always start from what is saved:

```bash
lucie request show id:<id> --output json > request.json     # edit "request" inside "data"
lucie request update id:<id> --json request.json --output json
```

For scripts, `scripts/set_script.py` does that round trip for you and takes the JavaScript from a file. In a definition, an entry of `params` or `headers` is `{"key","value","enabled","description"}`; a field Lucie does not know stops the command and saves nothing.

On `request create`, a partial `--json` file is fine (there is nothing to lose), and flags are applied on top of it.

## Bring requests in from elsewhere

- **Postman:** `lucie import <file> --output json` takes a Postman Collection v2.1, a Postman environment or globals file, or Lucie's own `.lucie.json`. It always creates something new. Read `data.report`: it lists every part Lucie removed or changed (scripts of a collection or folder are removed; scripts of requests are kept but only part of Postman's script API works), and the user should hear about them. Collection variables arrive as a private environment of the new collection. No imported environment is active yet: `lucie environment use <name> --collection <collection>`.
- **cURL:** there is no import for it on the command line. Translate it: `-X` to the method, `-H` to `--header`, `-d` to `--body`, `-u user:pass` to basic authorization, then save it with `request create`.
- **To hand a collection to someone:** `lucie collection export <collection> --file name.lucie.json`. The file holds the private environments with their values, secrets included.

## When a call fails

1. `unresolved` not empty: a variable has no value. Is the right environment active (`lucie environment list --output json`)? Is the request in the collection that owns the private environment?
2. `error` set, no response: the host, port or scheme is wrong, the server is down, or the call timed out (`--timeout <ms>` on a draft).
3. 401 or 403: look at `request.headers` for the `authorization` actually sent. Missing means the authorization is `none` or nothing up the tree sets one; `Bearer {{token}}` means the login never stored the token.
4. 400, 415 or 422: look at the `content-type` actually sent and at the body after variables were filled in.
5. A status you cannot explain: `lucie request send id:<id> --verbose` prints the request line and both sets of headers to standard error.

## Tell the user what you left behind

They will open the app next. Say what exists now and where: the collection and its requests by path, the environment and whether you made it active, anything you imported and what the import dropped, and any secret you stored in a variable. The app shows changes when its window comes to the front.
