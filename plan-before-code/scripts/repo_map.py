#!/usr/bin/env python3
"""Compact repo map: tree, git status, active plan header, and verify candidates. Stdlib only.

Usage: python repo_map.py [path] [--depth 3] [--max-lines 120]
"""
import argparse
import json
import os
import re
import subprocess
import sys

SKIP = {".git", "node_modules", "dist", "build", "out", "target", "__pycache__", ".venv", "venv",
        "env", ".next", ".nuxt", ".turbo", ".cache", "coverage", ".idea", ".vscode", ".agents",
        ".claude", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".gradle"}
PER_DIR = 25
VERIFY_KEYS = ("test", "lint", "build", "typecheck", "tsc", "check", "verify")
PLAIN_MANIFESTS = ("requirements.txt", "Cargo.toml", "go.mod", "pom.xml", "build.gradle",
                   "build.gradle.kts", "tsconfig.json", "justfile", "Taskfile.yml", "CMakeLists.txt")


def _is_link(path, entry=None):
    try:
        if entry is not None and entry.is_symlink():
            return True
        if os.path.islink(path):
            return True
        isjunction = getattr(os.path, "isjunction", None)
        if isjunction is not None:
            return isjunction(path)
        st = entry.stat(follow_symlinks=False) if entry is not None else os.lstat(path)
        return getattr(st, "st_reparse_tag", 0) in (0xA0000003, 0xA000000C)
    except OSError:
        return True


def _safe_is_dir(entry):
    try:
        return entry.is_dir(follow_symlinks=False) and not _is_link(entry.path, entry)
    except OSError:
        return False


def tree(root, depth, limit):
    out = []

    def walk(path, level):
        if len(out) >= limit:
            return
        try:
            with os.scandir(path) as it:
                entries = [(e, _safe_is_dir(e)) for e in it if e.name not in SKIP]
        except OSError:
            return
        entries.sort(key=lambda item: (not item[1], item[0].name.lower()))
        for e, is_dir in entries[:PER_DIR]:
            if len(out) >= limit:
                return
            out.append("  " * level + e.name + ("/" if is_dir else ""))
            if is_dir and level + 1 < depth:
                walk(e.path, level + 1)
        if len(entries) > PER_DIR and len(out) < limit:
            out.append("  " * level + "... +%d more" % (len(entries) - PER_DIR))

    walk(root, 0)
    if len(out) >= limit:
        out.append("... truncated (raise --max-lines)")
    return out


def plan_header(root):
    p = os.path.join(root, ".agents", "PLAN.md")
    if not os.path.isfile(p):
        return []
    found = []
    try:
        with open(p, encoding="utf-8-sig", errors="replace") as fh:
            for _, line in zip(range(10), fh):
                s = line.strip()
                if s.startswith(("Task:", "Status:")):
                    found.append(s)
    except OSError:
        return [".agents/PLAN.md: unreadable"]
    return found or [".agents/PLAN.md: present (no Task/Status header)"]


def git_status(root):
    try:
        r = subprocess.run(
            ["git", "-c", "core.quotepath=false", "status", "--short", "--branch"],
            cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15
        )
    except (OSError, subprocess.SubprocessError):
        return ["git not available"]
    if r.returncode != 0:
        return ["not a git repo"]
    lines = r.stdout.splitlines()
    return lines[:30] + (["... +%d more" % (len(lines) - 30)] if len(lines) > 30 else [])


def manifests(root):
    out = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = sorted(
            d for d in dirs
            if d not in SKIP and not _is_link(os.path.join(dirpath, d))
        )
        files.sort()
        rel = os.path.relpath(dirpath, root)
        if rel != "." and rel.count(os.sep) >= 2:
            dirs[:] = []
        pre = "" if rel == "." else rel.replace(os.sep, "/") + "/"
        for f in files:
            p = os.path.join(dirpath, f)
            try:
                if f == "package.json":
                    with open(p, encoding="utf-8-sig", errors="replace") as fh:
                        data = json.load(fh)
                    scripts = data.get("scripts") if isinstance(data, dict) else None
                    if not isinstance(scripts, dict):
                        out.append(pre + f + ": no verify scripts")
                    else:
                        keep = {
                            str(k): str(v)[:50]
                            for k, v in scripts.items()
                            if v is not None and any(w in str(k).lower() for w in VERIFY_KEYS)
                        }
                        summary = " | ".join("%s=%s" % (k, v) for k, v in keep.items())
                        out.append(pre + f + ": " + (summary or "no verify scripts"))
                elif f.lower() in ("makefile", "gnumakefile"):
                    with open(p, encoding="utf-8-sig", errors="replace") as fh:
                        txt = fh.read()
                    names = re.findall(r"^([A-Za-z0-9_.-]+):", txt, re.M)
                    keep = [n for n in names if any(w in n.lower() for w in VERIFY_KEYS)][:8]
                    out.append(pre + f + ": " + ("targets " + " ".join(keep) if keep else "no verify targets"))
                elif f == "pyproject.toml":
                    with open(p, encoding="utf-8-sig", errors="replace") as fh:
                        txt = fh.read()
                    req = re.search(r"""requires-python\s*=\s*["']([^"']+)["']""", txt)
                    tools = sorted(set(re.findall(r"^\[tool\.([A-Za-z0-9_-]+)", txt, re.M)))
                    out.append(pre + f + ": python " + (req.group(1) if req else "?") + "; tools " + (" ".join(tools) or "none"))
                elif f in PLAIN_MANIFESTS:
                    out.append(pre + f)
            except (OSError, ValueError, TypeError, AttributeError):
                out.append(pre + f + ": unreadable")
    return out[:20]


def main():
    ap = argparse.ArgumentParser(description="Compact repo map for planning.")
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--depth", type=int, default=3)
    ap.add_argument("--max-lines", type=int, default=120)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    root = os.path.abspath(a.path)
    print("== TREE (depth %d) ==" % a.depth)
    print("\n".join(tree(root, a.depth, a.max_lines)))
    plan = plan_header(root)
    if plan:
        print("== PLAN ==")
        print("\n".join(plan))
    print("== GIT ==")
    print("\n".join(git_status(root)))
    print("== MANIFESTS / VERIFY ==")
    print("\n".join(manifests(root)) or "none found")


if __name__ == "__main__":
    main()
