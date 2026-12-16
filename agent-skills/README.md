# Lucie skills for AI agents

Three skills that teach an AI coding agent (Claude Code, and any agent that reads `SKILL.md` skills) to work with [Lucie](https://phanvanquyen.github.io/lucie/) through its `lucie` command. The agent works on the same data as the Lucie app, so what it builds is there for you to open, read and run again.

| Skill | For | What the agent can do with it |
|---|---|---|
| [`lucie-requests`](skills/lucie-requests/SKILL.md) | Developers | Call and debug an API, save requests into collections, set up environments and authorization, chain a login token, import a Postman collection |
| [`lucie-api-testing`](skills/lucie-api-testing/SKILL.md) | Developers and testers | Write checks (`pm.test`) for an API from its spec, run them as a suite, run data-driven cases from a CSV or Excel file, give a pass or fail verdict, run in CI |
| [`lucie-performance-testing`](skills/lucie-performance-testing/SKILL.md) | Testers | Run a load test with virtual users and check response time, throughput and error rate against your limits |

## What you need

- Lucie 1.1.0 or later, with the `lucie` command in your terminal: `lucie --version`. On macOS the app installs the command the first time it opens; on Windows and Linux the installer does.
- Python 3 for the three small helper scripts the skills use (no packages to install).

## Install

**Claude Code**, as a plugin:

```
/plugin marketplace add phanvanquyen/lucie
/plugin install lucie@lucie
```

**Any agent**, by copying the folders: copy the folders inside [`skills/`](skills) into the place your agent reads skills from, for example `~/.claude/skills/` for Claude Code or `.claude/skills/` inside one project.

## Try it

Ask your agent in plain words. It picks the skill by what you ask:

- "Set up our orders API in Lucie: base URL and token in an environment, one request for each endpoint in `openapi.yaml`."
- "Write tests in Lucie for `POST /orders` from the spec, with a data file for the validation cases, and tell me what does not match."
- "Load-test `GET /search` on my local server: 50 users for a minute, p95 under 300 ms, errors under 1%."

## Good to know

- The agent works on **your real Lucie data**. The skills tell it to add new collections and environments and to leave what you already have alone unless you ask.
- A load test sends real load. The skill tells the agent to run one only against a server you said you own or may test.
- Lucie stores and prints variables, tokens and cookies as plain text. Do not let an agent paste them where others can read them.
