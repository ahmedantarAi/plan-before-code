# plan-before-code

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](plan-before-code/scripts/repo_map.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Works with Antigravity | Claude Code | Codex](https://img.shields.io/badge/Works%20with-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex-111827)](#install)

A compact, low-overhead 6-stage planning-to-verification skill for AI coding agents, paired with a stdlib-only, Windows/NTFS-safe repository mapper.

It keeps agents from guessing contracts, rewriting unrelated code, or stalling on over-engineered plans — while skipping planning entirely for trivial edits and Q&A.

## 6-Stage Pipeline

| Stage | Name | What it does |
| :--- | :--- | :--- |
| **0** | **Triage & Resume** | Routes work to **Tier 0** (Q&A, reviews, read-only debugging, 1–2 line single-file edits → exit immediately), **Tier 1** (1–3 files, no Tier 2 trigger → lightweight micro-plan, no pause), or **Tier 2** (new dependency, DB/schema/API change, auth/payments, >3 files, new feature/module → full flow). Resumes unfinished `.agents/PLAN.md` tasks, defers to native `/plan`, `/grill-me`, or Fast Mode without double-planning, and always confirms irreversible actions. |
| **1** | **Pre-Flight Discovery** | Reads target files, exact signatures, nearest sibling conventions, and verify commands in parallel. Runs stdlib-only `repo_map.py` when layout or verify commands aren't in context (skipped on Tier 1) and records pre-existing uncommitted files to leave untouched. |
| **2** | **Batched Grill** *(Tier 2)* | Asks one numbered batch of 3–5 high-impact questions (up to 8 if explicitly grilling), each with A/B/C options and a `(Recommended)` default — only for decisions the code cannot answer. Explicit `auto` or "go with defaults and run" applies every default and skips the approval pause (irreversible actions still require confirmation). |
| **3** | **Compact Plan** | Tier 1 prints a 5-line Micro-Plan (`Files -> Edits -> Verify`) and runs straight through. Tier 2 writes a dependency-ordered plan to `.agents/PLAN.md` (added to `.git/info/exclude`, never `.gitignore`, or kept in the native plan artifact): capped at ~25 self-contained steps (`CREATE`, `EDIT`, `DELETE`, `MOVE`, `RUN`) with `Decisions`, `Scope lock`, and fast targeted wave gates, then pauses for approval. |
| **4** | **Silent Surgical Execution** | Makes targeted line-level edits only (preserving CRLF/LF and encoding; no repo-wide formatters), ticks checkboxes per wave, and runs each wave gate before advancing. Enforces a **Blast-Radius Stop**: halts editing and marks `Status: blocked` if an unlisted file must change or a gate fails twice. |
| **5** | **Final SDLC Audit** | Confirms every decision (`D1..Dn`) and requirement is met, inspects `git status --short` and `git diff` for scope creep and leftover debug statements (`console.log`, `print(`, `debugger`), runs the final verify command, sets `PLAN.md` to `done` (or `blocked`), and returns a concise summary (≤5 lines). |

## Repository Mapper (`repo_map.py`)

[`plan-before-code/scripts/repo_map.py`](plan-before-code/scripts/repo_map.py) uses only the Python standard library and produces a bounded snapshot of:

- **Tree** (`--depth 3`, `--max-lines 120`, capped at 25 entries per directory, skipping common build/cache folders)
- **Active Plan Header** (`Task:` / `Status:` lines from `.agents/PLAN.md`, if present)
- **Git Status** (`git -c core.quotepath=false status --short --branch`, capped at 30 lines)
- **Manifests / Verify Candidates** (`package.json`, `Makefile`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `requirements.txt`, etc.)

Built to be **Windows / NTFS safe**: detects both symlinks and NTFS junctions/reparse points (`os.path.isjunction` with `st_reparse_tag` fallback for `0xA0000003` and `0xA000000C`), avoids symlink cycles, reads manifests with `utf-8-sig`, and forces UTF-8 stdout (`errors="replace"`).

```bash
python plan-before-code/scripts/repo_map.py [path] [--depth 3] [--max-lines 120]
# Windows launcher:
py -3 plan-before-code/scripts/repo_map.py [path]
```

## Install

### Windows

1. Clone the repository and run [`sync-plan-before-code.bat`](sync-plan-before-code.bat) — it mirrors `plan-before-code\` via `robocopy /MIR` into `%USERPROFILE%\.agents\skills`, `%USERPROFILE%\.gemini\config\skills`, and `%USERPROFILE%\.claude\skills`:
   ```bat
   git clone https://github.com/ahmedantarAi/plan-before-code.git
   cd plan-before-code
   sync-plan-before-code.bat
   ```
2. Add the 3-line pointer from [`GLOBAL-RULE-POINTER.md`](GLOBAL-RULE-POINTER.md) to your tool's global rules/instructions file and reload skills in each tool.

### macOS / Linux

1. Clone the repository and copy `plan-before-code` into each tool's global skills folder:
   ```bash
   git clone https://github.com/ahmedantarAi/plan-before-code.git
   cd plan-before-code
   mkdir -p ~/.agents/skills ~/.gemini/config/skills ~/.claude/skills
   cp -r plan-before-code ~/.agents/skills/
   cp -r plan-before-code ~/.gemini/config/skills/
   cp -r plan-before-code ~/.claude/skills/
   ```
2. Add the 3-line pointer from [`GLOBAL-RULE-POINTER.md`](GLOBAL-RULE-POINTER.md) to your tool's global rules/instructions file and reload skills in each tool.

> To keep installs in sync after updating the skill, edit the repo copy and re-run `sync-plan-before-code.bat` (or re-copy on macOS/Linux).

## Repository Layout

```text
plan-before-code/
  SKILL.md                  # 6-stage skill specification
  scripts/
    repo_map.py             # Stdlib-only, Windows/NTFS-safe repo mapper
sync-plan-before-code.bat   # Windows mirror script for Antigravity, Claude Code & Codex
GLOBAL-RULE-POINTER.md      # 3-line global instruction snippet
LICENSE                     # MIT License (2026 Ahmed El Sheikh)
README.md
```

## License

[MIT](LICENSE) © 2026 Ahmed El Sheikh
