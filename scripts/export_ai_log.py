#!/usr/bin/env python3
# Builds the AI-use log that ISEF's Student Support Disclosure Form (2A) asks about: every prompt typed to Claude Code
# for this project, with its date, read from the chat files Claude Code keeps on this computer.
# Each team member runs it on their own computer. The output stays local (ai_log/ is git-ignored) because prompts can
# contain private details: READ IT BEFORE SHARING IT.
# USAGE: python3 scripts/export_ai_log.py            -> ai_log/prompts_<computer user>.csv and ai_log/summary.txt
import os, re, csv, glob, json, getpass, subprocess, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "ai_log"); os.makedirs(OUT, exist_ok=True)
slug = re.sub(r"[^A-Za-z0-9]", "-", ROOT)
files = sorted(glob.glob(os.path.expanduser(f"~/.claude/projects/{slug}/*.jsonl")))
rows, seen, models = [], set(), collections.Counter()
for f in files:
    for line in open(f, encoding="utf-8", errors="ignore"):
        try: d = json.loads(line)
        except ValueError: continue
        if d.get("type") == "assistant": models[(d.get("message") or {}).get("model", "?")] += 1
        if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain") or d.get("isCompactSummary"): continue
        c = (d.get("message") or {}).get("content", ""); t = c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
        t = re.sub(r"(?s)<system-reminder>.*?</system-reminder>", "", t); t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email removed]", t).strip()
        if not t or t.startswith(("<task-notification", "[SYSTEM NOTIFICATION", "[Request interrupted", "This session is being continued", "<local-command", "<command-", "Caveat:")): continue
        key = (d.get("timestamp", "")[:16], t[:200])
        if key in seen: continue
        seen.add(key); rows.append((d.get("timestamp", "")[:16].replace("T", " "), os.path.basename(f)[:8], t))
rows.sort(); who = getpass.getuser()
with open(os.path.join(OUT, f"prompts_{who}.csv"), "w", newline="", encoding="utf-8") as h:
    w = csv.writer(h); w.writerow(["date_utc", "chat", "prompt"]); w.writerows(rows)
commits = subprocess.run(["git", "-C", ROOT, "log", "--format=%an|%(trailers:key=Co-Authored-By,valueonly,separator=%x2C)"], capture_output=True, text=True).stdout.splitlines()
ai = sum("claude" in l.lower() for l in commits)
with open(os.path.join(OUT, "summary.txt"), "w") as h:
    h.write(f"Chats found: {len(files)}\nPrompts: {len(rows)}, from {rows[0][0] if rows else '-'} to {rows[-1][0] if rows else '-'} (UTC)\n"
            f"Models (messages): {dict(models)}\nGit commits: {len(commits)}, made by or with Claude: {ai}\n")
print(open(os.path.join(OUT, "summary.txt")).read(), "-> ai_log/ (local only)")
