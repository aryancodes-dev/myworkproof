#!/usr/bin/env python3
"""
MyWorkProof — "I wrote this code myself" process report.

Problem: teachers now suspect every assignment is AI-pasted. Honest
students have no easy proof. MyWorkProof watches ONE file while you work
(local only, no upload, no account) and saves a timestamped snapshot
every time the file changes. At submission it generates a 1-page report:
sessions, time span, and how the code grew step by step.

Honest limit: this report shows an edit HISTORY. It does not, by itself,
prove who typed the code. A teacher still has to accept it — which is why
the report says so plainly, instead of claiming forensic proof.

Usage:
    python myworkproof.py watch  assignment.py
        # work on assignment.py in your editor, press Ctrl+C when done
    python myworkproof.py watch  assignment.py --interval 10
    python myworkproof.py report assignment.py
        # creates assignment-PROOF.md and assignment-PROOF.html
    python myworkproof.py report assignment.py --out my-proof.md

Data layout (next to the watched file, or in --dir):
    .myworkproof/<name>/snapshots/NNNN.py   timestamped copies
    .myworkproof/<name>/log.jsonl           one JSON line per snapshot
    assignment-PROOF.md / .html             the report
Only the Python standard library is used. No dependencies.
"""
import argparse
import hashlib
import html as htmlmod
import json
import sys
import time
from datetime import datetime
from pathlib import Path

SESSION_GAP_SECONDS = 30 * 60  # a new session after 30 min of no changes


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()[:12]


def proof_dir(target: Path, base: Path | None) -> Path:
    root = (base or target.parent) / ".myworkproof" / target.stem
    (root / "snapshots").mkdir(parents=True, exist_ok=True)
    return root


def snapshot_path(root: Path, index: int, target: Path) -> Path:
    return root / "snapshots" / f"{index:04d}{target.suffix}"


def load_log(root: Path) -> list[dict]:
    log_file = root / "log.jsonl"
    entries: list[dict] = []
    if log_file.exists():
        for line in log_file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return entries


