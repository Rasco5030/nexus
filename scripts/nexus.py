#!/usr/bin/env python3
"""NEXUS — Project Intelligence System: deterministic helper CLI.

The judgement (understanding a project, designing its architecture, deciding
what to record) belongs to Claude, guided by SKILL.md. This script does only
what must be exact and safe:

  init      scaffold the .nexus/ memory core, the CLAUDE.md block and the hooks
            (never overwrites; backs up every file it modifies)
  status    print a human/AI brief of the project state
  check     lint the memory for structural problems and inconsistencies
  hook      entry point for Claude Code hooks (session-start, pre-compact, stop)

Python 3.9+, standard library only. The same file is copied into each project
as .nexus/bin/nexus.py so hooks keep working without the skill installed.
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

VERSION = "1.0.0"
CORE_DIR = ".nexus"
BEGIN = "<!-- NEXUS:BEGIN"
END = "<!-- NEXUS:END -->"
HOOK_MARK = ".nexus/bin/nexus.py"
STATE_SOFT_LIMIT = 100  # lines; beyond this STATE.md costs too much context
HOOK_OUTPUT_LIMIT = 9000  # Claude Code caps hook context at 10,000 chars
STALE_CLAIM_DAYS = 7

# Headings are matched by keyword so FR and EN projects both parse.
KW = {
    "next": ("next action", "prochaine action"),
    "approval": ("awaiting approval", "en attente de validation", "en attente d'approbation"),
    "blockers": ("blocker", "blocage"),
    "progress": ("in progress", "en cours"),
    "handoff": ("handoff", "passation", "transmission"),
}
UPDATED_RE = re.compile(r"(?:last updated|mis à jour|mise à jour)\s*:\s*\**\s*(\d{4}-\d{2}-\d{2})", re.I)
PHASE_RE = re.compile(r"phase\s*:\s*\**\s*([^·|\n*_]+)", re.I)
DECISION_ID_RE = re.compile(r"\bD-(\d{4})\b")
MODULE_STATUSES = {"planned", "active", "blocked", "done", "frozen", "dropped"}
DECISION_STATUSES = ("proposed", "accepted", "superseded", "rejected", "deprecated")
SECRET_PATTERNS = [
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}"), "API key (sk-...)"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"), "GitHub token"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}"), "Slack token"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"(?i)\b(password|passwd|mot de passe|secret|api[_ -]?key|token)\s*[:=]\s*[\"']?[A-Za-z0-9_\-\/+]{8,}"), "credential assignment"),
]


# --------------------------------------------------------------------------- utils

def today():
    return dt.date.today().isoformat()


def find_root(start=None):
    """Walk up from start (or $CLAUDE_PROJECT_DIR, or cwd) to the dir holding .nexus/."""
    base = Path(start or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()).resolve()
    for p in [base, *base.parents]:
        if (p / CORE_DIR / "nexus.json").is_file():
            return p
    return None


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def git(root, *args):
    try:
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                             encoding="utf-8", errors="replace", timeout=5)
        return out.stdout.strip() if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def sections(md):
    """Return {heading_lower: body} for '## ' sections."""
    out, cur, buf = {}, None, []
    for line in md.splitlines():
        if line.startswith("## "):
            if cur is not None:
                out[cur] = "\n".join(buf).strip()
            cur, buf = line[3:].strip().lower(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf).strip()
    return out


def section(md, key):
    for head, body in sections(md).items():
        if any(k in head for k in KW[key]):
            return body
    return None


def meaningful(body):
    """Strip HTML comments, placeholders and empty bullets."""
    if not body:
        return ""
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    lines = [l for l in body.splitlines()
             if l.strip() and l.strip() not in ("-", "*", "- [ ]", "—")
             and not re.fullmatch(r"\s*([-*]|\d+\.)?\s*[_*(]*\s*(none|nothing in progress|aucun|aucune|"
                                  r"néant|rien en cours|tbd|à définir[^_]*|to be defined[^_]*)\s*[_*.)]*\s*",
                                  l, re.I)]
    return "\n".join(lines).strip()


def bullets(body):
    return [l for l in meaningful(body).splitlines() if re.match(r"\s*([-*]|\d+\.)\s+", l)]


def front_matter(md):
    """Tiny YAML subset: 'key: value' and 'key: [a, b]' between --- fences."""
    m = re.match(r"---\s*\n(.*?)\n---\s*\n", md, re.S)
    if not m:
        return None
    data = {}
    for line in m.group(1).splitlines():
        line = line.split(" #", 1)[0].rstrip()
        if not line.strip() or ":" not in line:
            continue
        k, v = line.split(":", 1)
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            data[k.strip()] = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
        else:
            data[k.strip()] = v.strip("'\"")
    return data


def as_list(v):
    if v is None or v == "":
        return []
    return v if isinstance(v, list) else [v]


def parse_date(s):
    try:
        return dt.date.fromisoformat(s)
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------------------- state

class Project:
    def __init__(self, root):
        self.root = Path(root)
        self.core = self.root / CORE_DIR
        self.meta = json.loads(read(self.core / "nexus.json") or "{}")
        self.state_path = self.core / "STATE.md"
        self.state = read(self.state_path)

    @property
    def name(self):
        return self.meta.get("name") or self.root.name

    def updated(self):
        m = UPDATED_RE.search(self.state)
        return parse_date(m.group(1)) if m else None

    def phase(self):
        m = PHASE_RE.search(self.state)
        return m.group(1).strip() if m else None

    def next_action(self):
        return meaningful(section(self.state, "next"))

    def approvals(self):
        return bullets(section(self.state, "approval"))

    def blockers(self):
        return bullets(section(self.state, "blockers"))

    def modules(self):
        mods = {}
        for f in sorted((self.core / "modules").glob("*.md")):
            if f.name.startswith("_"):
                continue
            fm = front_matter(read(f)) or {}
            mods[fm.get("id") or f.stem] = dict(fm, _file=f)
        return mods

    def last_commit(self):
        out = git(self.root, "log", "-1", "--format=%cs|%cr|%s")
        if not out:
            return None
        d, rel, msg = out.split("|", 2)
        return parse_date(d), rel, msg

    def commits_since_state(self):
        """Commits that touched files outside .nexus/ since STATE.md was last committed.

        Catches same-day drift that the date comparison misses. None when unknown
        (no git, STATE.md never committed) or when STATE.md has uncommitted edits
        (it is being updated right now)."""
        rel = CORE_DIR + "/STATE.md"
        if git(self.root, "status", "--porcelain", "--", rel):
            return None
        last = git(self.root, "log", "-1", "--format=%H", "--", rel)
        if not last:
            return None
        out = git(self.root, "rev-list", "--count", last + "..HEAD", "--", ".", ":(exclude)" + CORE_DIR)
        return int(out) if out and out.isdigit() else None

    def dirty_files(self):
        out = git(self.root, "status", "--porcelain", "--untracked-files=all")
        if out is None:
            return None
        files = []
        for line in out.splitlines():
            path = line[3:].split(" -> ")[-1].strip('"')
            if not path.startswith(CORE_DIR + "/") and path not in ("CLAUDE.md", ".claude/CLAUDE.md"):
                files.append(path)
        return files


# --------------------------------------------------------------------------- init

LANG_TEXT = {
    "en": {"one_liner": "(one-line description: to be completed during initialization)"},
    "fr": {"one_liner": "(description en une ligne : à compléter pendant l'initialisation)"},
}


def render(text, ctx):
    for k, v in ctx.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def backup(root, path, stamp):
    dest = root / CORE_DIR / "backups" / stamp / path.relative_to(root)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dest)
    return dest


def claude_md_target(root):
    """Prefer an existing ./CLAUDE.md, then ./.claude/CLAUDE.md, else create ./CLAUDE.md."""
    for p in (root / "CLAUDE.md", root / ".claude" / "CLAUDE.md"):
        if p.is_file():
            return p
    return root / "CLAUDE.md"


def install_claude_block(root, block, stamp, report, refresh=False):
    target = claude_md_target(root)
    rel_state = os.path.relpath(root / CORE_DIR / "STATE.md", target.parent)
    block = block.replace("@.nexus/STATE.md", "@" + rel_state.replace(os.sep, "/"))
    old = read(target)
    if BEGIN in old and END in old and not refresh:
        # The block is customized per project (one-liner, extra rules): keep it.
        report.append(("kept block", target))
        return
    if BEGIN in old and END in old:
        start = old.index(BEGIN)
        end = old.index(END) + len(END)
        if old[start:end].strip() == block.strip():
            report.append(("unchanged", target))
            return
        backup(root, target, stamp)
        new = old[:start] + block.strip() + old[end:]
        report.append(("updated block", target))
    elif old:
        backup(root, target, stamp)
        new = old.rstrip() + "\n\n" + block.strip() + "\n"
        report.append(("appended block", target))
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        new = block.strip() + "\n"
        report.append(("created", target))
    target.write_text(new, encoding="utf-8")


def hook_entries(stop_check):
    def cmd(event):
        return {"type": "command", "timeout": 10,
                "command": 'python3 "$CLAUDE_PROJECT_DIR/.nexus/bin/nexus.py" hook ' + event}
    hooks = {
        "SessionStart": [{"hooks": [cmd("session-start")]}],
        "PreCompact": [{"hooks": [cmd("pre-compact")]}],
    }
    if stop_check:
        hooks["Stop"] = [{"hooks": [cmd("stop")]}]
    return hooks


def install_hooks(root, stop_check, stamp, report):
    path = root / ".claude" / "settings.json"
    raw = read(path)
    try:
        settings = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError as e:
        report.append(("SKIPPED (invalid JSON, not touched: %s)" % e, path))
        return
    if not isinstance(settings, dict):
        report.append(("SKIPPED (not a JSON object)", path))
        return
    hooks = settings.setdefault("hooks", {})
    changed = False
    for event, groups in hook_entries(stop_check).items():
        existing = hooks.setdefault(event, [])
        present = any(HOOK_MARK in h.get("command", "")
                      for g in existing for h in g.get("hooks", []))
        if not present:
            existing.extend(groups)
            changed = True
    if not changed:
        report.append(("unchanged", path))
        return
    if path.exists():
        backup(root, path, stamp)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report.append(("hooks merged", path))


def cmd_init(args):
    root = Path(args.root).resolve()
    if not root.is_dir():
        sys.exit("nexus: root does not exist: %s" % root)
    tpl_dir = Path(__file__).resolve().parent.parent / "templates" / args.lang
    if not tpl_dir.is_dir():
        sys.exit("nexus: templates not found for lang '%s' (%s). Run init from the installed skill."
                 % (args.lang, tpl_dir))
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    ctx = {"name": args.name, "date": today(), "version": VERSION,
           "one_liner": args.one_liner or LANG_TEXT[args.lang]["one_liner"]}
    report = []
    core = root / CORE_DIR

    # 1. Core memory files: create missing ones only.
    for src in sorted(tpl_dir.rglob("*")):
        if src.is_dir() or src.name == "CLAUDE.block.md":
            continue
        rel = src.relative_to(tpl_dir)
        dest = core / rel
        if dest.exists():
            report.append(("kept existing", dest))
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render(read(src), ctx), encoding="utf-8")
        report.append(("created", dest))
    for d in ("decisions", "journal", "modules"):
        (core / d).mkdir(parents=True, exist_ok=True)

    # 2. Metadata, private cache ignore, project-local copy of this CLI.
    meta_path = core / "nexus.json"
    meta = json.loads(read(meta_path) or "{}")
    meta.update({"name": args.name, "lang": args.lang, "nexus_version": VERSION})
    meta.setdefault("created", today())
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    gi = core / ".gitignore"
    if not gi.exists():
        gi.write_text(".cache/\nbackups/\n", encoding="utf-8")
    bin_dir = core / "bin"
    bin_dir.mkdir(exist_ok=True)
    if Path(__file__).resolve() != (bin_dir / "nexus.py").resolve():
        shutil.copy2(__file__, bin_dir / "nexus.py")
        report.append(("installed CLI", bin_dir / "nexus.py"))

    # 3. CLAUDE.md block and hooks.
    install_claude_block(root, render(read(tpl_dir / "CLAUDE.block.md"), ctx), stamp, report,
                         refresh=args.refresh_block)
    if not args.no_hooks:
        install_hooks(root, args.stop_check, stamp, report)

    for what, path in report:
        print("%-16s %s" % (what, os.path.relpath(path, root)))
    if (core / "backups" / stamp).exists():
        print("backups in      %s" % os.path.relpath(core / "backups" / stamp, root))
    return 0


# --------------------------------------------------------------------------- status

def brief(p, full=True):
    lines = []
    upd = p.updated()
    age = ""
    if upd:
        days = (dt.date.today() - upd).days
        age = "today" if days == 0 else ("%d day(s) ago" % days)
    lines.append("[NEXUS] %s · phase: %s · STATE.md updated: %s%s" % (
        p.name, p.phase() or "?", upd.isoformat() if upd else "unknown", (" (%s)" % age) if age else ""))
    if full:
        na = p.next_action()
        if na:
            first = na.splitlines()[0].lstrip("-* ").strip()
            lines.append("Next action: " + first)
        for b in p.blockers()[:5]:
            lines.append("Blocker: " + b.strip().lstrip("-* "))
    ap = p.approvals()
    if ap:
        lines.append("Awaiting user approval (%d): do not act on these until the user decides." % len(ap))
        for a in ap[:5]:
            lines.append("  " + a.strip())
    claims = []
    for mid, m in p.modules().items():
        if m.get("claimed_by"):
            since = parse_date(m.get("claimed_at"))
            stale = since and (dt.date.today() - since).days > STALE_CLAIM_DAYS
            claims.append("%s → %s%s" % (mid, m["claimed_by"], " (STALE claim)" if stale else ""))
    if claims:
        lines.append("Module claims (another session may be working there): " + "; ".join(claims))
    lc = p.last_commit()
    dirty = p.dirty_files()
    if lc is not None or dirty is not None:
        branch = git(p.root, "symbolic-ref", "--short", "HEAD") or "detached"
        parts = ["branch " + branch]
        if dirty is not None:
            parts.append("%d uncommitted file(s) outside .nexus" % len(dirty))
        if not lc:
            parts.append("no commits yet")
        else:
            parts.append('last commit %s "%s"' % (lc[1], lc[2][:60]))
        lines.append("Git: " + ", ".join(parts))
        if lc and upd and lc[0] and lc[0] > upd:
            lines.append("WARNING: STATE.md is older than the last commit; verify it and update it before new work.")
        else:
            n = p.commits_since_state()
            if n:
                lines.append("WARNING: %d commit(s) outside .nexus/ since STATE.md was last committed; "
                             "verify it and update it before new work." % n)
    elif upd and (dt.date.today() - upd).days > 14:
        lines.append("Note: STATE.md not updated for %d days; confirm it is still accurate." % (dt.date.today() - upd).days)
    return lines


def cmd_status(args):
    root = find_root(args.root)
    if not root:
        print("[NEXUS] No NEXUS project found from %s (no .nexus/nexus.json). "
              "Use mode 'init' to start one or 'adopt' for an existing project." % (args.root or os.getcwd()))
        return 0
    print("\n".join(brief(Project(root), full=not args.short)))
    if not args.short:
        print("Root: %s" % root)
    return 0


# --------------------------------------------------------------------------- check

def md_links(md):
    md = re.sub(r"```.*?```", "", md, flags=re.S)
    md = re.sub(r"`[^`\n]*`", "", md)
    for m in re.finditer(r"\[[^\]]*\]\(([^)\s]+)\)", md):
        target = m.group(1)
        if re.match(r"[a-z]+:", target, re.I) or target.startswith("#"):
            continue
        yield target.split("#", 1)[0]


def run_checks(root):
    p = Project(root)
    errors, warnings = [], []
    E, W = errors.append, warnings.append
    core = p.core

    for name in ("INDEX.md", "PROJECT.md", "STATE.md", "DECISIONS.md", "ISSUES.md"):
        if not (core / name).is_file():
            E("missing core file .nexus/%s" % name)

    # CLAUDE.md block
    cm = claude_md_target(root)
    text = read(cm)
    if BEGIN not in text or END not in text:
        E("%s has no NEXUS block (run init again to restore it)" % cm.name)
    elif "STATE.md" not in text[text.index(BEGIN):text.index(END)]:
        E("NEXUS block in %s does not import STATE.md" % cm.name)
    elif len(text.splitlines()) > 200:
        W("%s is %d lines (official guidance: under 200)" % (cm.name, len(text.splitlines())))

    # STATE
    if p.state:
        n = len(p.state.splitlines())
        if n > STATE_SOFT_LIMIT:
            W("STATE.md is %d lines (budget %d): move finished items to journal/" % (n, STATE_SOFT_LIMIT))
        if not p.updated():
            E("STATE.md has no 'Last updated: YYYY-MM-DD' line")
        if not p.next_action():
            W("STATE.md has no concrete next action")
        lc = p.last_commit()
        if lc and p.updated() and lc[0] > p.updated():
            W("STATE.md (updated %s) is older than the last commit (%s)" % (p.updated(), lc[0]))
        else:
            n = p.commits_since_state()
            if n:
                W("STATE.md not updated in the last %d commit(s) that changed the project" % n)

    # Decisions: index <-> files, statuses, supersession targets, duplicates.
    idx = read(core / "DECISIONS.md")
    files = {}
    for f in sorted((core / "decisions").glob("D-*.md")):
        m = re.match(r"D-(\d{4})", f.name)
        if m:
            if m.group(1) in files:
                E("duplicate decision id D-%s (%s, %s)" % (m.group(1), files[m.group(1)].name, f.name))
            files[m.group(1)] = f
    listed = set(DECISION_ID_RE.findall(idx))
    rows = [l for l in idx.splitlines() if l.startswith("|") and DECISION_ID_RE.search(l)]
    first_ids = [DECISION_ID_RE.search(r).group(1) for r in rows]
    for i in set(x for x in first_ids if first_ids.count(x) > 1):
        E("decision D-%s listed twice in DECISIONS.md" % i)
    for i in sorted(set(first_ids) - set(files)):
        E("DECISIONS.md lists D-%s but .nexus/decisions/D-%s-*.md does not exist" % (i, i))
    for i in sorted(set(files) - listed):
        E("decision file %s is not listed in DECISIONS.md" % files[i].name)
    file_status = {}
    for i, f in files.items():
        body = read(f)
        m = re.search(r"(?im)^\s*[-*]?\s*\**(status|statut)\**\s*:\s*\**\s*([a-zéè]+)", body)
        if not m:
            E("%s has no Status line" % f.name)
            continue
        st = m.group(2).lower()
        st = {"proposée": "proposed", "proposee": "proposed", "acceptée": "accepted", "acceptee": "accepted",
              "remplacée": "superseded", "remplacee": "superseded", "rejetée": "rejected",
              "rejetee": "rejected", "obsolète": "deprecated"}.get(st, st)
        file_status[i] = st
        if st not in DECISION_STATUSES:
            W("%s: unknown status '%s'" % (f.name, m.group(2)))
        if st == "superseded":
            sm = re.search(r"(?:superseded by|superseded par|remplacée par|remplacee par)\s*\**\s*D-(\d{4})", body, re.I)
            if not sm:
                E("%s is superseded but names no successor (D-XXXX)" % f.name)
            elif sm.group(1) not in files:
                E("%s is superseded by D-%s, which does not exist" % (f.name, sm.group(1)))

    # Register row status vs decision file status; proposed decisions vs STATE "Awaiting approval".
    row_status = {}
    for line in idx.splitlines():
        cells = [c.strip().strip("`*") for c in line.strip().strip("|").split("|")]
        rm = re.fullmatch(r"D-(\d{4})", cells[0]) if cells else None
        if rm and len(cells) >= 4:
            row_status[rm.group(1)] = cells[3].split()[0].lower() if cells[3] else ""
    awaiting = "\n".join(p.approvals())
    for i, st in file_status.items():
        rs = row_status.get(i)
        if rs and rs in DECISION_STATUSES and rs != st:
            W("D-%s: status '%s' in DECISIONS.md but '%s' in %s" % (i, rs, st, files[i].name))
        if st == "proposed" and ("D-" + i) not in awaiting:
            W("D-%s is proposed but not listed under 'Awaiting approval' in STATE.md" % i)

    # Modules: frontmatter, statuses, dependencies, interface versions, cycles, claims.
    mods = p.modules()
    provided = {}
    for mid, m in mods.items():
        if not front_matter(read(m["_file"])):
            E("module %s has no frontmatter" % m["_file"].name)
            continue
        if m.get("status") and m["status"] not in MODULE_STATUSES:
            W("module %s: unknown status '%s'" % (mid, m["status"]))
        for iface in as_list(m.get("provides")):
            name, _, ver = iface.partition("@")
            if name in provided:
                E("interface '%s' provided by two modules: %s and %s" % (name, provided[name][0], mid))
            provided[name] = (mid, ver)
    for mid, m in mods.items():
        for dep in as_list(m.get("depends_on")):
            if dep not in mods:
                E("module %s depends on '%s', which has no module file" % (mid, dep))
            elif mods[dep].get("status") == "dropped":
                E("module %s depends on dropped module '%s'" % (mid, dep))
        for req in as_list(m.get("requires")):
            name, _, ver = req.partition("@")
            if name not in provided:
                E("module %s requires interface '%s', which no module provides" % (mid, name))
            else:
                pmod, pver = provided[name]
                if ver and pver and ver.split(".")[0] != pver.split(".")[0]:
                    E("interface mismatch: %s requires %s@%s but %s provides %s@%s"
                      % (mid, name, ver, pmod, name, pver))
                if pmod not in as_list(m.get("depends_on")):
                    W("module %s uses %s from %s but does not list it in depends_on" % (mid, name, pmod))
        if m.get("claimed_by"):
            since = parse_date(m.get("claimed_at"))
            if not since:
                W("module %s is claimed without a valid claimed_at date" % mid)
            elif (dt.date.today() - since).days > STALE_CLAIM_DAYS:
                W("module %s claim by '%s' is older than %d days" % (mid, m["claimed_by"], STALE_CLAIM_DAYS))
    # cycle detection
    seen, stack = set(), []

    def visit(n):
        if n in stack:
            E("dependency cycle: " + " -> ".join(stack[stack.index(n):] + [n]))
            return
        if n in seen or n not in mods:
            return
        stack.append(n)
        for d in as_list(mods[n].get("depends_on")):
            visit(d)
        stack.pop()
        seen.add(n)
    for n in mods:
        visit(n)

    # Links and secrets across NEXUS docs (+ CLAUDE.md).
    docs = [f for f in core.rglob("*.md") if "backups" not in f.parts and ".cache" not in f.parts]
    for f in docs + ([cm] if cm.is_file() else []):
        body = read(f)
        for target in md_links(body):
            if target and not (f.parent / target).exists() and not (root / target).exists():
                E("broken link in %s: %s" % (f.relative_to(root), target))
        for rx, label in SECRET_PATTERNS:
            if rx.search(body):
                E("possible secret (%s) in %s: move it to a gitignored .env" % (label, f.relative_to(root)))

    # Settings / hooks
    s = read(root / ".claude" / "settings.json")
    hooks_installed = False
    if s:
        try:
            json.loads(s)
            hooks_installed = HOOK_MARK in s
            if not hooks_installed:
                W("NEXUS hooks are not installed in .claude/settings.json")
        except json.JSONDecodeError:
            E(".claude/settings.json is not valid JSON")
    if not (core / "bin" / "nexus.py").is_file():
        # Only the hooks hard-depend on the local copy; without them it is a convenience.
        if hooks_installed:
            E(".nexus/bin/nexus.py missing (hooks will fail): run init again")
        else:
            W(".nexus/bin/nexus.py missing: run init again to install the local CLI")
    return errors, warnings


def cmd_check(args):
    root = find_root(args.root)
    if not root:
        print("nexus check: no NEXUS project found")
        return 2
    errors, warnings = run_checks(root)
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings}, ensure_ascii=False, indent=2))
    else:
        for e in errors:
            print("ERROR   " + e)
        for w in warnings:
            print("WARNING " + w)
        print("nexus check: %d error(s), %d warning(s)" % (len(errors), len(warnings)))
    return 1 if errors else 0


# --------------------------------------------------------------------------- hooks

def hook_input():
    try:
        data = sys.stdin.read() if not sys.stdin.isatty() else ""
        return json.loads(data) if data.strip() else {}
    except (json.JSONDecodeError, OSError):
        return {}


def debug_log(root, event, data):
    if os.environ.get("NEXUS_DEBUG"):
        cache = root / CORE_DIR / ".cache"
        cache.mkdir(parents=True, exist_ok=True)
        with open(cache / "hooks.log", "a", encoding="utf-8") as fh:
            fh.write("%s %s source=%s trigger=%s\n" % (dt.datetime.now().isoformat(timespec="seconds"),
                                                      event, data.get("source"), data.get("trigger")))


def hook_session_start(p, data):
    src = data.get("source", "startup")
    lines = brief(p, full=False)
    if src == "compact":
        lines.append("Context was just compacted. CLAUDE.md and STATE.md were reloaded from disk; "
                     "the conversation summary may be lossy. If you were mid-task, re-read the "
                     "'Handoff' section of .nexus/STATE.md and record anything the summary marks "
                     "as not yet saved before continuing.")
    elif src == "resume":
        lines.append("Session resumed: files on disk may have changed since; trust .nexus/ over the old conversation.")
    out = "\n".join(lines)[:HOOK_OUTPUT_LIMIT]
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": out}}))


def hook_pre_compact(p, data):
    # Exit-0 stdout of PreCompact becomes instructions for the compaction summary.
    upd = p.updated()
    dirty = p.dirty_files() or []
    msg = ("NEXUS compaction instructions: the project memory lives in .nexus/ and is reloaded "
           "after compaction, so do not repeat its contents. Preserve precisely: (1) the task in "
           "progress and its exact sub-step; (2) files changed in this session and why; "
           "(3) decisions proposed to the user that are still awaiting approval, with the options; "
           "(4) user instructions or facts given in this conversation that are not yet written to "
           ".nexus/; (5) the next concrete step. End the summary with a section 'NOT YET SAVED "
           "TO .nexus/' listing items (1)-(5) that STATE.md does not reflect yet.")
    if upd:
        msg += " STATE.md was last updated on %s." % upd.isoformat()
    if dirty:
        msg += " Uncommitted files outside .nexus/: %s." % ", ".join(dirty[:15])
    print(msg[:HOOK_OUTPUT_LIMIT])


def hook_stop(p, data):
    """Opt-in: nudge once per batch of changes when work happened after the last STATE.md update."""
    if data.get("stop_hook_active"):
        return
    dirty = p.dirty_files()
    if not dirty or not p.state_path.exists():
        return
    state_m = p.state_path.stat().st_mtime
    newer = []
    for f in dirty:
        fp = p.root / f
        if fp.is_file() and fp.stat().st_mtime > state_m:
            newer.append((fp.stat().st_mtime, f))
    if not newer:
        return
    latest = max(m for m, _ in newer)
    cache = p.core / ".cache"
    cache.mkdir(parents=True, exist_ok=True)
    marker = cache / ("stop-" + hashlib.sha1(str(data.get("session_id", "")).encode()).hexdigest()[:12])
    if marker.exists() and float(read(marker) or 0) >= latest:
        return  # already nudged for these changes
    marker.write_text(str(latest), encoding="utf-8")
    names = ", ".join(f for _, f in sorted(newer, reverse=True)[:8])
    print(json.dumps({"decision": "block", "reason": (
        "NEXUS: %d file(s) changed after .nexus/STATE.md was last updated (%s). If this work "
        "matters for the project, update STATE.md (and ISSUES/decisions/journal if relevant) now, "
        "then finish. If it is trivial, reply in one line that no update is needed." % (len(newer), names))}))


def cmd_hook(args):
    data = hook_input()
    root = find_root(data.get("cwd")) or find_root()
    if not root:
        return 0  # not a NEXUS project: stay silent
    p = Project(root)
    debug_log(root, args.event, data)
    try:
        {"session-start": hook_session_start, "pre-compact": hook_pre_compact,
         "stop": hook_stop}[args.event](p, data)
    except Exception as e:  # a hook must never break the session
        print("[NEXUS] hook %s failed: %s" % (args.event, e), file=sys.stderr)
    return 0


# --------------------------------------------------------------------------- main

def _utf8_stdio():
    """Speak UTF-8 on stdin/stdout/stderr whatever the platform's locale (cp1252 on
    Windows), so non-ASCII output and hook JSON never fail to encode or decode."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except (ValueError, OSError):
                pass


