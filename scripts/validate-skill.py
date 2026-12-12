#!/usr/bin/env python3
"""Validate skills/ship-verified-code/SKILL.md against the Agent Skills spec.

Checks (agentskills.io/specification + writing-skills discovery guidance):
- file exists at skills/<name>/SKILL.md, directory name == frontmatter name
- frontmatter is valid `key: value` lines between --- fences
- name: lowercase letters/digits/hyphens only, 1-64 chars, no edge hyphens
- description: present, 1-1024 chars total frontmatter, <=500 chars preferred,
  starts with "Use when", third person (no "I " / "you " opener)
- body is non-empty and contains the four required sections this skill promises

Exit 0 = valid, 1 = errors printed. Stdlib only.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "ship-verified-code"
SKILL_MD = SKILL_DIR / "SKILL.md"

errors = []
warnings = []

if not SKILL_MD.is_file():
    print(f"FAIL: {SKILL_MD} not found")
    sys.exit(1)

text = SKILL_MD.read_text(encoding="utf-8")

if not text.startswith("---\n"):
    errors.append("file must start with YAML frontmatter fence '---'")
    fm_text = ""
else:
    end = text.find("\n---", 4)
    if end == -1:
        errors.append("frontmatter fence never closed")
        fm_text = ""
    else:
        fm_text = text[4:end]

fm = {}
for line in fm_text.splitlines():
    if ":" in line and not line.startswith((" ", "\t")):
        k, v = line.split(":", 1)
        fm[k.strip()] = v.strip()

# --- name ---
name = fm.get("name", "")
if not name:
    errors.append("frontmatter missing 'name'")
elif not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
    errors.append(f"name '{name}' must be lowercase letters/digits/hyphens, no edge/double hyphens")
elif len(name) > 64:
    errors.append(f"name too long: {len(name)} > 64")
if SKILL_DIR.name != name:
    errors.append(f"directory '{SKILL_DIR.name}' != frontmatter name '{name}'")

# --- description ---
desc = fm.get("description", "")
if not desc:
    errors.append("frontmatter missing 'description'")
else:
    if not desc.startswith("Use when"):
        errors.append("description must start with 'Use when' (triggering conditions only)")
    if len(desc) > 500:
        warnings.append(f"description is {len(desc)} chars; <=500 recommended for discovery")
    if re.search(r"\b(I|you|we)\b", desc.split(",")[0]):
        warnings.append("description opening may not be third person")
total_fm = len(fm_text)
if total_fm > 1024:
    errors.append(f"frontmatter {total_fm} chars > 1024 max")

# --- body sanity ---
body = text[text.find("\n---", 4) + 4:] if "\n---" in text else ""
for section in ("## The Loop", "## Required Report Contract", "## Rationalizations", "## Red Flags"):
    if section not in body:
        errors.append(f"missing required section: {section}")
if "?>" in body:
    errors.append("found stray '?>' placeholder typo in body template")
words = len(body.split())
print(f"skill: {name} | description: {len(desc)} chars | frontmatter: {total_fm} chars | body: {words} words")
for w in warnings:
    print(f"WARN: {w}")
if errors:
    for e in errors:
        print(f"FAIL: {e}")
    sys.exit(1)
print("OK: SKILL.md is valid")
