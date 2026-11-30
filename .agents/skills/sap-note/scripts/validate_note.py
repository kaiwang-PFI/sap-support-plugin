#!/usr/bin/env python3
"""Check a saved SAP note.md against the sap-note "note.md format" rules.

Usage: validate_note.py <note.md> [<note.md> ...]
Prints "OK <path>" or one "ERROR ..." / "WARN ..." line per problem.
Exit code 1 when any file has an ERROR. Standard library only.
"""
import pathlib
import re
import sys

BASE_KEYS = ["number", "title", "type", "version", "released", "category",
             "component", "priority", "url", "fetched", "pdf"]
SECURITY_KEYS = ["cvss", "cve", "first_released", "patch_day"]
REQUIRED = ["number", "title", "type", "version", "released", "url", "pdf"]
TYPES = {"SAP Note", "SAP Knowledge Base Article", "SAP Security Note"}
DATE_KEYS = {"released", "fetched", "first_released"}
SUMMARY_LABELS = ["問題", "原因", "解法", "適用", "相關 note"]
SECURITY_LABELS = ["CVSS", "CVE", "修正點"]
SAP_HEADINGS = {"Symptom", "Other Terms", "Reason and Prerequisites", "Solution",
                "Environment", "Reproducing the Issue", "Cause", "Resolution",
                "See Also", "Keywords"}
TAIL_HEADINGS = ["Validity", "Support Packages & Patches", "Correction Instructions",
                 "Manual Activities", "References", "Attachments"]
# CJK ideographs, CJK punctuation, fullwidth forms, bopomofo.
CJK = re.compile(r"[　-〿㄀-ㄯ㐀-䶿一-鿿豈-﫿＀-￯]")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def check(path):
    errors, warns = [], []
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    lines = text.split("\n")

    # --- front matter ---
    if not lines or lines[0].strip() != "---":
        return ["front matter: file must start with '---'"], warns
    try:
        end = lines.index("---", 1)
    except ValueError:
        return ["front matter: closing '---' not found"], warns
    fm_keys, fm = [], {}
    for n, line in enumerate(lines[1:end], start=2):
        m = re.match(r"^([A-Za-z_]+):\s?(.*)$", line)
        if not m:
            errors.append(f"line {n}: front matter line is not 'key: value'")
            continue
        key, val = m.group(1), m.group(2).strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        fm_keys.append(key)
        fm[key] = val
    is_security = fm.get("type") == "SAP Security Note"
    expected = BASE_KEYS[:8] + (SECURITY_KEYS if is_security else []) + BASE_KEYS[8:]
    if fm_keys != expected:
        missing = [k for k in expected if k not in fm_keys]
        extra = [k for k in fm_keys if k not in expected]
        detail = []
        if missing:
            detail.append("missing " + ", ".join(missing))
        if extra:
            detail.append("unexpected " + ", ".join(extra))
        if not detail:
            detail.append("wrong order")
        errors.append("front matter keys: " + "; ".join(detail) +
                      f" (expected: {', '.join(expected)})")
    for k in REQUIRED:
        if k in fm and not fm[k]:
            errors.append(f"front matter: '{k}' is empty")
    if fm.get("type") and fm["type"] not in TYPES:
        errors.append(f"front matter: type '{fm['type']}' not in {sorted(TYPES)}")
    for k in DATE_KEYS:
        if fm.get(k) and not DATE.match(fm[k]):
            errors.append(f"front matter: {k} '{fm[k]}' is not YYYY-MM-DD")
    pd = fm.get("patch_day")
    if pd and pd != "out-of-band" and not DATE.match(pd):
        errors.append(f"front matter: patch_day '{pd}' is not YYYY-MM-DD or out-of-band")
    if fm.get("pdf") and fm["pdf"] not in ("note.pdf", "not saved"):
        errors.append(f"front matter: pdf '{fm['pdf']}' must be 'note.pdf' or 'not saved'")
    number = fm.get("number", "")
    if number and not re.fullmatch(r"[1-9]\d*", number):
        errors.append(f"front matter: number '{number}' must be digits without leading zeros")
    if number and path.parent.name != number:
        errors.append(f"front matter: number {number} does not match folder '{path.parent.name}'")
    if fm.get("pdf") == "note.pdf" and not (path.parent / "note.pdf").exists():
        errors.append("front matter: pdf is 'note.pdf' but note.pdf is not in the folder")
    for n, line in enumerate(lines[1:end], start=2):
        if CJK.search(line):
            errors.append(f"line {n}: Chinese text in front matter")

    # --- body ---
    body = [(n, l) for n, l in enumerate(lines[end + 1:], start=end + 2)]
    h1 = [(n, l) for n, l in body if l.startswith("# ")]
    if not h1:
        errors.append("body: missing '# <number> - <title>' heading")
    elif number and not h1[0][1].startswith(f"# {number} - "):
        errors.append(f"line {h1[0][0]}: H1 must start with '# {number} - '")
    h2 = [(n, l[3:].strip()) for n, l in body if l.startswith("## ")]
    if not h2 or h2[0][1] != "繁中摘要":
        errors.append("body: first '##' section must be '## 繁中摘要'")
        summary_end = h2[0][0] if h2 else len(lines) + 1
        summary = []
    else:
        summary_end = h2[1][0] if len(h2) > 1 else len(lines) + 1
        summary = [l for n, l in body if h2[0][0] < n < summary_end]
        labels = SUMMARY_LABELS + (SECURITY_LABELS if is_security else [])
        bullets = [l for l in summary if l.startswith("- ")]
        got = [re.split(r"[：:]", b[2:], maxsplit=1)[0].strip() for b in bullets]
        if got != labels:
            errors.append("繁中摘要: bullet labels must be exactly " +
                          " / ".join(labels) + f" (found: {' / '.join(got) or 'none'})")

    # every line outside 繁中摘要 (after the H1) must be free of Chinese text
    for n, line in body:
        in_summary = h2 and h2[0][1] == "繁中摘要" and h2[0][0] <= n < summary_end
        if not in_summary and CJK.search(line):
            errors.append(f"line {n}: Chinese text outside 繁中摘要: {line.strip()[:60]}")

    # section names and tail order
    tail_seen = []
    for n, name in h2[1:]:
        if name in TAIL_HEADINGS:
            tail_seen.append((n, name))
        elif name == "繁中摘要":
            errors.append(f"line {n}: '## 繁中摘要' appears more than once")
        elif tail_seen:
            errors.append(f"line {n}: SAP section '## {name}' must come before the tail sections")
        elif name not in SAP_HEADINGS:
            warns.append(f"line {n}: '## {name}' is not a known SAP heading; "
                         "fine only if the SAP page uses exactly this heading")
    order = [TAIL_HEADINGS.index(name) for _, name in tail_seen]
    if order != sorted(order) or len(order) != len(set(order)):
        errors.append("tail sections must appear once each in this order: " +
                      ", ".join(TAIL_HEADINGS))
    return errors, warns


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip())
        return 2
    failed = False
    for arg in argv[1:]:
        path = pathlib.Path(arg).expanduser()
        if not path.is_file():
            print(f"ERROR {arg}: file not found")
            failed = True
            continue
        errors, warns = check(path)
        for w in warns:
            print(f"WARN  {path}: {w}")
        for e in errors:
            print(f"ERROR {path}: {e}")
        if errors:
            failed = True
        else:
            print(f"OK    {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
