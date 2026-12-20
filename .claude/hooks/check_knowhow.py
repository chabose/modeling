#!/usr/bin/env python3
"""Stop hook: modeling/ の成果物を変えたのに知見を記録せずに終わろうとしたら、1回だけ止める。

「前回の確認以降」に変わったファイルを更新時刻で調べる。
- 成果物あり & (NOTES.md か PLAYBOOK.md が未更新) → 止めて確認を求める
- 止めた後もう一度終わろうとしたら必ず通す (無限に止めない)。NOTES.md が未更新のままならユーザーに知らせる
"""
import json, os, sys, time
from datetime import datetime

ROOT = os.path.realpath(os.environ.get("MODELING_ROOT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
STATE = os.environ.get("MODELING_HOOK_STATE") or os.path.join(ROOT, ".claude", "state")
EXT = {".py", ".stl", ".3mf", ".svg", ".blend", ".step", ".stp", ".scad", ".obj", ".gcode"}
SKIP = {".claude", "__pycache__", ".git", "node_modules"}


def mtime(p):
    try: return os.path.getmtime(p)
    except OSError: return 0.0


def parse_ts(s):
    try: return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except Exception: return None


def transcript(path, since):
    """(セッション開始時刻, since 以降にこのセッションが modeling を触ったか)。ほかのセッションの変更で止めないため。"""
    start, touched = None, False
    with open(path, encoding="utf-8") as f:
        for line in f:
            if '"timestamp"' not in line: continue
            try: d = json.loads(line)
            except ValueError: continue
            t = parse_ts(d.get("timestamp") or "")
            if t is None: continue
            if start is None: start = t
            if touched or t < (since or start) or d.get("type") != "assistant": continue
            for c in (d.get("message") or {}).get("content") or []:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    where = (d.get("cwd") or "") + "/ " + json.dumps(c.get("input"), ensure_ascii=False)
                    if ROOT in where or "modeling/" in where: touched = True
    return start, touched


def changed(since):
    """案件フォルダ → 変わった成果物"""
    out = {}
    for d, subs, files in os.walk(ROOT):
        subs[:] = [s for s in subs if s not in SKIP]
        for n in files:
            if os.path.splitext(n)[1].lower() in EXT and mtime(os.path.join(d, n)) > since:
                rel = os.path.relpath(os.path.join(d, n), ROOT); p = rel.split(os.sep)
                key = os.sep.join(p[:2]) if p[0] == "projects" and len(p) > 2 else p[0] if len(p) > 1 else ""
                out.setdefault(key, []).append(rel)
    return out


def main():
    h = json.load(sys.stdin)
    sf = os.path.join(STATE, os.path.basename(h.get("session_id") or "unknown") + ".json")
    try: st = json.load(open(sf))
    except (OSError, ValueError): st = {}
    now = time.time()

    def save(**k):
        os.makedirs(STATE, exist_ok=True)
        with open(sf, "w") as f: json.dump(k, f)

    start, touched = transcript(h["transcript_path"], st.get("since"))
    since = st.get("since") or start
    if since is None or not touched: return
    ch = changed(since)
    if not ch: return
    # lib/ や直下のファイルには NOTES.md が無いので PLAYBOOK.md だけを見る
    notes = [k for k in ch if k not in ("", "lib") and mtime(os.path.join(ROOT, k, "NOTES.md")) <= since]
    play = mtime(os.path.join(ROOT, "PLAYBOOK.md")) <= since
    if not notes and not play: return save(since=now)
    if st.get("asked") and h.get("stop_hook_active"):
        save(since=now)
        if notes: print(json.dumps({"systemMessage": "modeling: NOTES.md に記録が無いまま終わりました → " + ", ".join(sorted(notes))}, ensure_ascii=False))
        return
    save(since=since, asked=True)
    msg = ["modeling/ の成果物が変わりましたが、知見の記録がまだです。終わる前に確認してください。", "変わった場所: " + ", ".join(f"{k or '(直下)'} ({len(v)}件)" for k, v in sorted(ch.items()))]
    if notes: msg.append("- 案件の判断 (値の理由、試して駄目だったこと) を追記: " + ", ".join(f"modeling/{k}/NOTES.md" for k in sorted(notes)))
    if play: msg.append("- 次の案件でも使える知見があれば modeling/PLAYBOOK.md に追記。無ければ無理に書かず、「汎用の知見なし」と理由を1行でユーザーに伝える。")
    msg.append("記録のためだけの水増しはしない。前の回答を繰り返さず、記録した内容だけを短く伝える。")
    print(json.dumps({"decision": "block", "reason": "\n".join(msg)}, ensure_ascii=False))


main()
