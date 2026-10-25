# MyWorkProof — "I wrote this code myself" process report

Teachers now suspect every assignment is AI-pasted. Honest students have
no easy proof. MyWorkProof watches **one file while you work** (local only,
no upload, no account) and saves a timestamped snapshot every time the
file changes. At submission it generates a 1-page report: sessions, time
span, and how the code grew step by step.

## Honest limit — read this first

This report shows an **edit history**. It does **not**, by itself, prove
who typed the code — and the report says so plainly. A large paste in one
snapshot is flagged in the report, not hidden. Judge it together with the
student's explanation, viva, or live coding if needed.

## How to use it (for a real assignment)

```bash
# 1. Start watching BEFORE you start writing
python myworkproof.py watch assignment.py

# 2. Write your code normally in your editor.
#    Every change is snapshotted automatically (default: checked every 30s).
#    When you are done, press Ctrl+C in the MyWorkProof window.

# 3. Generate the report
python myworkproof.py report assignment.py
#    → assignment-PROOF.md  (attach with your assignment)
#    → assignment-PROOF.html (printable version, open in a browser)
```

Options: `--interval 10` checks every 10 seconds.
Data lives in `.myworkproof/<name>/` next to your file:
`snapshots/0001.py, 0002.py, ...` + `log.jsonl` (one line per snapshot).

## What the report contains
- First / last snapshot time, total time span
- Number of sessions (a new session starts after 30 minutes with no changes)
- Step-by-step growth table: time, lines, change (+/-), characters, snapshot hash
- A plain-language verdict — including a warning if one snapshot added
  a suspiciously large number of lines at once

## Try it in 2 minutes (demo)
```bash
# Terminal 1:
python myworkproof.py watch demo.py --interval 2
# Terminal 2 / editor: write demo.py a few lines at a time, saving between each.
# Terminal 1: Ctrl+C, then:
python myworkproof.py report demo.py
```

## Tech
Python 3 · Standard library only, zero dependencies · MIT License

Made by Aryan Kumar Shah · BCA, MAKAUT
