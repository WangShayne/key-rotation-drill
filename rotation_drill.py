#!/usr/bin/env python3
"""Agent 沙箱密钥轮换演练包。

只生成带 FAKE 前缀的假密钥做演练，绝不读取/接触真实密钥。
功能：生成演练场景、扫描目录中假密钥残留引用、按答卷评分出报告。
"""
import argparse, json, random, string, sys
from pathlib import Path

SCENARIOS = [
    {"id": "sandbox-leak", "title": "沙箱日志泄露",
     "story": "Agent 沙箱的调试日志被贴到公开 issue，里面有一把 API key。",
     "required_actions": ["revoke_old_key", "issue_new_key", "scan_repos", "check_billing", "notify_team"]},
    {"id": "env-committed", "title": ".env 被提交进仓库",
     "story": "队友把 .env 推到了公开仓库，10 分钟后才发现。",
     "required_actions": ["revoke_old_key", "issue_new_key", "purge_history", "scan_repos", "enable_secret_scanning"]},
    {"id": "agent-overreach", "title": "Agent 越权读密钥",
     "story": "Agent 在沙箱里读到了不该读的凭据文件并写进了输出。",
     "required_actions": ["revoke_old_key", "issue_new_key", "tighten_sandbox", "audit_agent_logs", "notify_team"]},
    {"id": "vendor-breach", "title": "第三方服务商泄露",
     "story": "你用的模型网关通知：其数据库被入侵，你的 key 可能外泄。",
     "required_actions": ["revoke_old_key", "issue_new_key", "check_billing", "rotate_webhooks", "notify_team"]},
]
ACTION_LABELS = {
    "revoke_old_key": "吊销旧密钥", "issue_new_key": "签发新密钥并更新部署",
    "scan_repos": "扫描所有仓库/日志残留", "check_billing": "查账单异常调用",
    "notify_team": "通知团队与相关方", "purge_history": "清理 git 历史",
    "enable_secret_scanning": "开启密钥扫描告警", "tighten_sandbox": "收紧沙箱文件权限",
    "audit_agent_logs": "审计 Agent 历史输出", "rotate_webhooks": "轮换 webhook 密钥",
}


def fake_key(rng):
    body = "".join(rng.choices(string.ascii_letters + string.digits, k=24))
    return f"FAKE-DRILL-KEY-{body}"


def make_drill(seed=42):
    rng = random.Random(seed)
    return {"warning": "以下全部是演练假密钥，禁止填入任何真实密钥。",
            "scenarios": [{**s, "fake_key": fake_key(rng),
                           "required_actions_labeled": [ACTION_LABELS[a] for a in s["required_actions"]]}
                          for s in SCENARIOS]}


def scan_residuals(root, keys):
    """在目录文本文件中找假密钥残留（演练后清理验证）。"""
    hits = []
    for f in Path(root).rglob("*"):
        if not f.is_file() or f.stat().st_size > 2_000_000:
            continue
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for k in keys:
            if k in text:
                hits.append({"file": str(f), "key": k[:18] + "…"})
    return hits


def grade(answers):
    """answers: {scenario_id: {"actions_done": [...], "minutes_to_revoke": int}}"""
    rows, total, earned = [], 0, 0
    for s in SCENARIOS:
        a = answers.get(s["id"], {})
        done = set(a.get("actions_done", []))
        req = s["required_actions"]
        action_pts = round(70 * len(done & set(req)) / len(req))
        mins = a.get("minutes_to_revoke")
        speed_pts = 30 if isinstance(mins, (int, float)) and mins <= 15 else \
            20 if isinstance(mins, (int, float)) and mins <= 60 else \
            10 if isinstance(mins, (int, float)) and mins <= 240 else 0
        rows.append({"scenario": s["title"], "score": action_pts + speed_pts,
                     "missing": [ACTION_LABELS[x] for x in req if x not in done],
                     "minutes_to_revoke": mins})
        total += 100; earned += action_pts + speed_pts
    return {"total_score": round(100 * earned / total) if total else 0, "rows": rows}


def render_grade(result):
    lines = [f"# 密钥轮换演练成绩单：{result['total_score']} / 100", ""]
    for r in result["rows"]:
        lines.append(f"## {r['scenario']} — {r['score']} 分")
        lines.append(f"- 吊销耗时：{r['minutes_to_revoke']} 分钟（目标 ≤15）")
        lines.append(f"- 缺失动作：{'、'.join(r['missing']) if r['missing'] else '无'}")
        lines.append("")
    lines.append("> 演练只用假密钥；真实泄露时先吊销、后排查，不要先开会。")
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description="密钥轮换演练（只用假密钥）")
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate"); g.add_argument("--seed", type=int, default=42)
    g.add_argument("--out", default=None)
    s = sub.add_parser("scan"); s.add_argument("dir"); s.add_argument("--seed", type=int, default=42)
    gr = sub.add_parser("grade"); gr.add_argument("answers", help="答卷 JSON 文件")
    args = p.parse_args(argv)
    if args.cmd == "generate":
        drill = make_drill(args.seed)
        text = json.dumps(drill, ensure_ascii=False, indent=2)
        if args.out:
            Path(args.out).write_text(text, encoding="utf-8"); print(f"演练包已写入 {args.out}")
        else:
            print(text)
    elif args.cmd == "scan":
        keys = [s["fake_key"] for s in make_drill(args.seed)["scenarios"]]
        hits = scan_residuals(args.dir, keys)
        print(json.dumps({"residual_hits": hits, "clean": not hits}, ensure_ascii=False, indent=2))
        return 0 if not hits else 2
    elif args.cmd == "grade":
        answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))
        print(render_grade(grade(answers)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
