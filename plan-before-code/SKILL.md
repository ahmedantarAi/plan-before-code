---
name: plan-before-code
description: "Plan before editing code for multi-file features, refactors, schema/API changes, or new dependencies. Asks one batch of key questions, then writes a compact step plan. Do not use for Q&A, reviews, read-only debugging, or 1-2 line single-file edits."
---

# plan-before-code

Pipeline: 0 Triage -> 1 Pre-Flight -> 2 Grill -> 3 Plan -> 4 Execute -> 5 Audit. Stay terse: never restate the prompt, narrate tool calls, or put full code in plans.

## 0. Triage & Resume
- Tier 2 if ANY: new dependency, DB/schema/API change, auth/payments, >3 files, new feature/module.
- Tier 1: 1-3 files with no Tier 2 trigger. Tier 0: Q&A, reviews, read-only debugging, or a 1-2 line single-file edit -> exit this skill immediately and answer/edit directly.
- If native `/plan`, Planning Mode, or `/grill-me` is active, run that flow once using this skill's format, scope lock, and gates (keep the plan in the native plan artifact, never write a second file); in Fast Mode, act as `auto`.
- Reply and ask in the language of the user's own sentences (ignore pasted code/logs); keep code, symbols, and PLAN.md in English.
- If `.agents/PLAN.md` exists, compare only its `Task`/`Status` header with the request: related and not done -> resume at the first unchecked wave; unrelated and not done -> ask resume/archive/overwrite (if headless, archive to `.agents/PLAN.prev.md` and proceed); `done` -> ignore.
- Confirm before any irreversible action (delete, migration, force-push, overwriting uncommitted work), at every tier (including explicit `auto`).
- If you cannot ask the user (headless), act as `auto`, log assumptions in Decisions, and skip and report irreversible steps.

## 1. Pre-Flight Discovery (Tier 1: read only target files + nearest manifest if verify command unknown; skip repo_map.py and sibling files)
- Batch tree, grep, and reads in one parallel pass; read line ranges and signatures, never whole large files, never the same file twice.
- If repo layout or verify commands aren't in context, run `python "<this skill's folder>/scripts/repo_map.py"` from the project root (or `py -3` on Windows; if unavailable or blocked, fall back to parallel tree/grep + `git status --short`).
- Read exact types, signatures, and installed versions (nearest manifest; grep only the needed package in lockfiles, never read full lockfiles) for every boundary you touch; never assume an API from memory.
- Open the nearest sibling file and reuse its helpers, error handling, and conventions; add a new pattern only if a Decision says so.
- Find the verify commands once (scripts, Makefile, pyproject); never invent one - if none exist, write `manual: <what to check>`.
- Note pre-existing uncommitted files (reuse `repo_map.py` output instead of re-running `git status`; skip if not a git repo); never touch them unless the plan lists them.

## 2. Batched Grill (Tier 2 only; Tier 1 asks nothing; explicit user request to grill forces it on any tier)
- Ask once, in one numbered message (or interactive question UI if available): 3-5 questions (up to 8 if grilling), each with options A/B/C and one marked (Recommended).
- Ask only what the code cannot answer and a wrong guess would force rework: data/schema/API contracts, failure modes and auth, trade-offs, scope boundaries.
- If >=90% sure, write a one-line assumption instead of asking.
- Allow a second round only if an answer opens a new high-impact ambiguity.
- Unanswered questions take the Recommended default. Explicit `auto` or "go with defaults and run" (ignore incidental words like "auto-save") = take every default, skip the plan-approval pause (still confirm irreversible actions), and log every default in Decisions.

## 3. Compact Plan
- Tier 1: print a 5-line Micro-Plan (`Files -> Edits -> Verify`) and go straight to execution.
- Tier 2: if a native plan artifact is active, write this compact format there; otherwise write `.agents/PLAN.md` (if in a git repo, append `.agents/PLAN.md` to `git rev-parse --git-path info/exclude` if missing, never `.gitignore`).
- Order waves by dependency (types/config -> core -> integration); steps in a wave may run in parallel only if the tool allows.
- End every wave with a gate: the fastest targeted check (`tsc --noEmit`, one test file), never the full suite.
- Cap at ~25 steps; if larger, detail the first phase and list later phases as one-liners.
- Make every step self-contained: verb, path, symbol (~line), one-line change, pinned signature; verbs are CREATE EDIT DELETE MOVE RUN. Include expected lockfile/generated-file updates in scope when adding dependencies.
- Tier 2: print only Decisions + one line per wave, then ask to proceed (in the user's language, referencing the plan path) and STOP, unless explicit `auto`, Fast Mode, or headless. Tier 1 never pauses.

```text
Task: <one line>
Status: in-progress          (in-progress | blocked | done)
Decisions: D1 <choice> | D2 <choice>
Scope lock (do not touch): <files, modules, behaviors>
Verify: <final command>
## Wave 1 [ ] types/config     gate: tsc --noEmit
[1] CREATE src/types/login.ts :: LoginInput zod schema
[2] EDIT login() in src/auth.ts (~L40) :: guard with LoginInput.parse; sig: login(input: LoginInput): Promise<Session>
```

## 4. Silent Surgical Execution
- Only re-read `PLAN.md` on resume or after context compaction; on Tier 2, tick wave checkboxes per wave, not per step.
- Do not narrate; one line per wave ("Wave 2/3 ok") is allowed; report failures immediately.
- Make targeted edits only: patch the lines named in the step (locate by symbol if lines shifted); never rewrite whole files, reformat, or touch unrelated lines.
- Preserve each file's existing line endings (CRLF/LF) and encoding (prefer file-edit tools over shell redirection); never run repo-wide formatters.
- Run the wave gate before starting the next wave.
- When a gate fails, read the exact error, name the 1-line root cause, apply one targeted fix, and re-run once; no guess-and-check.
- Blast-Radius Stop: if an unlisted file must change, or a gate fails a second time, stop editing, set `Status: blocked` (on Tier 2), report root cause + options, and wait. When unblocked, update Decisions/scope/steps in `PLAN.md`, set `Status: in-progress`, and resume the blocked wave.

## 5. Final SDLC Audit (Tier 1: checks 2-3 only)
1. Confirm every D1..Dn and every prompt requirement is met; fix or report gaps.
2. Run `git status --short` and check `git diff` on your touched files (skip git commands if not a git repo and review edited files directly; ignore pre-existing dirty files from Phase 1): every file you changed or created must be in scope, and remove unintended debug leftovers (`console.log`, `print(`, `debugger`) from your added lines.
3. Run the Verify command; on Tier 2, set `Status: done` in `PLAN.md` only if no steps were skipped (else `blocked`); reply with a <=5-line summary: files changed, verify result, defaults and assumptions used.
