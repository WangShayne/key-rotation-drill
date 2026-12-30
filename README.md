# Agent 沙箱密钥轮换演练包（key-rotation-drill）

日更三作 ThreeADay Day 3（2026-12-30）项目 2。晨报题：Agent 沙箱密钥轮换演练包。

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
sample 答卷得分 72/100：两个场景满分，.env 场景漏了清历史与开密钥扫描，服务商泄露场景吊销拖了 300 分钟。见 sample_output/成绩单样例.md。

## 诚实边界
桌面演练不等于真实事件响应能力；评分权重是经验值。真实泄露：先吊销、后排查。
