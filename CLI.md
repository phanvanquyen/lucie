# The `lucie` command

`lucie` does from a terminal what the Lucie app does in its window: send requests, organise collections, manage environments, import and export, and run API tests and load tests. It works on the same data as the app, so a request you save in one is there in the other.

This page lists every command with its main options. `lucie <command> --help` prints all the options and examples of one command, and `lucie help agents` is a short guide for AI agents and scripts.

[Website](https://phanvanquyen.github.io/lucie/) · [Download](https://github.com/phanvanquyen/lucie/releases/latest) · [Skills for AI agents](agent-skills)

## Contents

- [Install](#install)
- [How the commands work](#how-the-commands-work)
- [Workspaces](#workspaces)
- [Collections and folders](#collections-and-folders)
- [Requests](#requests)
- [Environments](#environments)
- [History](#history)
- [Cookies](#cookies)
- [Import and export](#import-and-export)
- [Runs: API tests and load tests](#runs-api-tests-and-load-tests)
- [WebSocket](#websocket)
- [MCP server for AI agents](#mcp-server-for-ai-agents)
- [Recipes](#recipes)

## Install

| Where | How you get `lucie` |
|---|---|
| macOS | Install the app. The first time it opens, it links `/usr/local/bin/lucie` to itself and asks for your password once. If you said no, use Settings, then Command line. |
| Windows | The installer puts `lucie` on your PATH. Open a new terminal after installing. |
| Linux desktop | The `.deb` and `.rpm` packages of the app put it at `/usr/bin/lucie`. |
| Linux server, CI, container | Install the `lucie-cli` package: the command alone, with no app and no graphical libraries, for 64-bit Intel, AMD and ARM. |

`lucie-cli` on Debian and Ubuntu, from the Lucie APT repository:

```bash
curl -fsSL https://phanvanquyen.github.io/lucie/apt/lucie.gpg | sudo tee /usr/share/keyrings/lucie.gpg >/dev/null
echo "deb [signed-by=/usr/share/keyrings/lucie.gpg] https://phanvanquyen.github.io/lucie/apt stable main" | sudo tee /etc/apt/sources.list.d/lucie.list
sudo apt update && sudo apt install lucie-cli
```

`lucie-cli` on any other Linux, Alpine included. It is one file; use `aarch64` in place of `x86_64` on ARM. It needs the system CA certificates (the `ca-certificates` package on most distributions):

```bash
curl -fsSL https://github.com/phanvanquyen/lucie/releases/latest/download/lucie-cli-linux-x86_64.tar.gz | sudo tar -xz -C /usr/local/bin lucie
```

`lucie-cli` and the app's `lucie` package both install `/usr/bin/lucie`: install one of the two. Check with `lucie --version`.

## How the commands work

**Write the command first, then its options:** `lucie request list Users --output json`.

**Point at things by path or by id.** A path is the names from the collection down, separated by `/`, as in `"Users/Admin/Create user"`; write `\/` for a `/` inside a name. Every list command and every command that creates something prints ids, and `id:<id>` works wherever a path does. Names can repeat and people rename things, so scripts should use ids. A path that matches more than one thing stops the command and prints the id of each.

**Workspaces.** Commands work in the current workspace, the one marked `*` by `lucie workspace list`. Add `--workspace <name>` to work in another one; every command takes it except the `workspace` and `history show`/`delete` commands.

**Output for programs.** Every command takes `--output json`. Standard output is then exactly one JSON document, whether the command worked or not:

```json
{"format":"lucie-cli","version":1,"data":{ ... }}
{"format":"lucie-cli","version":1,"error":{"kind":"notFound","message":"..."}}
```

**Exit codes.**

| Code | Meaning |
|---|---|
| `0` | The command worked. For `request` and `run`: every call got a response below 400 and passed its checks. |
| `1` | The command ran, but a call had an error (no response, status 400 or above, a script that stopped) or a failure (a check did not pass). The result is still printed. |
| `2` | The command could not run: wrong usage, something not found or ambiguous, data that cannot be opened, or a confirmation that is missing. |
| `130` | Interrupted with Ctrl+C. |

**Confirmations.** The `delete` commands, `history clear`, `cookie clear` and `run performance` ask first. With nobody at the terminal (a script, a CI job, an agent) they stop with exit code 2 and change nothing, unless `--yes` is given.

**Secrets are printed as they are stored.** Variables, tokens, passwords and cookies come out in plain text. A value typed on the command line also stays in your shell history; prefer a file or standard input (`--json -`, `--body-file -`).

**The app and the command share one data file.** Whoever saves last wins. The app shows a change made here when its window comes to the front.

## Workspaces

A workspace holds collections, environments, cookies and history, kept apart from other workspaces.

| Command | What it does |
|---|---|
| `lucie workspace list` | List the workspaces; the current one is marked `*`. |
| `lucie workspace create <name>` | Create a workspace. |
| `lucie workspace rename <workspace> <new-name>` | Rename a workspace. |
| `lucie workspace delete <workspace>` | Delete a workspace with everything in it. |

## Collections and folders

| Command | What it does |
|---|---|
| `lucie collection list` | List the collections of a workspace. |
| `lucie collection show <collection>` | Show a collection and the tree of folders and requests inside it. |
| `lucie collection create <name>` | Create a collection; `--json <file>` sets its authorization. |
| `lucie collection update <collection>` | Change its authorization (`--json <file>`) or its name (`--name`). |
| `lucie collection rename <collection> <new-name>` | Rename a collection. |
| `lucie collection move <collection> --position <n>` | Move it to another place in the list, counting from 1. |
| `lucie collection duplicate <collection>` | Copy it with everything inside and its private environments. |
| `lucie collection delete <collection>` | Delete it with every folder and request inside. |
| `lucie collection export <collection> --file <file>` | Write it to a `.lucie.json` file. See [Import and export](#import-and-export). |
| `lucie folder show <folder>` | Show a folder and the tree inside it. |
| `lucie folder create <path>` | Create a folder in a collection or in another folder, as in `"Users/Admin"`. |
| `lucie folder update <folder>` | Change its authorization (`--json <file>`) or its name. |
| `lucie folder rename <folder> <new-name>` | Rename a folder. |
| `lucie folder move <folder>` | Move it into another collection or folder (`--to`), or among its siblings (`--position`). |
| `lucie folder duplicate <folder>` | Copy it with everything inside. |
| `lucie folder delete <folder>` | Delete it with everything inside. |

Requests whose authorization is "inherit" use the authorization of their folder or collection, so set it once with `collection update`:

```bash
lucie collection show Users --output json > users.json   # edit "auth", then:
lucie collection update Users --json users.json
```

## Requests

### Send a call without saving it

```bash
lucie request GET https://api.example.com/users --query page=2
lucie request POST https://api.example.com/users --header "Content-Type: application/json" --body '{"name":"Quyen"}'
lucie request POST {{host}}/orders --body-file order.json --output json
```

The method is written in capitals. The call is sent exactly as the app sends it: variables come from the active global environment, the cookie jar is used and updated, scripts run and a history entry is recorded. Nothing is saved to a collection.

| Option | Meaning |
|---|---|
| `--header "<Name: value>"` | Add a header; repeat for more. |
| `--query <name=value>` | Add a query parameter; repeat for more. |
| `--body <text>` | Raw body. A JSON object or array with no `Content-Type` is sent as `application/json`. |
| `--body-file <file>` | Read the body from a file, `-` for standard input. |
| `--json <file>` | Start from a full request definition (authorization, form-data, scripts), as `request show --output json` prints it. |
| `--timeout <ms>` | Give up after this many milliseconds. |
| `--verbose` | Also print the request line and the headers to standard error. |
| `--proxy`, `--proxy-user`, `--noproxy` | Send through this proxy (http, https or socks5) for this call only. |
| `--cert`, `--key`, `--cacert` | Client certificate, its key, and extra CA certificates, in PEM, for this call only. |
| `--insecure` | Do not verify the server certificate (self-signed or internal certificates), for this call only. |

The response body goes to standard output byte for byte; the status line, warnings and check results go to standard error. So `lucie request GET <url> | jq .` works. With `--output json`, standard output is one document with the call as sent, the response, the timing, the checks and `passed`.

### Saved requests

| Command | What it does |
|---|---|
| `lucie request list [<collection-or-folder>]` | List the saved requests of the workspace, or of one collection or folder. |
| `lucie request show <request>` | Show method, URL, params, headers, body, authorization, scripts and settings. |
| `lucie request send <request>` | Send a saved request as it is. Same output and exit codes as a call above. |
| `lucie request create <path>` | Save a new request. The last name of the path is its name. |
| `lucie request update <request>` | Change a saved request. |
| `lucie request rename <request> <new-name>` | Rename it. |
| `lucie request move <request>` | Move it into another collection or folder (`--to`), or among its siblings (`--position`). |
| `lucie request duplicate <request>` | Copy it. |
| `lucie request delete <request>` | Delete it. |

`create` and `update` take `--method`, `--url`, `--header`, `--query`, `--body`, `--body-file`, `--json` and `--name`. With flags, only what a flag names changes. With `--json`, the file replaces the whole definition: to change authorization, form-data, scripts or settings, or to remove a header, print the request, edit it and give it back.

```bash
lucie request create "Users/Admin/Create user" --method POST --url {{host}}/users --header "Content-Type: application/json" --body '{"name":"Quyen"}'
lucie request update "Users/Admin/Create user" --url {{host}}/v2/users --header "X-Api-Version: 2"
lucie request show id:<id> --output json > request.json   # edit "request" inside "data", then:
lucie request update id:<id> --json request.json
```

## Environments

An environment holds variables, written `{{name}}` in a request. A global environment belongs to the workspace; a private one belongs to a collection. A workspace has one active global environment, each collection one active private environment, and when both have a variable the private one wins. Commands that take an environment also take `--collection` to look only at the private environments of that collection.

| Command | What it does |
|---|---|
| `lucie environment list` | List the global environments and the private ones of each collection. |
| `lucie environment show <environment>` | Show an environment and its variables. |
| `lucie environment create <name> [<KEY=value>...]` | Create a global environment, or a private one with `--collection`, with its first variables. |
| `lucie environment rename <environment> <new-name>` | Rename it. |
| `lucie environment duplicate <environment>` | Copy it with its variables. |
| `lucie environment delete <environment>` | Delete it and its variables. |
| `lucie environment set <environment> <KEY=value>...` | Add variables or change their values; the others stay. |
| `lucie environment unset <environment> <KEY>...` | Remove variables. |
| `lucie environment use <environment>` | Make it the active one of its kind. `--none` uses none. |
| `lucie environment export <environment> --file <file>` | Write it to a `.lucie.json` file. |

```bash
lucie environment set Staging host=https://staging.example.com token=abc123
lucie environment use Staging
lucie environment use Local --collection Users
```

## History

| Command | What it does |
|---|---|
| `lucie history list` | List the calls that were sent, newest first. `--limit <n>` (default 20), `--search <words>`. |
| `lucie history show <id>` | Show one entry: the call exactly as sent, and the response. |
| `lucie history delete <id>` | Delete one entry. |
| `lucie history clear` | Delete the whole history of the workspace. |

## Cookies

| Command | What it does |
|---|---|
| `lucie cookie list` | List the cookies in the cookie jar of the workspace; `--domain` for one domain. |
| `lucie cookie set <name=value> --domain <domain>` | Add a cookie, or replace the one with the same name, domain and path. Also `--path`, `--secure`, `--http-only`. |
| `lucie cookie delete <name> --domain <domain>` | Delete one cookie; `--path` when it is not `/`. |
| `lucie cookie clear --domain <domain>` | Delete every cookie of exactly that domain, not of its subdomains. |

## Import and export

```bash
lucie import payments.postman_collection.json
lucie import staging.postman_environment.json --collection Payments
lucie import petstore.openapi.yaml --list-groups
lucie import petstore.openapi.yaml --groups pets,store
```

`lucie import <file>` recognises the file from its content: a Postman Collection v2.1, a Postman environment or globals file, an OpenAPI 3.x or Swagger 2.0 spec (JSON or YAML), or a `.lucie.json` file that Lucie exported. `-` reads standard input. An import always creates something new and never changes what exists. Parts Lucie does not support are listed; with `--output json` they are in `data.report`, next to `data.id` of what was created.

An OpenAPI spec becomes a collection: each tag a folder, each operation a request with a body generated from its schema. The server URL goes into a `baseUrl` variable.

`lucie collection export <collection> --file <file>` and `lucie environment export <environment> --file <file>` write the same `.lucie.json` the app's Export writes. `--file -` prints it to standard output.

## Runs: API tests and load tests

### `lucie run functional`: an API test suite

Runs the requests of a collection or folder, in the order of the tree, and tells by the exit code whether every call passed. A call passes when it gets a response below 400 and every check of its script passes.

```bash
lucie run functional Users
lucie run functional Users --data users.csv --concurrency 5 --report run.json
lucie run functional Users/Admin --var host=https://staging.example.com --stop-on-failure
```

| Option | Meaning |
|---|---|
| `--data <file>` | A `.csv` or `.xlsx` file: the first line names the variables, each line after it is one iteration. |
| `--iterations <n>` | How many times to go through the requests (default 1, or one per data line). |
| `--concurrency <n>` | Iterations at the same time, 1 to 50. |
| `--delay <ms>` | Pause between two calls. |
| `--var <KEY=value>` | A variable for this run only; repeat for more. |
| `--request <path>` | Run only this request; repeat for more. |
| `--stop-on-failure` | Stop at the first call that does not pass. |
| `--no-cookie-jar` | Send and keep no cookies. |
| `--record-history` | Add every call to the history. |
| `--restart` | With `--data`, run every line again instead of going on from where a stopped run left off. |
| `--report <file.json\|file.csv>` | Write the full report: every call as sent, with its response. |

Standard output gets the summary: calls, errors, failures, total time, and every call that did not pass with the reason. The bodies go only to `--report`.

### `lucie run performance`: a load test

Virtual users send the requests of a collection or folder again and again for a set time. Lucie measures response time and latency (average, p50, p90, p95, p99), throughput, errors by kind and failures by check.

```bash
lucie run performance Users --users 50 --duration 120 --yes
lucie run performance Users/Admin --users 200 --ramp-up-from 10 --ramp-up-period 60 --duration 180 --stop-on-error-rate 5 --report load.json --yes
```

| Option | Meaning |
|---|---|
| `--users <n>` | Virtual users at the same time, 1 to 1000 (default 10). |
| `--duration <seconds>` | 10 to 3600 seconds (default 60). |
| `--ramp-up-from <n>`, `--ramp-up-period <seconds>` | Start with fewer users and grow to `--users`. |
| `--timeout <ms>`, `--delay <ms>` | Per-call timeout, and pause between two calls of one user. |
| `--data`, `--var`, `--request`, `--no-cookie-jar` | As for `run functional`. |
| `--no-scripts` | Do not run the scripts of the requests. |
| `--stop-on-error-rate <percent>` | Stop when errors in the last 10 seconds go above this. Exit code 1 then. |
| `--report <file.json\|file.csv>` | The measures of each second and samples of the errors. |
| `--yes` | Start without asking. Needed when nobody is at the terminal. |

This puts real load on the servers the requests go to: use it only against servers you are allowed to load-test. Before it starts, Lucie prints the hosts that will get the load. A load test writes nothing to the environments, the cookie jar or the history.

## WebSocket

```bash
lucie ws wss://echo.example.com --message hello --count 1
echo 'ping' | lucie ws ws://localhost:8080 --stdin --duration 2000
```

`lucie ws <url>` opens a connection, sends the `--message` values (and each line of standard input with `--stdin`), and prints what it receives until `--count` messages, `--duration` milliseconds, the server closes, or Ctrl+C. Also `--header`, `--subprotocol`, `--insecure`, and the proxy and certificate options of `request`.

## MCP server for AI agents

```bash
claude mcp add lucie -- lucie mcp
```

`lucie mcp` serves every command to an AI agent as a tool of an MCP server (Model Context Protocol) over standard input and output. Add it to any MCP client as the command `lucie` with the argument `mcp`; the client starts it and talks to it.

Each command is a tool named after it: `request_send` is `lucie request send`, `request_draft` is `lucie request <METHOD> <url>`. The arguments and options of the command are the parameters of the tool, with `-` written `_`. A tool runs exactly as the command with `--output json` and returns the same JSON document, with `exitCode` added. Where a command reads `-` from standard input, the tool takes the content in its `stdin` parameter. Commands that need `--yes` take `yes: true`, and refuse without it.

## Recipes

### API tests in CI

Export the collection and the environment from the app once (or from `lucie collection export` and `lucie environment export`), commit the files, and in the job:

```bash
COLLECTION=$(lucie import api.lucie.json --output json | jq -r .data.id)
ENVIRONMENT=$(lucie import staging.lucie.json --output json | jq -r .data.id)
lucie environment use id:$ENVIRONMENT
lucie run functional id:$COLLECTION --report run.json
```

The job fails when a call does not pass, and `run.json` holds every call with its response. Postman collection and environment files work the same way.

A GitHub Actions step on an Ubuntu runner:

```yaml
- name: API tests
  run: |
    curl -fsSL https://github.com/phanvanquyen/lucie/releases/latest/download/lucie-cli-linux-x86_64.tar.gz | sudo tar -xz -C /usr/local/bin lucie
    COLLECTION=$(lucie import api.lucie.json --output json | jq -r .data.id)
    ENVIRONMENT=$(lucie import staging.lucie.json --output json | jq -r .data.id)
    lucie environment use id:$ENVIRONMENT
    lucie run functional id:$COLLECTION --report run.json
```

### A token from a login, used by every request

Give the login request a post-response script that saves the token in the active environment:

```js
lc.environment.set("token", lc.response.json().access_token);
```

Set the collection's authorization to Bearer with that variable, and the login request's own authorization to none:

```bash
echo '{"auth":{"kind":"bearer","token":"{{token}}"}}' | lucie collection update Users --json -
```

The script writes to the active environment and stops with an error when none is active, so run `lucie environment use <environment>` first. Put the login request first in the collection: `lucie run functional Users` runs the requests in the order of the tree, so every request after it sends the new token. More in the [skill for requests](agent-skills/skills/lucie-requests/SKILL.md).

### A quick load test before a release

```bash
lucie run performance "Checkout" --users 50 --duration 60 --stop-on-error-rate 5 --yes --output json > load.json
```

Exit code 1 means the error rate went above 5 percent and the run stopped itself. `load.json` holds the p95 and the throughput of each request.
