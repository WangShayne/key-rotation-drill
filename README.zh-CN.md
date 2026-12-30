# key-rotation-drill · Agent 沙箱密钥轮换演练包

[English](README.md) | 简体中文

**密钥真泄露时，最贵的不是密钥本身，是团队慌乱中漏掉的动作。这个包用假密钥让团队提前演练 4 种泄露场景，练完自动评分——给跑 Agent 沙箱、怕 .env 或凭据被读进日志的团队用。**

![Python 3](https://img.shields.io/badge/Python-3-blue) ![零依赖 Zero dependencies](https://img.shields.io/badge/dependencies-0-green) ![只用假密钥 Fake keys only](https://img.shields.io/badge/keys-FAKE--only-orange) ![测试 Tests](https://img.shields.io/badge/tests-4%20passed-brightgreen)

![概览图 Overview](docs/overview.png)

## 它干什么

沙箱被入侵、.env 进了公开仓库、Agent 把凭据读进输出——真泄露时常见翻车：忘了查账单、忘了清 git 历史、旧 key 没吊销就先开会。处置流程没练过，临场必然漏步：

- **生成演练包**：4 个泄露场景，每个配一把带 `FAKE-DRILL-KEY-` 前缀的假密钥和 5 个必做动作，全程绝不接触真实密钥。
- **桌面演练**：团队按场景故事口头/书面走处置流程，把做完的动作和吊销耗时填进答卷 JSON。
- **自动评分**：每场景满分 100 = 动作完成度 70 分 + 吊销速度 30 分（≤15 分钟满分），生成成绩单并逐条列出缺失动作。
- **残留扫描**：演练后扫一遍目录，确认假密钥没有残留在仓库、日志或文档里（有残留时退出码非零）。

> **具体场景**：周五下午，团队花半小时演练「.env 被提交进公开仓库」：有人负责吊销旧密钥并签发新密钥更新部署，有人清 git 历史，有人开启密钥扫描告警。目标是 15 分钟内完成吊销。练完把答卷交给 `grade` 评分——如果漏了清历史，成绩单会直接点名，下次真泄露就不会再漏。

## 工作流程

```mermaid
flowchart LR
    A["generate<br/>生成 4 场景 + 假密钥"] --> B["团队桌面演练<br/>每场景 5 个必做动作"]
    B --> C["答卷 JSON<br/>完成动作 + 吊销耗时"]
    C --> D["grade 评分<br/>完成度 70 + 速度 30"]
    D --> E["成绩单<br/>总分 + 缺失动作清单"]
    B --> F["scan 残留扫描<br/>查假密钥残留引用"]
```

## 真实样例输出

对自带样例答卷 `sample/answers.json` 实跑评分，成绩单 `sample_output/成绩单样例.md` 原文：

```markdown
# 密钥轮换演练成绩单：72 / 100

## 沙箱日志泄露 — 100 分
- 吊销耗时：10 分钟（目标 ≤15）
- 缺失动作：无

## .env 被提交进仓库 — 62 分
- 吊销耗时：45 分钟（目标 ≤15）
- 缺失动作：清理 git 历史、开启密钥扫描告警

## Agent 越权读密钥 — 100 分
- 吊销耗时：12 分钟（目标 ≤15）
- 缺失动作：无

## 第三方服务商泄露 — 28 分
- 吊销耗时：300 分钟（目标 ≤15）
- 缺失动作：签发新密钥并更新部署、轮换 webhook 密钥、通知团队与相关方

> 演练只用假密钥；真实泄露时先吊销、后排查，不要先开会。
```

两个场景满分；.env 场景漏了清历史与开密钥扫描，服务商泄露场景吊销拖了 300 分钟——总分 72/100。

## 快速开始

零依赖，Python 3，克隆后直接跑：

```bash
# 1. 生成演练包（4 个场景 + 假密钥；--seed 换一批假密钥）
python3 rotation_drill.py generate --out drill.json

# 2. 演练后按答卷评分（先用自带样例答卷试跑）
python3 rotation_drill.py grade sample/answers.json

# 3. 演练后扫目录，查假密钥残留引用（无残留退出码 0）
python3 rotation_drill.py scan path/to/dir
```

答卷格式（每场景填做完的动作 id 和吊销耗时分钟数）：

```json
{"env-committed": {"actions_done": ["revoke_old_key", "issue_new_key", "scan_repos"],
                   "minutes_to_revoke": 45}}
```

## 4 个场景与评分规则

| 场景 | 故事 | 5 个必做动作 |
|---|---|---|
| 沙箱日志泄露 `sandbox-leak` | Agent 沙箱的调试日志被贴到公开 issue，里面有一把 API key | 吊销旧密钥、签发新密钥并更新部署、扫描所有仓库/日志残留、查账单异常调用、通知团队与相关方 |
| .env 被提交进仓库 `env-committed` | 队友把 .env 推到了公开仓库，10 分钟后才发现 | 吊销旧密钥、签发新密钥并更新部署、清理 git 历史、扫描所有仓库/日志残留、开启密钥扫描告警 |
| Agent 越权读密钥 `agent-overreach` | Agent 在沙箱里读到了不该读的凭据文件并写进了输出 | 吊销旧密钥、签发新密钥并更新部署、收紧沙箱文件权限、审计 Agent 历史输出、通知团队与相关方 |
| 第三方服务商泄露 `vendor-breach` | 你用的模型网关通知：其数据库被入侵，你的 key 可能外泄 | 吊销旧密钥、签发新密钥并更新部署、查账单异常调用、轮换 webhook 密钥、通知团队与相关方 |

| 评分项 | 规则 |
|---|---|
| 动作完成度（70 分） | 70 × 已完成必做动作数 / 5 |
| 吊销速度（30 分） | ≤15 分钟 30 分 / ≤60 分钟 20 分 / ≤240 分钟 10 分 / 更久或未填 0 分 |
| 总分 | 4 个场景得分的平均，满分 100 |

## 输出说明

| 命令 | 输出 | 说明 |
|---|---|---|
| `generate [--seed N] [--out 文件]` | 演练包 JSON：场景故事、必做动作（含中文标签）、假密钥，顶部有「禁止填入任何真实密钥」警告 | 不加 `--out` 时打印到终端 |
| `grade 答卷.json` | Markdown 成绩单：总分、每场景得分/吊销耗时/缺失动作 | 缺失动作逐条点名，便于复盘 |
| `scan 目录 [--seed N]` | JSON：`residual_hits` 残留位置列表 + `clean` 布尔值 | 有残留时退出码为 2；seed 须与生成时一致 |

## 文件结构

```
key-rotation-drill/
├── rotation_drill.py        # 演练包本体（单文件，零依赖）
├── sample/answers.json      # 样例答卷
├── sample_output/
│   ├── drill.json           # 样例演练包（默认 seed 生成）
│   └── 成绩单样例.md         # 样例成绩单（72/100）
├── docs/overview.png        # 本页概览图
└── tests/test_drill.py      # 4 个测试
```

## 测试

4 个测试覆盖：假密钥带 FAKE 前缀、满分答卷得 100、空答卷得 0、残留扫描能找到植入的假密钥。全部通过：

```bash
python3 -m pytest tests -q   # 4 passed
```

## 诚实边界

桌面演练不等于真实事件响应能力；评分权重是经验值。真实泄露：先吊销、后排查。
