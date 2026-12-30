# key-rotation-drill · Agent 沙箱密钥轮换演练包

沙箱被入侵、.env 进了公开仓库、Agent 把凭据读进输出——真泄露时最贵的不是密钥本身，是团队慌乱中漏掉的动作：忘了查账单、忘了清 git 历史、旧 key 没吊销就先开会。本包用**假密钥**做桌面演练，练完自动评分。

## 用法

```bash
python3 rotation_drill.py generate --out drill.json     # 生成 4 个演练场景（假密钥）
python3 rotation_drill.py grade sample/answers.json      # 按答卷评分出成绩单
python3 rotation_drill.py scan 某目录                      # 演练后查假密钥残留引用
```

零依赖。所有密钥带 `FAKE-DRILL-KEY-` 前缀，绝不接触真实密钥。

## 4 个场景

沙箱日志泄露 / .env 被提交进仓库 / Agent 越权读密钥 / 第三方服务商泄露。每场景 5 个必做动作，评分 = 动作完成度 70 分 + 吊销速度 30 分（≤15 分钟满分）。

## 样例成绩单

sample 答卷得分 72/100：两个场景满分，.env 场景漏了清历史与开密钥扫描，服务商泄露场景吊销拖了 300 分钟。见 `sample_output/成绩单样例.md`。

## 诚实边界

桌面演练不等于真实事件响应能力；评分权重是经验值。真实泄露：先吊销、后排查。

---

# key-rotation-drill · Key-Rotation Tabletop Drill for Agent Sandboxes

Sandbox breached, `.env` committed to a public repo, an agent reading credentials into its output — in a real leak, the expensive part is not the key itself but the steps a panicking team skips: forgetting to check billing, forgetting to purge git history, holding a meeting before revoking the old key. This kit runs tabletop drills with **fake keys** and scores them automatically.

## Usage

```bash
python3 rotation_drill.py generate --out drill.json     # generate 4 drill scenarios (fake keys)
python3 rotation_drill.py grade sample/answers.json      # grade an answer sheet
python3 rotation_drill.py scan path/to/dir               # scan for leftover fake-key references after the drill
```

Zero dependencies. Every key carries the `FAKE-DRILL-KEY-` prefix; real keys are never touched.

## The 4 scenarios

Sandbox log leak / `.env` committed to a repo / agent reading keys beyond its authority / third-party provider breach. Each scenario has 5 required actions; score = action completeness (70 pts) + revocation speed (30 pts, full marks at ≤15 minutes).

## Sample report card

The sample answer sheet scores 72/100: two scenarios perfect; the `.env` scenario missed history purging and enabling secret scanning; the provider-breach scenario took 300 minutes to revoke. See `sample_output/成绩单样例.md`.

## Honest limitations

A tabletop drill is not real incident-response capability, and the scoring weights are rules of thumb. In a real leak: revoke first, investigate after.
