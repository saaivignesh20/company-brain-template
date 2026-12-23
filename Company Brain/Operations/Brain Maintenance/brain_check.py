#!/usr/bin/env python3
"""Mechanical rubric checks for the company brain.

Read only: the script never changes a file. It checks the parts of the rubric in
BRAIN.md section 6 that a machine can check (B2, B4, B5, B7, B9, B10, B11, B12) and
prints the findings grouped by rubric code. B1, B3, B6 and B8 need a reader.

Run from anywhere (Python 3.9+, standard library only):
    python3 "Operations/Brain Maintenance/brain_check.py"            # whole brain
    python3 ".../brain_check.py" --scope "People & HR"               # one top-level folder
    python3 ".../brain_check.py" --scope root                        # COMPANY.md, SYSTEMS.md, BRAIN.md
    python3 ".../brain_check.py" --json                              # machine output
Exit code: 0 when there is no FAIL finding, 1 otherwise. WARN never fails.

What counts as what (BRAIN.md section 6 has the rubric itself):
- Operating layer = COMPANY.md, SYSTEMS.md, BRAIN.md and each top-level README.md.
  Paths there, including ~/ paths on the owner's Mac, must resolve.
- Other .md files: brain paths (starting with a top-level folder) and relative
  markdown links must resolve. ~/ paths are not checked there, because reports
  often name paths on other machines.
- Update logs are history: paths in "## Update log" sections are never checked.
- Archive/ is history: no path checks there; secrets are still checked.
- Google Docs, Sheets and Slides are only links on disk: they get a WARN.
"""

import argparse
import datetime as dt
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote

TODAY = dt.date.today()  # the owner's local date

ROOT = Path(__file__).resolve().parents[2]
HOME = Path.home()
DEPARTMENTS = [
    "Legal & Corporate", "Finance & Tax", "People & HR", "Fundraising & Investor Relations",
    "Product & Design", "Engineering & Research", "Sales & Marketing", "Operations",
]
TOP_LEVEL = set(DEPARTMENTS) | {"Archive", "_Owner Review"}
ROOT_FILES = {"COMPANY.md", "SYSTEMS.md", "BRAIN.md"}
ROOT_OTHER = {"CLAUDE.md", "SETUP.md", ".claude", ".git", ".gitignore", ".gitattributes"}
GOOGLE_LINKS = (".gdoc", ".gsheet", ".gslides", ".gform", ".gdraw")
REQUIRED_SECTIONS = ["## Scope", "## Current state", "## Procedures", "## Folder map", "## Open items", "## Update log"]
JUNK_NAMES = {"Thumbs.db", "desktop.ini", "__pycache__", "node_modules"}
JUNK_PREFIXES = ("~$", ".~lock")
STALE_WARN_DAYS = 30
STALE_FAIL_DAYS = 90
TEXT_EXT = {".md", ".csv", ".txt", ".json", ".yaml", ".yml", ".tex"}

DATE_RE = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b")
LAST_VERIFIED_RE = re.compile(r"Last verified:\s*(20\d\d-\d\d-\d\d)")
LOG_HEADING_RE = re.compile(r"^## (?:\d+\.\s*)?Update log\s*$")
LOG_ROW_RE = re.compile(r"^\|(20\d\d-\d\d-\d\d)\|")
BACKTICK_RE = re.compile(r"`([^`\n]{2,300})`")
MDLINK_RE = re.compile(r"\]\(([^)\n]+)\)")
OPEN_ITEM_REF_RE = re.compile(
    r"`((?:%s)/README\.md)`[^|`]{0,40}?open items? ((?:\d+)(?:(?:, | and |,? and )\d+)*)" % "|".join(re.escape(d) for d in DEPARTMENTS))
