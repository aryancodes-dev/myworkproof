<div align="center">

<h1>🛡️ MyWorkProof</h1>

<h3><em>"I wrote this code myself" — process report</em></h3>

<p><strong>Watch a file while you work, get timestamped snapshots and a 1-page growth report to attach with your assignment.</strong></p>

<a href="https://github.com/aryancodes-dev/myworkproof"><img src="https://img.shields.io/badge/GitHub-aryancodes--dev-181717?style=for-the-badge&amp;logo=github" alt="GitHub"></a>
<a href="https://github.com/aryancodes-dev/myworkproof"><img src="https://img.shields.io/badge/Python-100%25-3776AB?style=for-the-badge&amp;logo=python&amp;logoColor=white" alt="Python"></a>
<a href="https://github.com/aryancodes-dev/myworkproof"><img src="https://img.shields.io/badge/100%25_Local-No_Upload_No_Account-36D6C5?style=for-the-badge" alt="Local Only"></a>
<a href="https://github.com/aryancodes-dev/myworkproof"><img src="https://img.shields.io/badge/Dependencies-None-FFD700?style=for-the-badge" alt="No Dependencies"></a>

<p><strong>Python, no dependencies. Local only — no upload, no account.</strong></p>

</div>

---

## ✨ What It Is

Teachers now suspect every assignment is AI-pasted. Honest students have no easy proof.

**MyWorkProof watches one file while you work** (local only, no upload, no account) and saves a **timestamped snapshot every time the file changes**. At submission it generates a **1-page report**: sessions, time span, and how the code grew step by step.

> ### *Your work process is your proof.*

---

## ⚠️ Honest Limit — Read This First

This report shows an **edit history**. It does **not**, by itself, prove who typed the code — and the report says so plainly.

A large paste in one snapshot is **flagged in the report, not hidden**. Judge it together with the student's explanation, viva, or live coding if needed.

---

## 🚀 How To Use It (For A Real Assignment)

### 1. Start watching BEFORE you start writing

```bash
python myworkproof.py watch assignment.py
```

### 2. Write your code normally in your editor

Every change is snapshotted automatically (default: checked every few seconds). When you are done, press **Ctrl+C** in the MyWorkProof window.

### 3. Generate the report

```bash
python myworkproof.py report assignment.py
```

You get:
- `assignment-PROOF.md` — attach with your assignment
- `assignment-PROOF.html` — printable version, open in a browser

### Options

```bash
python myworkproof.py watch assignment.py --interval 10
```

`--interval 10` checks every 10 seconds.

Data lives in `.myworkproof/<name>/` next to your file:
`snapshots/0001.py, 0002.py, ...` + `log.jsonl` (one line per snapshot).

---

## 📄 What The Report Contains

| | |
|:---|:---|
| 🕐 | **First / last snapshot time, total time span** |
| 📅 | **Number of sessions** — a new session starts after 30 minutes with no changes |
| 📈 | **Step-by-step growth table** — time, lines, change (+/-), characters, snapshot hash |
| 🗣️ | **A plain-language verdict** — including a warning if one snapshot added a suspiciously large number of lines at once |

---

## ⏱️ Try It In 2 Minutes (Demo)

```bash
# Terminal 1:
python myworkproof.py watch demo.py --interval 2

# Terminal 2 / editor: write demo.py a few lines at a time, saving between

# Terminal 1: Ctrl+C, then:
python myworkproof.py report demo.py
```

---

## 🛠️ Tech

| | |
|:---|:---|
| **Language** | Python 100% |
| **Dependencies** | None |
| **Storage** | Local only — `.myworkproof/` next to your file |
| **Output** | `.md` report + printable `.html` report |

---

## 📁 Project Structure

```
myworkproof/
├── myworkproof.py   # Watch + report — the whole tool
└── README.md        # This file
```

---

## 🔗 Links

| | |
|:---|:---|
| 🐙 **GitHub** | [github.com/aryancodes-dev/myworkproof](https://github.com/aryancodes-dev/myworkproof) |
| 🌐 **Portfolio** | [aryancodes-dev.github.io](https://aryancodes-dev.github.io/) |
| 💼 **LinkedIn** | [aryan-kumar-shah-933222443](https://www.linkedin.com/in/aryan-kumar-shah-933222443) |

---

<div align="center">

<h3>💜 <em>Made by Aryan Kumar Shah — Aspiring Software Developer</em></h3>

<h3>🛡️ <em>Write it yourself. Prove it honestly.</em></h3>

</div>
