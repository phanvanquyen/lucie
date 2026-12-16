<p align="center">
  <img src="icons/icon-512.png" width="168" alt="Lucie app icon: a white dog on a blue background">
</p>

<h1 align="center">Lucie</h1>

<p align="center">
  A desktop API client for macOS, Windows and Linux. Your requests, environments and history stay in one file on your computer,<br>
  with no account and no sync.
</p>

<p align="center">
  <a href="https://github.com/phanvanquyen/lucie/releases/latest"><strong>Download</strong></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://phanvanquyen.github.io/lucie/">Website</a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://github.com/phanvanquyen/lucie/releases">All versions</a>
</p>

## What it does

- Sends HTTP requests with params, headers, JSON, form and file bodies, and shows the response, cookies and timing.
- Keeps requests in workspaces, collections and folders, with a history of everything you sent.
- Switches between environments; write `{{base_url}}` anywhere and Lucie fills it in.
- Runs scripts before and after a request, for example to create a request id or save a token from the response.
- Runs a whole collection against a CSV or Excel data file and saves the results as CSV or JSON.
- Imports and exports cURL commands and Postman collections.

New in 1.1.0:

- **Performance runs:** virtual users on a collection for a set time, with response time and latency percentiles, throughput and every error by kind.
- **Faster functional runs:** up to 50 iterations at the same time, each with its own variables and cookies.
- **The `lucie` command:** send, organise, import, export and run from a terminal, on the same data as the app, with JSON output and exit codes for scripts and CI.
- **OAuth 2.0:** Authorization Code with PKCE, and Client Credentials.
- **History:** search by what was sent, choose how long it is kept and whether responses are saved.

## Use it from an AI agent

From version 1.1.0 Lucie has a command, `lucie`, that works on the same data as the app, and a set of [skills for AI agents](agent-skills) that teach an agent such as Claude Code to use it: call and organize requests, write and run API tests, and load-test an API. In Claude Code:

```
/plugin marketplace add phanvanquyen/lucie
/plugin install lucie@lucie
```

## Install

Get the file for your system from the [latest release](https://github.com/phanvanquyen/lucie/releases/latest), or let the [website](https://phanvanquyen.github.io/lucie/) pick it for you.

| System | File | Notes |
|---|---|---|
| macOS 13 or later | `.dmg` | Apple silicon and Intel. Drag Lucie into Applications. |
| Windows 10 or later, 64-bit | `-setup.exe` | Installs for your user only. |
| Debian, Ubuntu | `.deb` | `sudo apt install ./Lucie_*_amd64.deb` |
| Fedora, openSUSE | `.rpm` | `sudo rpm -i Lucie-*.x86_64.rpm` |

Lucie is not yet notarised by Apple or code-signed for Windows, so both systems warn on first launch.

- macOS: open System Settings, go to Privacy & Security, scroll to the message about Lucie and choose Open Anyway. Or run `xattr -dr com.apple.quarantine /Applications/Lucie.app` once in Terminal.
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
