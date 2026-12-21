<p align="center">
  <img src="icons/icon-512.png" width="168" alt="Lucie app icon: a white dog on a blue background">
</p>

<h1 align="center">Lucie</h1>

<p align="center">
  A desktop API client for macOS, Windows and Linux, built in Rust. Your requests, environments and history stay on<br>
  your computer, with no account and no sync.
</p>

<p align="center">
  <a href="https://github.com/phanvanquyen/lucie/releases/latest"><strong>Download</strong></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://phanvanquyen.github.io/lucie/">Website</a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="CLI.md">Command line</a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://github.com/phanvanquyen/lucie/releases">All versions</a>
</p>

## What it does

- Sends HTTP requests with params, headers, JSON, form and file bodies, and shows the response, cookies, timing and latency.
- Works with GraphQL (a schema explorer that writes the query from the fields you tick), WebSocket connections and gRPC methods from a `.proto` file.
- Shows a JSON response as a tree with the type and size of every node, searches it, checks it against a JSON Schema, and compares two responses side by side.
- Keeps requests in workspaces, collections and folders, with a history you can search and whose retention you choose.
- Switches between environments; write `{{base_url}}` anywhere and Lucie fills it in.
- Authorises with Basic, Bearer, an API key or OAuth 2.0 (Authorization Code with PKCE, Client Credentials), set once on a collection.
- Runs scripts before and after a request (`lc.test`, `lc.environment.set`), for example to create a request id, save a token from the response, or check the answer.
- Runs a whole collection against a CSV or Excel data file, up to 50 iterations at the same time, and saves the results as CSV or JSON.
- Load-tests an API: virtual users on a collection for a set time, with response time and latency percentiles, throughput and every error by kind.
- Imports cURL commands, Postman collections and OpenAPI or Swagger specs, and exports cURL and Postman collections.
- Sends through an HTTP, HTTPS or SOCKS5 proxy, with client certificates and your own CA for the hosts that need them.
- Has a command, `lucie`, that sends, organises, imports, exports and runs from a terminal on the same data as the app, with JSON output and exit codes for scripts and CI. Every command is in [CLI.md](CLI.md).
- Serves every command to an AI agent as an MCP server, `lucie mcp`.

## Who it is for

Lucie is made first for **backend developers** and **QA and testers** who work with HTTP APIs every day and want their requests, tokens and test data to stay on their own computer.

- **Backend and API developers**: import an OpenAPI spec or a Postman collection, switch between local, staging and production, log in once and reuse the token, and compare responses before and after a change.
- **QA and testers**: write checks on a request, run a collection once per row of a CSV or Excel file, keep the results as CSV or JSON, and load-test before a release.
- **DevOps and CI**: install `lucie-cli` on a Linux server or runner and fail a job when an API test does not pass.
- **Teams that keep data in house**: no account and no sync, with proxies, client certificates and your own CA for internal APIs.
- **People who work with an AI agent**: an MCP server and skills that let Claude Code, or any MCP client, call, test and load-test an API through Lucie.

## Use it from an AI agent

The `lucie` command works on the same data as the app, and Lucie comes with a set of [skills for AI agents](agent-skills) that teach an agent such as Claude Code to use it: call and organize requests, write and run API tests, and load-test an API. In Claude Code:

```
/plugin marketplace add phanvanquyen/lucie
/plugin install lucie@lucie
```

Lucie is also an MCP server: `lucie mcp` gives any MCP client (Claude Code, Claude Desktop, an IDE) every command as a tool, named after it (`request_send` is `lucie request send`) and returning the same JSON. Deleting and load tests refuse until the agent passes `yes: true`. In Claude Code:

```bash
claude mcp add lucie -- lucie mcp
```

In the configuration file of another client:

```json
{ "mcpServers": { "lucie": { "command": "lucie", "args": ["mcp"] } } }
```

## Built in Rust

Everything Lucie does is one Rust library. The app, the `lucie` command and the MCP server run the same code on the same data.

- **Native and small**: no runtime to start. The window is a [Tauri](https://tauri.app) app on the system web view, so the Windows and Linux installers are about 20 MB.
- **Load tests on Tokio**: virtual users run on the async runtime of Rust, so one computer can put real load on an API and still measure it.
- **TLS in Rust**: HTTPS, WebSocket and gRPC go through rustls, with no OpenSSL to install.
- **One SQLite file** holds collections, environments, cookies and history, in a folder you choose.
- **Scripts in a sandbox**: request scripts run in [Boa](https://boajs.dev), a JavaScript engine written in Rust, with no access to your files or network.
- **One file on a server**: `lucie-cli` is statically linked and runs on any 64-bit Linux, Alpine included.

## Install

Get the file for your system from the [latest release](https://github.com/phanvanquyen/lucie/releases/latest), or let the [website](https://phanvanquyen.github.io/lucie/) pick it for you.

| System | File | Notes |
|---|---|---|
| macOS 13 or later | `.dmg` | Apple silicon and Intel. Drag Lucie into Applications. |
| Windows 10 or later, 64-bit | `-setup.exe` | Installs for your user only. |
| Debian, Ubuntu | `.deb` | `sudo apt install ./Lucie_*_amd64.deb` |
| Fedora, openSUSE | `.rpm` | `sudo rpm -i Lucie-*.x86_64.rpm` |
| Linux servers, CI, containers | `lucie-cli` | The `lucie` command alone, see below. |

### The command alone, on Linux

`lucie-cli` is the `lucie` command without the app: one statically linked file with no graphical libraries, for 64-bit Intel, AMD and ARM. On Debian and Ubuntu, add the Lucie repository once:

```bash
curl -fsSL https://phanvanquyen.github.io/lucie/apt/lucie.gpg | sudo tee /usr/share/keyrings/lucie.gpg >/dev/null
echo "deb [signed-by=/usr/share/keyrings/lucie.gpg] https://phanvanquyen.github.io/lucie/apt stable main" | sudo tee /etc/apt/sources.list.d/lucie.list
sudo apt update && sudo apt install lucie-cli
```

The same repository has the desktop app: `sudo apt install lucie`.

`lucie-cli` and the app both install `/usr/bin/lucie`: install one of the two. On any other distribution, Alpine included, unpack the single file (`aarch64` for ARM); it needs the system CA certificates, the `ca-certificates` package on most distributions:

```bash
curl -fsSL https://github.com/phanvanquyen/lucie/releases/latest/download/lucie-cli-linux-x86_64.tar.gz | sudo tar -xz -C /usr/local/bin lucie
```

Lucie is not yet notarised by Apple or code-signed for Windows, so both systems warn on first launch.

- macOS with Homebrew: `brew install --cask phanvanquyen/tap/lucie` installs Lucie with no warning.
- macOS from the `.dmg`: open System Settings, go to Privacy & Security, scroll to the message about Lucie and choose Open Anyway. Or run `xattr -dr com.apple.quarantine /Applications/Lucie.app` once in Terminal.
- Windows: on "Windows protected your PC", choose More info, then Run anyway.

## The icon

<p>
  <img src="icons/icon-256.png" width="128" alt="Lucie icon at 128 points">&nbsp;&nbsp;
  <img src="icons/icon-128.png" width="64" alt="Lucie icon at 64 points">&nbsp;&nbsp;
  <img src="icons/icon-64.png" width="32" alt="Lucie icon at 32 points">&nbsp;&nbsp;
  <img src="icons/icon-32.png" width="16" alt="Lucie icon at 16 points">
</p>

PNG files at 512, 256, 128, 64 and 32 pixels are in [`icons/`](icons).

This repository holds the download page and the releases. The source code is kept elsewhere.