def append_log(root: Path, entry: dict) -> None:
    with open(root / "log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def take_snapshot(target: Path, root: Path, entries: list[dict]) -> dict | None:
    """Save a snapshot if the content changed. Returns the entry or None."""
    try:
        text = target.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        print(f"Waiting for {target} to exist...", flush=True)
        return None
    digest = sha256_text(text)
    if entries and entries[-1]["sha"] == digest:
        return None
    index = len(entries) + 1
    snap = snapshot_path(root, index, target)
    snap.write_text(text, encoding="utf-8")
    entry = {
        "index": index,
        "time": datetime.now().isoformat(timespec="seconds"),
        "lines": text.count("\n") + (1 if text and not text.endswith("\n") else 0),
        "chars": len(text),
        "sha": digest,
        "file": snap.name,
    }
    append_log(root, entry)
    entries.append(entry)
    prev_lines = entries[-2]["lines"] if len(entries) > 1 else 0
    print(f"[{entry['time']}] Snapshot #{index}: {entry['lines']} lines "
          f"({entry['lines'] - prev_lines:+d}), {entry['chars']} chars", flush=True)
    return entry


def cmd_watch(args) -> int:
    target = Path(args.file)
    root = proof_dir(target, Path(args.dir) if args.dir else None)
    entries = load_log(root)
    print(f"MyWorkProof is watching: {target}")
    print(f"Snapshots go to: {root}")
    print(f"Checking every {args.interval}s. Edit the file, then press Ctrl+C.")
    print("This stays on YOUR computer — nothing is uploaded anywhere.")
    try:
        while True:
            take_snapshot(target, root, entries)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped. Run this to make your report:")
        print(f"  python myworkproof.py report {target}")
        return 0


def sessions(entries: list[dict]) -> list[list[dict]]:
    """Group snapshots into sessions: a new session after a 30-min gap."""
    groups: list[list[dict]] = []
    for e in entries:
        if not groups:
            groups.append([e])
            continue
        prev = datetime.fromisoformat(groups[-1][-1]["time"])
        cur = datetime.fromisoformat(e["time"])
        if (cur - prev).total_seconds() > SESSION_GAP_SECONDS:
            groups.append([e])
        else:
            groups[-1].append(e)
    return groups


def build_report(target: Path, entries: list[dict]) -> tuple[str, str]:
    """Returns (markdown, html)."""
    if not entries:
        raise SystemExit("No snapshots found. Run 'watch' on this file first.")
    first, last = entries[0], entries[-1]
    t0 = datetime.fromisoformat(first["time"])
    t1 = datetime.fromisoformat(last["time"])
    span = t1 - t0
    hours = span.total_seconds() / 3600
    sess = sessions(entries)
    # Biggest single jump: if the whole file appeared at once, say so honestly.
    jumps = []
    prev_lines = 0
    for e in entries:
        jumps.append((e["lines"] - prev_lines, e))
        prev_lines = e["lines"]
    biggest, biggest_entry = max(jumps, key=lambda x: x[0])

    rows_md, rows_html = [], []
    prev_lines = 0
    for e in entries:
        delta = e["lines"] - prev_lines
        prev_lines = e["lines"]
        rows_md.append(f"| #{e['index']} | {e['time']} | {e['lines']} | {delta:+d} | {e['chars']} | `{e['sha']}` |")
        rows_html.append(f"<tr><td>#{e['index']}</td><td>{e['time']}</td>"
                         f"<td>{e['lines']}</td><td>{delta:+d}</td>"
                         f"<td>{e['chars']}</td><td><code>{e['sha']}</code></td></tr>")

    verdict = (
        f"The file grew gradually over {len(entries)} snapshots in "
        f"{len(sess)} session(s) — consistent with code written step by step."
        if biggest <= max(30, last["lines"] // 2)
        else f"Note: snapshot #{biggest_entry['index']} added {biggest} lines at once. "
             "Large pastes can look like this too — this report shows history, "
             "it does not by itself prove who typed the code."
    )

    md = f"""# MyWorkProof — Process Report

**File:** `{target.name}`
**First snapshot:** {first['time']}
**Last snapshot:** {last['time']}
**Time span:** {span} ({hours:.1f} hours)
**Sessions:** {len(sess)} (a new session starts after 30 minutes with no changes)
**Snapshots:** {len(entries)}
**Final size:** {last['lines']} lines, {last['chars']} characters

## What this shows

{verdict}

This report was generated locally from timestamped snapshots. It shows
*how* the file changed over time. It does not claim to prove authorship
on its own — please judge it together with the student's explanation,
viva, or live coding if needed.

## Growth step by step

| Snapshot | Time | Lines | Change | Characters | Snapshot hash |
|----------|------|-------|--------|------------|---------------|
{chr(10).join(rows_md)}

## Sessions

"""
    for i, s in enumerate(sess, 1):
        md += (f"- Session {i}: {s[0]['time']} → {s[-1]['time']}, "
               f"{len(s)} snapshot(s), {s[0]['lines']} → {s[-1]['lines']} lines\n")
    md += "\n*Generated by MyWorkProof (local only, no upload).*\n"

    html_doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>MyWorkProof — {htmlmod.escape(target.name)}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:32px auto;padding:0 16px;line-height:1.5;color:#111}}
table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #ccc;padding:6px 10px;text-align:left}}
.note{{background:#fff7ed;border:1px solid #fdba74;padding:12px;border-radius:10px}}</style>
</head><body><h1>MyWorkProof — Process Report</h1>
<p><strong>File:</strong> {htmlmod.escape(target.name)}<br>
<strong>First snapshot:</strong> {first['time']}<br>
<strong>Last snapshot:</strong> {last['time']}<br>
<strong>Time span:</strong> {span} ({hours:.1f} hours)<br>
<strong>Sessions:</strong> {len(sess)} &nbsp; <strong>Snapshots:</strong> {len(entries)}<br>
<strong>Final size:</strong> {last['lines']} lines, {last['chars']} characters</p>
<p class="note">{htmlmod.escape(verdict)} This report shows <em>how</em> the file changed
over time. It does not claim to prove authorship on its own.</p>
<h2>Growth step by step</h2>
<table><tr><th>Snapshot</th><th>Time</th><th>Lines</th><th>Change</th><th>Characters</th><th>Hash</th></tr>
{''.join(rows_html)}</table>
<p><em>Generated by MyWorkProof (local only, no upload).</em></p></body></html>"""
    return md, html_doc


def cmd_report(args) -> int:
    target = Path(args.file)
    root = proof_dir(target, Path(args.dir) if args.dir else None)
    entries = load_log(root)
    md, html_doc = build_report(target, entries)
    md_path = Path(args.out) if args.out else target.with_name(f"{target.stem}-PROOF.md")
    html_path = md_path.with_suffix(".html")
    md_path.write_text(md, encoding="utf-8")
    html_path.write_text(html_doc, encoding="utf-8")
    print(f"Report written: {md_path} ({len(entries)} snapshots, "
          f"{len(sessions(entries))} session(s))")
    print(f"Printable version: {html_path}")
    print("Attach one of these with your assignment file.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="MyWorkProof — code process report (local only)")
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("watch", help="Watch a file and snapshot it on every change")
    w.add_argument("file")
    w.add_argument("--interval", type=float, default=30, help="Check interval in seconds (default 30)")
    w.add_argument("--dir", default=None, help="Where to store .myworkproof (default: next to the file)")
    w.set_defaults(func=cmd_watch)
    r = sub.add_parser("report", help="Generate the proof report from snapshots")
    r.add_argument("file")
    r.add_argument("--out", default=None, help="Markdown report path (default: <name>-PROOF.md)")
    r.add_argument("--dir", default=None, help="Where .myworkproof lives (default: next to the file)")
    r.set_defaults(func=cmd_report)
    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
