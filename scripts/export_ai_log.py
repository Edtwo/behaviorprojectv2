#!/usr/bin/env python3
# Builds the AI-use log that ISEF's Student Support Disclosure Form (2A) asks about: every prompt typed to Claude Code
# for this project AND Claude's written replies, with dates, read from the chat files Claude Code keeps on the computer it ran on.
# Chats run on the web or in the cloud are NOT on your computer: run this inside each cloud chat too (ask Claude to run it and send you the file).
# The output stays local (ai_log/ is git-ignored) because chats can contain private details: READ IT BEFORE SHARING IT.
# Emails and long codes (keys, tokens) are blanked out, but check for yourself.
# USAGE: python3 scripts/export_ai_log.py            -> ai_log/log_<computer user>.csv and ai_log/summary.txt
import os, re, csv, glob, json, getpass, subprocess, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "ai_log"); os.makedirs(OUT, exist_ok=True)
slug = re.sub(r"[^A-Za-z0-9]", "-", ROOT)
files = sorted(glob.glob(os.path.expanduser(f"~/.claude/projects/{slug}/*.jsonl")))
SKIP = ("<task-notification", "[SYSTEM NOTIFICATION", "[Request interrupted", "This session is being continued", "<local-command", "<command-", "Caveat:", "Tool loaded.", "Another Claude session", "[Image:")
def words(c): return c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text")
def secret(m):      # any long run of letters and digits with no spaces, unless it is a web link or a file path
    w = m[0]; return w if re.search(r"https?://|\]\(|\.(py|md|csv|js|html|png|json|cha)\b", w) or not (re.search(r"\d", w) and re.search(r"[A-Za-z]", w)) else "[code removed]"
def clean(t):
    t = re.sub(r"(?s)<system-reminder>.*?</system-reminder>", "", t); t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email removed]", t)
    return re.sub(r"\S{20,}", secret, t).strip()
rows, seen, models = [], set(), collections.Counter()
for f in files:
    for line in open(f, encoding="utf-8", errors="ignore"):
        try: d = json.loads(line)
        except ValueError: continue
        kind, m = d.get("type"), d.get("message") or {}; a = d.get("attachment") or {}
        if d.get("isMeta") or d.get("isSidechain") or d.get("isCompactSummary"): continue
        if kind == "assistant": models[m.get("model", "?")] += 1; who, t = "Claude", words(m.get("content"))
        elif kind == "user" and (d.get("origin") or {}).get("kind", "human") == "human": who, t = "student", words(m.get("content"))
        elif kind == "attachment" and a.get("type") == "queued_command" and (a.get("origin") or {}).get("kind", "human") == "human": who, t = "student", words(a.get("prompt"))      # typed while Claude was working
        else: continue
        t = clean(t)
        if not t or t.startswith(SKIP): continue
        key = (who, d.get("timestamp", "")[:16], t[:200])
        if key in seen: continue
        seen.add(key); rows.append((d.get("timestamp", "")[:19].replace("T", " "), os.path.basename(f)[:8], who, t))
rows.sort(key=lambda r: r[0]); user = getpass.getuser(); asked = [r for r in rows if r[2] == "student"]
with open(os.path.join(OUT, f"log_{user}.csv"), "w", newline="", encoding="utf-8") as h:
    w = csv.writer(h); w.writerow(["date_utc", "chat", "who", "text"]); w.writerows(rows)
commits = subprocess.run(["git", "-C", ROOT, "log", "--format=%an|%(trailers:key=Co-Authored-By,valueonly,separator=%x2C)"], capture_output=True, text=True).stdout.splitlines()
ai = sum("claude" in l.lower() for l in commits)
with open(os.path.join(OUT, "summary.txt"), "w") as h:
    h.write(f"Chats found: {len(files)}\nPrompts: {len(asked)}, replies: {len(rows) - len(asked)}, from {rows[0][0] if rows else '-'} to {rows[-1][0] if rows else '-'} (UTC)\n"
            f"Models (messages): {dict(models)}\nGit commits: {len(commits)}, made by or with Claude: {ai}\n")
print(open(os.path.join(OUT, "summary.txt")).read(), "-> ai_log/ (local only)")
