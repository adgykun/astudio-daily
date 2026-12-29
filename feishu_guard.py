#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按北京时间自然日去重推送飞书失败告警。成功时不调用本脚本。"""
import datetime
import json
import os
import sys
import urllib.request

webhook = os.environ.get("FEISHU_WEBHOOK", "").strip()
if not webhook:
    print("::warning::未配置 FEISHU_WEBHOOK，跳过失败通知")
    sys.exit(0)

bj = datetime.timezone(datetime.timedelta(hours=8))
today = datetime.datetime.now(bj).strftime("%Y-%m-%d")
state_file = ".alert-state.json"
state = {}
if os.path.exists(state_file):
    try:
        state = json.load(open(state_file, encoding="utf-8"))
    except Exception:
        pass
if state.get("last_alert_date") == today:
    print("今日已推送过失败告警，静默跳过（北京时间 %s）" % today)
    sys.exit(0)

repo = os.environ.get("GITHUB_REPOSITORY", "")
run_url = "https://github.com/%s/actions/runs/%s" % (repo, os.environ.get("GITHUB_RUN_ID", ""))
log_file = os.environ.get("LOG_FILE", "")
tail = ""
if log_file and os.path.exists(log_file):
    lines = open(log_file, encoding="utf-8", errors="replace").read().splitlines()
    tail = "\n".join(lines[-25:])
text = "【%s】签到失败（%s 北京时间）\n触发：%s\n运行：%s\n日志尾部：\n%s" % (
    repo, today, os.environ.get("GITHUB_EVENT_NAME", ""), run_url, tail[:3000])
payload = json.dumps({"msg_type": "text", "content": {"text": text}}).encode("utf-8")
req = urllib.request.Request(webhook, data=payload, headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=60) as r:
    print("飞书响应：", r.status, r.read().decode("utf-8", "replace")[:200])
with open(state_file, "w", encoding="utf-8") as f:
    json.dump({"last_alert_date": today}, f)