def main(argv=None):
    _utf8_stdio()
    ap = argparse.ArgumentParser(prog="nexus", description="NEXUS project memory helper")
    ap.add_argument("--version", action="version", version="nexus " + VERSION)
    sub = ap.add_subparsers(dest="cmd", required=True)

    i = sub.add_parser("init", help="scaffold .nexus/, CLAUDE.md block and hooks (non-destructive)")
    i.add_argument("--root", default=".")
    i.add_argument("--name", required=True)
    i.add_argument("--one-liner", default="")
    i.add_argument("--lang", choices=("en", "fr"), default="en")
    i.add_argument("--no-hooks", action="store_true", help="do not touch .claude/settings.json")
    i.add_argument("--stop-check", action="store_true", help="also install the opt-in Stop nudge")
    i.add_argument("--refresh-block", action="store_true",
                   help="replace an existing NEXUS block in CLAUDE.md with the current template (backed up)")
    i.set_defaults(func=cmd_init)

    s = sub.add_parser("status", help="print the project brief")
    s.add_argument("--root")
    s.add_argument("--short", action="store_true")
    s.set_defaults(func=cmd_status)

    c = sub.add_parser("check", help="lint the project memory")
    c.add_argument("--root")
    c.add_argument("--json", action="store_true")
    c.set_defaults(func=cmd_check)

    h = sub.add_parser("hook", help="Claude Code hook entry point (reads JSON on stdin)")
    h.add_argument("event", choices=("session-start", "pre-compact", "stop"))
    h.set_defaults(func=cmd_hook)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
