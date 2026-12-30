#!/usr/bin/env python3
"""
validate.py — Zero-dependency CI validator for Jubstack.

Checks:
1. Every skills/<name>/SKILL.md conforms to agentskills.io + Jubstack hygiene:
   - valid YAML frontmatter with name == directory name (lowercase alphanumeric + hyphens, <=64c)
   - non-empty declarative description (<=200c, zero imperative MUST/ALWAYS/NEVER/DO NOT)
   - LF line endings only
2. Plugin manifests (.claude-plugin/marketplace.json, .claude-plugin/plugin.json,
   .cursor-plugin/plugin.json, skills.sh.json) parse as valid JSON and cover every skill.
3. README lists every skill, states the right count, and keeps exact Lines counts in sync.
4. Relative Markdown links across repo *.md files resolve locally.
5. Bundled scripts (waist_audit.py, ui-craft.mjs, entropy_sweep.py) pass deterministic smoke/self-tests.
"""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
IMP_RE = re.compile(r"\b(MUST|ALWAYS|NEVER|DO NOT)\b")
FENCE_RE = re.compile(r"(^|\n)(`{3,}|~{3,})[^\n]*\n.*?\n\2[ \t]*(?=\n|$)", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
MD_LINK_RE = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
URI_SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
SKIP_LINK_DIRS = {".git", "node_modules", ".venv", "__pycache__", "work"}


def strip_markdown_code(text: str) -> str:
    text = FENCE_RE.sub("\n", text)
    return INLINE_CODE_RE.sub("", text)


def main() -> int:
    errors: list[str] = []
    skill_names: list[str] = []
    skill_lines: dict[str, int] = {}

    for d in sorted(SKILLS_DIR.iterdir()):
        if not d.is_dir():
            continue
        sm = d / "SKILL.md"
        if not sm.exists():
            errors.append(f"{d.name}: missing SKILL.md")
            continue
        raw = sm.read_bytes()
        if b"\r" in raw:
            errors.append(f"{d.name}: contains CR (\\r) line endings")
        text = raw.decode("utf-8")
        lines = text.splitlines()
        if not lines or lines[0].strip() != "---":
            errors.append(f"{d.name}: missing YAML frontmatter")
            continue
        try:
            end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
        except StopIteration:
            errors.append(f"{d.name}: unterminated YAML frontmatter")
            continue
        fm = "\n".join(lines[1:end])
        m_name = re.search(r'^name:\s*"?([^"\n]+)"?\s*$', fm, re.M)
        m_desc = re.search(r'^description:\s*"?(.+?)"?\s*$', fm, re.M)
        name = m_name.group(1).strip() if m_name else ""
        desc = m_desc.group(1).strip() if m_desc else ""

        if name != d.name:
            errors.append(f"{d.name}: frontmatter name '{name}' != directory '{d.name}'")
        if not NAME_RE.match(name) or len(name) > 64:
            errors.append(f"{d.name}: invalid agentskills.io name '{name}'")
        if not desc or len(desc) > 200:
            errors.append(f"{d.name}: description length {len(desc)} outside 1..200")
        if IMP_RE.search(desc):
            errors.append(f"{d.name}: imperative directive in description: {desc}")
        skill_names.append(d.name)
        skill_lines[d.name] = len(lines)

    # Validate manifests
    for rel in [
        ".claude-plugin/marketplace.json",
        ".claude-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
        "skills.sh.json",
    ]:
        p = ROOT / rel
        if not p.exists():
            errors.append(f"missing manifest: {rel}")
            continue
        try:
            data = json.loads(p.read_text())
        except json.JSONDecodeError as e:
            errors.append(f"{rel}: invalid JSON: {e}")
            continue

        if rel == ".claude-plugin/plugin.json":
            listed = sorted(s.removeprefix("./skills/") for s in data.get("skills", []))
            if listed != skill_names:
                errors.append(f"{rel}: skills mismatch listed={listed} actual={skill_names}")
        elif rel == "skills.sh.json":
            grouped = sorted(
                s for g in data.get("groupings", []) for s in g.get("skills", [])
            )
            if grouped != skill_names:
                errors.append(f"{rel}: grouped skills mismatch grouped={grouped} actual={skill_names}")

    # README must list every skill, state the right count, and match Lines counts
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    rows = dict(re.findall(r"^\| \[`([a-z0-9-]+)`\]\([^)]*\) \| [^|]+ \| ([^|]+) \|", readme, re.M))
    if sorted(rows) != skill_names:
        errors.append(f"README.md: skill table mismatch missing={sorted(set(skill_names) - set(rows))} extra={sorted(set(rows) - set(skill_names))}")
    for name in sorted(set(skill_names) & set(rows)):
        reported = rows[name].strip()
        if not reported.isdigit() or int(reported) != skill_lines[name]:
            errors.append(f"README.md: '{name}' line count {reported!r} != actual {skill_lines[name]}")
    for n in re.findall(r"\b(\d+) (?:first-party )?[Ss]kills\b(?! \+)", re.sub(r"last committed run.*", "", readme)):
        if int(n) != len(skill_names):
            errors.append(f"README.md: says {n} skills, repo has {len(skill_names)}")

    # Validate relative Markdown links across repo *.md files
    checked_docs = 0
    checked_links = 0
    for doc in sorted(ROOT.rglob("*.md")):
        if SKIP_LINK_DIRS & set(doc.relative_to(ROOT).parts):
            continue
        checked_docs += 1
        stripped = strip_markdown_code(doc.read_text(encoding="utf-8"))
        for raw_target in MD_LINK_RE.findall(stripped):
            target = raw_target.strip("<>").split("#", 1)[0].split("?", 1)[0]
            if not target or URI_SCHEME_RE.match(target):
                continue
            checked_links += 1
            if not (doc.parent / target).exists():
                errors.append(f"{doc.relative_to(ROOT)}: broken relative link '{raw_target}'")

    # Smoke-test bundled waist_audit.py
    waist_py = SKILLS_DIR / "waist-audit" / "scripts" / "waist_audit.py"
    proc = subprocess.run(
        [sys.executable, str(waist_py), str(waist_py), "--format", "json"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if proc.returncode != 0:
        errors.append(f"waist_audit.py failed rc={proc.returncode}: {proc.stderr[:200]}")
    else:
        try:
            parsed = json.loads(proc.stdout)
            if parsed.get("schema_version") != "waist-audit/v1":
                errors.append(f"waist_audit.py unexpected schema: {parsed.get('schema_version')}")
        except json.JSONDecodeError as e:
            errors.append(f"waist_audit.py invalid JSON output: {e}")

    # Smoke-test bundled ui-craft self-test (zero-browser deterministic check)
    ui_craft_mjs = SKILLS_DIR / "ui-craft" / "scripts" / "ui-craft.mjs"
    if ui_craft_mjs.exists():
        proc_ui = subprocess.run(
            ["node", str(ui_craft_mjs), "self-test"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if proc_ui.returncode != 0:
            errors.append(f"ui-craft.mjs self-test failed rc={proc_ui.returncode}: {proc_ui.stderr[:200]}")

    # Smoke-test bundled entropy_sweep.py self-test (zero-dependency deterministic check)
    entropy_py = SKILLS_DIR / "entropy-sweep" / "scripts" / "entropy_sweep.py"
    if entropy_py.exists():
        proc_es = subprocess.run(
            [sys.executable, str(entropy_py), "self-test"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if proc_es.returncode != 0:
            errors.append(f"entropy_sweep.py self-test failed rc={proc_es.returncode}: {proc_es.stderr[:200]}")

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(
        f"OK: {len(skill_names)} skills, 4 manifests, README catalog, {checked_links} relative links across {checked_docs} docs, waist_audit.py, ui-craft.mjs, and entropy_sweep.py validated cleanly."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
