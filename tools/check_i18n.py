#!/usr/bin/env python3
"""Checks tools/i18n/<lang>.json against en.json: same keys, same list lengths, placeholders kept.

Usage: python3 tools/check_i18n.py [<lang> ...]   (default: every file in tools/i18n)
"""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent / "i18n"
PLACEHOLDER = re.compile(r"\{[a-z]+\}")
KEEP = ("DeviceCard", "iPhone")


def walk(master, other, path, problems):
    if isinstance(master, dict):
        if not isinstance(other, dict):
            problems.append(f"{path}: expected an object")
            return
        if set(master) != set(other):
            problems.append(f"{path or 'root'}: keys differ: {sorted(set(master) ^ set(other))}")
        for key in master:
            if key in other:
                walk(master[key], other[key], f"{path}.{key}" if path else key, problems)
    elif isinstance(master, list):
        if not isinstance(other, list) or len(other) != len(master):
            problems.append(f"{path}: expected a list of {len(master)}")
            return
        for i, (m, o) in enumerate(zip(master, other)):
            walk(m, o, f"{path}[{i}]", problems)
    else:
        if not isinstance(other, str) or not other.strip():
            problems.append(f"{path}: missing text")
            return
        if sorted(PLACEHOLDER.findall(master)) != sorted(PLACEHOLDER.findall(other)):
            problems.append(f"{path}: placeholders {PLACEHOLDER.findall(master)} must be kept exactly")
        for word in KEEP:
            if word in master and word not in other and not path.startswith("meta"):
                problems.append(f"{path}: keep {word!r} untranslated")


def check(lang):
    problems = []
    master = json.loads((HERE / "en.json").read_text())
    other = json.loads((HERE / f"{lang}.json").read_text())
    walk(master, other, "", problems)
    meta = other.get("meta", {})
    if meta.get("dir") not in ("ltr", "rtl"):
        problems.append("meta.dir: ltr or rtl")
    if lang == "ar" and meta.get("dir") != "rtl":
        problems.append("meta.dir: Arabic is rtl")
    return problems


langs = sys.argv[1:] or sorted(p.stem for p in HERE.glob("*.json") if p.stem != "en")
ok = True
for lang in langs:
    issues = check(lang)
    print(f"{lang}: {'OK' if not issues else str(len(issues)) + ' problem(s)'}")
    for issue in issues:
        print("  -", issue)
    ok = ok and not issues
sys.exit(0 if ok else 1)