INFERENCE_WORDS = re.compile(r"\b(probably|likely|appears to|seems to|presumably|we assume|I assume)\b", re.I)
EIN_HOME = "Legal & Corporate/Company Fact Sheet.md"
SECRET_PATTERNS = [
    ("SSN pattern", re.compile(r"(?<![\d-])\d{3}-\d{2}-\d{4}(?![\d-])")),
    ("EIN pattern", re.compile(r"(?<![\d-])\d{2}-\d{7}(?![\d-])")),
    ("API key", re.compile(r"\b(sk-[A-Za-z0-9_-]{20,}|sk_live_[A-Za-z0-9]{10,}|rk_live_[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|xox[abpr]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,})\b")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("access token", re.compile(r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.")),
    ("password value", re.compile(r"(?i)\b(password|passwd|pwd)\b(?:\s*[:=]\s*[\"']?(?!1password)[^\s\"'`|,;]{6,}|\s+is\s+[\"']?(?!1password)(?=\S*\d)[^\s\"'`|,;]{6,})")),
    ("signing link", re.compile(r"(?i)https?://[^\s|)]*(?:adobesign|docuseal|docusign|dropboxsign|echosign|hellosign|pandadoc|signnow|sign\.)[^\s|)]*/[A-Za-z0-9_-]{8,}")),
    ("bank number", re.compile(r"(?i)\b(routing|account|acc(?:ount)?[ _]?no|acct|aba)\b[^\n|]{0,25}?(?<![\d•*x])\d{8,17}(?!\d)")),
]
# Identifier words that make a long number an id rather than a bank number.
ID_CONTEXT = re.compile(r"(?i)\b(aws|id|ids|expense|document|record|object|app|tenant|subscription|project|org|organization|invoice|matter|policy|file number|licence|license|business id|submission|template|request|order|case|ticket|txn|transaction)\b")


class Findings:
    def __init__(self):
        self.items = []

    def add(self, code, level, file, line, msg):
        self.items.append({"code": code, "level": level, "file": file, "line": line, "msg": msg})

    def fail_count(self):
        return sum(1 for i in self.items if i["level"] == "FAIL")


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


def read(p: Path):
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def walk(scope_dirs):
    for base in scope_dirs:
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d != ".git"]
            for fn in filenames:
                yield Path(dirpath) / fn
            for d in dirnames:
                yield Path(dirpath) / d


def parse_date(s):
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        return None


def section(lines, heading_re):
    """Return (index of heading, body lines) of the first '## ' section whose heading matches."""
    for i, l in enumerate(lines):
        if heading_re.match(l.strip()):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("## "):
                j += 1
            return i, lines[i + 1:j]
    return None, []


def log_line_numbers(lines):
    """1-based line numbers that sit inside an update-log section (history)."""
    out, inside = set(), False
    for n, l in enumerate(lines, 1):
        if l.startswith("## "):
            inside = bool(LOG_HEADING_RE.match(l.strip()))
        elif inside:
            out.add(n)
    return out


def exists_loose(p: Path) -> bool:
    """A path exists, or names a document that exists in several formats (name.md, name.pdf...)."""
    try:
        if p.exists():
            return True
        parent = p.parent
        return parent.is_dir() and any(c.name.startswith(p.name + ".") for c in parent.iterdir())
    except OSError:
        return False


def resolve(raw, md_file: Path, operating: bool, is_link: bool):
    """Return (status, shown) where status in ok|missing|skip|deptrel."""
    s = raw.strip().strip(".,;:")
    if is_link:
        s = unquote(s.split(" ")[0].split("#")[0])
    if not s or s.startswith(("/", "http", "mailto:", "#", "data:")) or "://" in s or len(s) > 250:
        return "skip", s
    if any(x in s for x in ("…", "...", "<", ">", "*", "{", "}", "YYYY", "MM-DD", "$", "\\n", "|")):
        return "skip", s
    if s.startswith("~/"):
        if not operating:
            return "skip", s
        return ("ok" if exists_loose(HOME / s[2:]) else "missing"), s
    first = s.split("/")[0]
    if is_link and (s.startswith("../") or "/" in s or s.endswith((".md", ".pdf", ".docx", ".xlsx", ".csv"))):
        if exists_loose((md_file.parent / s).resolve()):
            return "ok", s
        if first not in TOP_LEVEL:
            return "missing", s
    if s in ROOT_FILES or first in TOP_LEVEL:
        return ("ok" if exists_loose(ROOT / s) else "missing"), s
    top = rel(md_file).split("/")[0]
    if "/" in s and top in TOP_LEVEL and first and (ROOT / top / first).exists():
        return ("deptrel" if exists_loose(ROOT / top / s) else "missing"), s
    return "skip", s


def check_paths(f: Path, lines, F: Findings, operating: bool):
    r = rel(f)
    if r.startswith("Archive/"):
        return  # history
    history = log_line_numbers(lines)
    for n, line in enumerate(lines, 1):
        if n in history:
            continue
        cands = [(m.group(1), False) for m in BACKTICK_RE.finditer(line)] + [(m.group(1), True) for m in MDLINK_RE.finditer(line)]
        for raw, is_link in cands:
            st, shown = resolve(raw, f, operating, is_link)
            if st == "missing":
                if re.search(r"(?i)not on this Mac|no longer exists|missing on purpose|was deleted|not on file", line):
                    continue  # the text itself says the path is gone
                F.add("B2", "FAIL", r, n, f"path does not exist: {shown}")
            elif st == "deptrel":
                F.add("B2", "WARN", r, n, f"department-relative path (write it from the brain root): {shown}")


def check_secrets(f: Path, lines, F: Findings):
    r = rel(f)
    seen = defaultdict(int)
    first = {}
    for n, line in enumerate(lines, 1):
        for name, rx in SECRET_PATTERNS:
            m = rx.search(line)
            if not m:
                continue
            if name == "EIN pattern" and r == EIN_HOME:
                continue
            if name == "bank number" and ID_CONTEXT.search(line[max(0, m.start() - 80):m.end()]):
                continue
            seen[name] += 1
            first.setdefault(name, (n, m.group(0)[:24]))
    for name, count in seen.items():
        n, sample = first[name]
        more = f" (and {count - 1} more lines)" if count > 1 else ""
        F.add("B5", "FAIL", r, n, f"possible {name}: {sample}…{more}")


def check_header_and_log(f: Path, lines, F: Findings, is_department: bool):
    r = rel(f)
    head = "\n".join(lines[:5])
    m = LAST_VERIFIED_RE.search(head)
    lv = parse_date(m.group(1)) if m else None
    if not lv:
        F.add("B7", "FAIL", r, 1, "no 'Last verified: YYYY-MM-DD' in the first 5 lines")
    else:
        ahead = (lv - TODAY).days
        if ahead > 1:
            F.add("B7", "FAIL", r, 1, f"Last verified {lv} is in the future")
        elif ahead == 1:
            F.add("B7", "WARN", r, 1, f"Last verified {lv} is tomorrow: dates are the owner's local date")
        else:
            age = (TODAY - lv).days
            if age > STALE_FAIL_DAYS:
                F.add("B7", "FAIL", r, 1, f"Last verified {lv} is {age} days old")
            elif age > STALE_WARN_DAYS:
                F.add("B7", "WARN", r, 1, f"Last verified {lv} is {age} days old")
    if is_department:
        if not re.search(r"Agent: `brain-[a-z]+`", head):
            F.add("B11", "FAIL", r, 1, "header lacks 'Agent: `brain-…`'")
        for sec in REQUIRED_SECTIONS:
            if sec not in [l.strip() for l in lines]:
                F.add("B11", "FAIL", r, 1, f"missing section '{sec}'")
    i0, log = section(lines, LOG_HEADING_RE)
    if i0 is None:
        if r not in ("SYSTEMS.md", "BRAIN.md"):  # their changes are logged in Operations/README.md
            F.add("B4", "FAIL", r, 1, "no update-log section")
        return
    prev = last = None
    for k, l in enumerate(log, i0 + 2):
        mm = LOG_ROW_RE.match(l)
        if not mm:
            continue
        d = parse_date(mm.group(1))
        if d is None:
            F.add("B4", "FAIL", r, k, f"bad date {mm.group(1)}")
            continue
        ahead = (d - TODAY).days
        if ahead > 1:
            F.add("B4", "FAIL", r, k, f"log date {d} is in the future")
        elif ahead == 1:
            F.add("B4", "WARN", r, k, f"log date {d} is tomorrow: write the owner's local date")
        if prev and d < prev:
            F.add("B4", "WARN", r, k, f"log row {d} is out of order (after {prev})")
        prev = d
        last = d if last is None or d > last else last
    if last and lv and last > lv:
        F.add("B7", "WARN", r, 1, f"newest log row {last} is after Last verified {lv}")


def open_item_numbers(text):
    _, body = section(text.splitlines(), re.compile(r"^## (?:\d+\.\s*)?Open items\s*$"))
    nums = set()
    for l in body:
        m = re.match(r"^(\d+)\.\s", l) or re.match(r"^\|(\d+)\|", l)
        if m:
            nums.add(int(m.group(1)))
    return nums


def check_open_item_refs(f: Path, lines, F: Findings, cache):
    r = rel(f)
    history = log_line_numbers(lines)
    for n, line in enumerate(lines, 1):
        if n in history:
            continue
        for m in OPEN_ITEM_REF_RE.finditer(line):
            target = m.group(1)
            if target not in cache:
                t = read(ROOT / target)
                cache[target] = open_item_numbers(t) if t else set()
            for num in map(int, re.findall(r"\d+", m.group(2))):
                if num not in cache[target]:
                    F.add("B2", "FAIL", r, n, f"points to {target} open item {num}, which does not exist")


def check_folder_map(dept: str, text: str, F: Findings):
    r = f"{dept}/README.md"
    mentioned = set()
    for m in re.finditer(r"`(%s/[^`]+)`" % re.escape(dept), text):
        parts = m.group(1).rstrip("/").split("/")
        for k in range(2, len(parts) + 1):
            mentioned.add("/".join(parts[:k]))
    for child in sorted((ROOT / dept).iterdir()):
        if not child.is_dir() or child.name in JUNK_NAMES or child.name.startswith("."):
            continue
        if f"{dept}/{child.name}" not in mentioned:
            F.add("B10", "FAIL", r, 0, f"folder missing from the folder map: {dept}/{child.name}/")


def check_inference(f: Path, lines, F: Findings):
    r = rel(f)
    history = log_line_numbers(lines)
    for n, line in enumerate(lines, 1):
        if n in history:
            continue
        m = INFERENCE_WORDS.search(line)
        if m and "[INFERENCE" not in line and not line.lstrip().startswith(("#", ">")):
            F.add("B9", "WARN", r, n, f"guess word without [INFERENCE]: {m.group(0)}")


def check_systems(F: Findings):
    t = read(ROOT / "SYSTEMS.md")
    if not t:
        F.add("B12", "FAIL", "SYSTEMS.md", 0, "missing or unreadable")
        return
    header = None
    for n, line in enumerate(t.splitlines(), 1):
        if line.startswith("|System|"):
            header = [c.strip() for c in line.strip("|").split("|")]
            continue
        if not header:
            continue
        if not line.startswith("|"):
            header = None
            continue
        if line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != len(header):
            F.add("B12", "FAIL", "SYSTEMS.md", n, f"row has {len(cells)} cells, header has {len(header)}: {cells[0][:40]}")
            continue
        ver = cells[header.index("Verified")]
        name = cells[0][:50]
        dates = [d for d in (parse_date("-".join(x)) for x in DATE_RE.findall(ver)) if d]
        if re.search(r"(?i)signed out|not verified", ver):
            F.add("B7", "WARN", "SYSTEMS.md", n, f"{name}: Verified says '{ver[:60]}'")
        if not dates:
            F.add("B7", "WARN", "SYSTEMS.md", n, f"{name}: Verified has no date")
            continue
        newest = max(dates)
        if (newest - TODAY).days > 1:
            F.add("B7", "FAIL", "SYSTEMS.md", n, f"{name}: Verified date {newest} is in the future")
        elif (TODAY - newest).days > STALE_FAIL_DAYS:
            F.add("B7", "FAIL", "SYSTEMS.md", n, f"{name}: Verified {newest} is {(TODAY - newest).days} days old")
        elif (TODAY - newest).days > STALE_WARN_DAYS:
            F.add("B7", "WARN", "SYSTEMS.md", n, f"{name}: Verified {newest} is {(TODAY - newest).days} days old")


def check_layout(F: Findings, scope_dirs, whole):
    if whole:
        for item in ROOT.iterdir():
            if item.name in ROOT_FILES or item.name in ROOT_OTHER or item.name in TOP_LEVEL or item.name == ".DS_Store":
                continue
            F.add("B10", "FAIL", item.name, 0, "loose item at the brain root (only COMPANY.md, SYSTEMS.md, BRAIN.md and the top-level folders belong there)")
        for d in DEPARTMENTS:
            if not (ROOT / d / "README.md").exists():
                F.add("B11", "FAIL", d, 0, "department has no README.md")
        if (ROOT / "SETUP.md").exists():
            F.add("B11", "WARN", "SETUP.md", 0, "the setup is not finished")
    for p in walk(scope_dirs):
        name = p.name
        if name == ".DS_Store":
            continue  # macOS writes these itself; harmless, not reported
        if name.lower().endswith(GOOGLE_LINKS):
            F.add("B12", "WARN", rel(p), 0, "Google file: only a link here, agents cannot read it. Save a .docx, .xlsx, .pdf or .md copy")
            continue
        if name in JUNK_NAMES or name.startswith(JUNK_PREFIXES) or name.endswith((".tmp", ".pyc")):
            if p.is_file() and p.parent.name in JUNK_NAMES:
                continue  # report the folder once, not every file in it
            F.add("B10", "FAIL", rel(p), 0, "junk file or folder (cache, lock file or build output)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scope", help="one top-level folder (e.g. 'People & HR'), or 'root' for the root files only")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-warn", action="store_true", help="print FAIL findings only")
    a = ap.parse_args()

    F = Findings()
    whole = a.scope is None
    if a.scope == "root":
        scope_dirs, root_files = [], [ROOT / n for n in sorted(ROOT_FILES) if (ROOT / n).exists()]
    elif a.scope:
        if a.scope not in TOP_LEVEL:
            sys.exit(f"unknown scope {a.scope!r}; use one of: root, {', '.join(sorted(TOP_LEVEL))}")
        scope_dirs, root_files = [ROOT / a.scope], []
    else:
        scope_dirs = [ROOT / d for d in sorted(TOP_LEVEL) if (ROOT / d).exists()]
        root_files = [ROOT / n for n in sorted(ROOT_FILES) if (ROOT / n).exists()]

    cache = {}
    for f in root_files + [p for p in walk(scope_dirs) if p.is_file()]:
        if f.suffix.lower() not in TEXT_EXT:
            continue
        t = read(f)
        if t is None:
            F.add("B12", "FAIL", rel(f), 0, "file could not be read (is Google Drive running and the folder available offline?)")
            continue
        lines = t.splitlines()
        check_secrets(f, lines, F)
        if f.suffix.lower() != ".md":
            continue
        r = rel(f)
        top = r.split("/")[0]
        is_top_readme = f.name == "README.md" and f.parent.parent == ROOT
        operating = is_top_readme or r in ROOT_FILES
        check_paths(f, lines, F, operating)
        for n, line in enumerate(lines, 1):
            if "{{" in line and not r.startswith("Archive/"):
                F.add("B11", "FAIL", r, n, "placeholder not filled in: " + line[line.index("{{"):][:20])
                break
        if operating:
            check_open_item_refs(f, lines, F, cache)
            check_inference(f, lines, F)
            check_header_and_log(f, lines, F, is_department=is_top_readme and top in DEPARTMENTS)
            if is_top_readme and top in DEPARTMENTS:
                check_folder_map(top, t, F)
    if a.scope in (None, "root"):
        check_systems(F)
    check_layout(F, scope_dirs, whole)

    items = [i for i in F.items if not (a.no_warn and i["level"] == "WARN")]
    if a.json:
        print(json.dumps({"date": str(TODAY), "fails": F.fail_count(), "findings": items}, indent=1))
    else:
        names = {"B2": "Paths resolve", "B4": "Logged", "B5": "No secrets", "B7": "Fresh", "B9": "Guesses marked",
                 "B10": "No clutter, every folder mapped", "B11": "README structure", "B12": "Readable and well-formed"}
        print(f"Brain check {TODAY} (scope: {a.scope or 'whole brain'})")
        print(f"{'code':<5} {'FAIL':>5} {'WARN':>5}  rubric")
        for code in sorted(names, key=lambda c: int(c[1:])):
            fl = sum(1 for i in F.items if i["code"] == code and i["level"] == "FAIL")
            wn = sum(1 for i in F.items if i["code"] == code and i["level"] == "WARN")
            print(f"{code:<5} {fl:>5} {wn:>5}  {names[code]}")
        by = defaultdict(list)
        for i in items:
            by[i["code"]].append(i)
        for code in sorted(by, key=lambda c: int(c[1:])):
            print(f"\n## {code} {names.get(code, '')}")
            for i in sorted(by[code], key=lambda x: (x["level"], x["file"], x["line"])):
                print(f"{i['level']:<4} {i['file']}:{i['line']}  {i['msg']}")
    sys.exit(1 if F.fail_count() else 0)


if __name__ == "__main__":
    main()
