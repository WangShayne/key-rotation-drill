# key-rotation-drill · Key-Rotation Tabletop Drill for Agent Sandboxes

English | [简体中文](README.zh-CN.md)

**In a real key leak, the expensive part is not the key itself but the steps a panicking team skips. This kit rehearses 4 leak scenarios with fake keys and scores the drill automatically — for teams running agent sandboxes who worry about `.env` files or credentials ending up in logs.**

![Python 3](https://img.shields.io/badge/Python-3-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-0-green) ![Fake keys only](https://img.shields.io/badge/keys-FAKE--only-orange) ![Tests](https://img.shields.io/badge/tests-4%20passed-brightgreen)

![Overview](docs/overview.png)

## What it does

Sandbox breached, `.env` committed to a public repo, an agent reading credentials into its output — the usual failures are forgetting to check billing, forgetting to purge git history, or holding a meeting before revoking the old key. An unrehearsed response will skip steps:

- **Generates a drill pack**: 4 leak scenarios, each with a fake key carrying the `FAKE-DRILL-KEY-` prefix and 5 required actions. Real keys are never touched.
- **Tabletop drill**: the team walks through each scenario and records completed actions plus minutes-to-revoke in an answer-sheet JSON.
- **Automatic scoring**: each scenario is worth 100 = action completeness (70 pts) + revocation speed (30 pts, full marks at ≤15 minutes), producing a report card that names every missing action.
- **Residual scan**: after the drill, scan a directory to confirm no fake key was left behind in repos, logs, or docs (non-zero exit if found).

> **Scenario**: Friday afternoon, the team spends half an hour rehearsing "`.env` committed to a public repo": one person revokes the old key and issues a new one, another purges git history, a third enables secret-scanning alerts — aiming to revoke within 15 minutes. Afterwards the answer sheet goes to `grade`; if history purging was skipped, the report card calls it out by name, so it won't be skipped in a real leak.

## How it works

```mermaid
flowchart LR
    A["generate<br/>4 scenarios + fake keys"] --> B["Tabletop drill<br/>5 required actions each"]
    B --> C["Answer sheet JSON<br/>actions done + revoke time"]
    C --> D["grade<br/>completeness 70 + speed 30"]
    D --> E["Report card<br/>total + missing actions"]
    B --> F["scan<br/>leftover fake-key check"]
```

## Real sample output

Grading the bundled sample answer sheet `sample/answers.json` produces `sample_output/成绩单样例.md` (report text is in Chinese); the scores:

```markdown
# 密钥轮换演练成绩单：72 / 100

## 沙箱日志泄露 — 100 分        (sandbox log leak, revoked in 10 min, nothing missing)
## .env 被提交进仓库 — 62 分      (.env committed, 45 min, missed: purge git history, enable secret scanning)
## Agent 越权读密钥 — 100 分      (agent overreach, 12 min, nothing missing)
## 第三方服务商泄露 — 28 分        (vendor breach, 300 min, missed: issue new key, rotate webhooks, notify team)
```

Two scenarios perfect; the `.env` scenario missed history purging and secret scanning, and the vendor-breach revocation took 300 minutes — total 72/100.

## Quick start

Zero dependencies, Python 3. Clone and run:

```bash
# 1. Generate the drill pack (4 scenarios + fake keys; --seed for a fresh set)
python3 rotation_drill.py generate --out drill.json

# 2. Grade an answer sheet after the drill (try the bundled sample first)
python3 rotation_drill.py grade sample/answers.json

# 3. Scan a directory for leftover fake-key references (exit 0 when clean)
python3 rotation_drill.py scan path/to/dir
```

Answer-sheet format (per scenario: completed action ids + minutes to revoke):

```json
{"env-committed": {"actions_done": ["revoke_old_key", "issue_new_key", "scan_repos"],
                   "minutes_to_revoke": 45}}
```

## The 4 scenarios and scoring

| Scenario | Story | 5 required actions |
|---|---|---|
| Sandbox log leak `sandbox-leak` | Agent sandbox debug logs pasted into a public issue, containing an API key | Revoke old key, issue new key + update deployment, scan repos/logs for leftovers, check billing for abuse, notify team |
| `.env` committed `env-committed` | A teammate pushed `.env` to a public repo; noticed 10 minutes later | Revoke, issue new key, purge git history, scan for leftovers, enable secret-scanning alerts |
| Agent overreach `agent-overreach` | The agent read a credential file it should not have and wrote it into its output | Revoke, issue new key, tighten sandbox file permissions, audit agent output history, notify team |
| Vendor breach `vendor-breach` | Your model gateway reports its database was breached; your key may have leaked | Revoke, issue new key, check billing, rotate webhook secrets, notify team |

| Scoring | Rule |
|---|---|
| Action completeness (70 pts) | 70 × completed required actions / 5 |
| Revocation speed (30 pts) | ≤15 min: 30 / ≤60 min: 20 / ≤240 min: 10 / slower or missing: 0 |
| Total | Mean of the 4 scenario scores, out of 100 |

## Outputs

| Command | Output | Notes |
|---|---|---|
| `generate [--seed N] [--out file]` | Drill-pack JSON: scenario stories, required actions (with Chinese labels), fake keys, and a "never enter real keys" warning | Prints to stdout without `--out` |
| `grade answers.json` | Markdown report card: total, per-scenario score / revoke time / missing actions | Missing actions named one by one for the retro |
| `scan dir [--seed N]` | JSON: `residual_hits` locations + `clean` boolean | Exit code 2 when leftovers are found; seed must match generation |

## Project layout

```
key-rotation-drill/
├── rotation_drill.py        # the drill kit (single file, zero dependencies)
├── sample/answers.json      # sample answer sheet
├── sample_output/
│   ├── drill.json           # sample drill pack (default seed)
│   └── 成绩单样例.md         # sample report card (72/100)
├── docs/overview.png        # overview image above
└── tests/test_drill.py      # 4 tests
```

## Tests

4 tests cover FAKE-prefixed keys, a perfect answer sheet scoring 100, an empty one scoring 0, and residual scanning finding a planted fake key. All pass:

```bash
python3 -m pytest tests -q   # 4 passed
```

## Honest limitations

A tabletop drill is not real incident-response capability, and the scoring weights are rules of thumb. In a real leak: revoke first, investigate after.
