<p align="center">
  <img src="icons/icon-512.png" width="168" alt="Lucie app icon: a white dog on a blue background">
</p>

<h1 align="center">Lucie</h1>

<p align="center">
  An API client for macOS. Your requests, environments and history stay in one file on your Mac,<br>
  with no account and no sync.
</p>

<p align="center">
  <a href="https://github.com/phanvanquyen/lucie/releases/latest"><strong>Download for macOS</strong></a>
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
- Runs a whole collection against a CSV data file and saves the results as CSV or JSON.
- Imports and exports cURL commands and Postman collections.

## Install

1. Download the `.dmg` from the [latest release](https://github.com/phanvanquyen/lucie/releases/latest). It needs macOS 13 or later and runs on Apple silicon and Intel.
2. Open it and drag Lucie into Applications.
3. Open Lucie from Applications.

Lucie is not yet notarised by Apple, so macOS may say it cannot verify the app on first launch. Open System Settings, go to Privacy & Security, scroll to the message about Lucie and choose Open Anyway. Or run this once in Terminal:

```bash
xattr -dr com.apple.quarantine /Applications/Lucie.app
```

## The icon

<p>
  <img src="icons/icon-256.png" width="128" alt="Lucie icon at 128 points">&nbsp;&nbsp;
  <img src="icons/icon-128.png" width="64" alt="Lucie icon at 64 points">&nbsp;&nbsp;
  <img src="icons/icon-64.png" width="32" alt="Lucie icon at 32 points">&nbsp;&nbsp;
  <img src="icons/icon-32.png" width="16" alt="Lucie icon at 16 points">
</p>

PNG files at 512, 256, 128, 64 and 32 pixels are in [`icons/`](icons).

This repository holds the download page and the releases. The source code is kept elsewhere.
