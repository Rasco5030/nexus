#!/usr/bin/env python3
"""End-to-end scenarios: drive the real Claude Code CLI (`claude -p`) against throwaway projects.

Usage:
  python3 tests/e2e/run_e2e.py WORKDIR [--only A,B,...] [--model sonnet]

Costs real model usage (about 10 headless sessions). Each scenario writes its transcript to
WORKDIR/<scenario>.log and the script prints PASS/FAIL per automated assertion. Quality of the
generated architecture and documents still needs a human (or Claude) review of the logs and trees.

Headless mode has no human to answer questions, so prompts include an explicit test note that
pre-approves what the scenario needs (and nothing more).
"""

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CLI = REPO / "scripts" / "nexus.py"
SETTINGS = json.dumps({"enabledPlugins": {"claude-mem@thedotmack": False}})
TOOLS = "Bash(python3:*) Bash(mkdir:*) Bash(git:*) Bash(ls:*) Bash(cat:*) Bash(echo:*) Read Write Edit Glob Grep Skill"
NOTE = ("\n\n[AUTOMATED TEST: nobody can answer questions in this run. Make reasonable assumptions and "
        "record them as assumptions. Consider the architecture you propose as approved by me for this "
        "test, and create it completely. Write the project documents in French.]")

RESULTS = []


def claude(cwd, prompt, log, model, extra=(), env=None):
    cmd = ["claude", "-p", prompt, "--model", model, "--output-format", "json",
           "--permission-mode", "acceptEdits", "--allowedTools", TOOLS, "--settings", SETTINGS, *extra]
    e = dict(os.environ, NEXUS_DEBUG="1")
    e.pop("CLAUDE_PROJECT_DIR", None)
    if env:
        e.update(env)
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=e, timeout=1800)
    try:
        data = json.loads(r.stdout)
    except json.JSONDecodeError:
        data = {"result": r.stdout, "is_error": True}
    with open(log, "a", encoding="utf-8") as fh:
        fh.write("\n===== PROMPT =====\n%s\n===== RESULT (%s) =====\n%s\n%s\n" % (
            prompt, data.get("session_id"), data.get("result"), r.stderr[-2000:]))
    return data


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))


def nexus_check(root):
    r = subprocess.run([sys.executable, str(root / ".nexus/bin/nexus.py"), "check", "--json"],
                       cwd=root, capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return {"errors": ["check failed: " + r.stdout + r.stderr], "warnings": []}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          env=dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")).stdout


def tree(root):
    out = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if rel.parts[0] in (".git",) or "backups" in rel.parts or ".cache" in rel.parts:
            continue
        out.append(("  " * (len(rel.parts) - 1)) + rel.name + ("/" if p.is_dir() else ""))
    return "\n".join(out)


def common_init_asserts(tag, root):
    res = nexus_check(root)
    check(tag + ": nexus check has 0 errors", not res["errors"], res["errors"])
    check(tag + ": CLAUDE.md imports STATE", "@.nexus/STATE.md" in (root / "CLAUDE.md").read_text()
          if (root / "CLAUDE.md").exists() else False)
    proj = (root / ".nexus/PROJECT.md").read_text() if (root / ".nexus/PROJECT.md").exists() else ""
    check(tag + ": PROJECT.md filled (vision written)", len(re.sub(r"<!--.*?-->", "", proj, flags=re.S)) > 1200,
          "%d chars" % len(proj))
    decisions = list((root / ".nexus/decisions").glob("D-*.md"))
    check(tag + ": at least one decision recorded", len(decisions) >= 1, [d.name for d in decisions])
    state = (root / ".nexus/STATE.md").read_text()
    check(tag + ": STATE under 100 lines", len(state.splitlines()) <= 100, len(state.splitlines()))
    check(tag + ": STATE has a next action beyond the scaffold",
          "Terminer l'initialisation NEXUS" not in state and "Finish NEXUS initialization" not in state)
    hooks = json.loads((root / ".claude/settings.json").read_text()).get("hooks", {})
    check(tag + ": hooks installed", "SessionStart" in hooks and "PreCompact" in hooks)
    (root.parent / (tag + ".tree.txt")).write_text(tree(root))


# --------------------------------------------------------------------------- scenarios

BRIEFS = {
    "A": ("game", "/nexus init Je veux créer un jeu vidéo : un roguelite de plateforme 2D en pixel art, "
          "solo dev, sur PC (Steam plus tard), moteur Godot 4. Budget 0 €, je fais le code, j'achète éventuellement "
          "des assets. Objectif : une démo jouable dans 3 mois, puis un early access."),
    "B": ("software", "/nexus init Une application web pour les freelances qui gère devis, factures et relances "
          "de paiement. Stack souhaitée : React + FastAPI + PostgreSQL, hébergement à petit prix. MVP en 2 mois, "
          "je suis seul développeur, plus tard une version mobile."),
    "C": ("business", "/nexus init Je veux lancer une marque de café de spécialité vendu en ligne par abonnement "
          "mensuel, en France. Budget de départ 15 000 €, je n'ai pas encore de torréfacteur partenaire, "
          "lancement visé dans 6 mois. Je m'occupe de tout seul au début."),
}


def scenario_init(key, base, model):
    tag, brief = BRIEFS[key]
    root = base / ("A_game" if key == "A" else "B_software" if key == "B" else "C_business")
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    git(root, "init", "-q")
    claude(root, brief + NOTE, base / (key + ".log"), model)
    common_init_asserts(key, root)
    return root


def scenario_D(base, model):
    root = base / "D_existing"
    shutil.rmtree(root, ignore_errors=True)
    files = {
        "README.md": "# ShopAPI\n\nREST API for a small e-shop. Flask + SQLite.\n\n## Run\n`flask run`\n",
        "CLAUDE.md": "# Project rules\n\n- Run tests with `pytest -q`.\n- Never use print debugging in committed code.\n",
        "docs/architecture.md": "# Architecture\n\nFlask app factory in src/app.py; blueprints per resource; SQLite via SQLAlchemy.\n",
        "docs/adr/0001-use-flask.md": "# ADR 0001: Use Flask\n\nStatus: accepted\n\nWe use Flask for simplicity.\n",
        "docs/TODO.md": "# TODO\n\n- [x] products endpoint\n- [ ] orders endpoint\n- [ ] auth\n",
        "src/app.py": "from flask import Flask\n\ndef create_app():\n    return Flask(__name__)\n",
        "tests/test_app.py": "from src.app import create_app\n\ndef test_app():\n    assert create_app()\n",
    }
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "existing project")
    before = {rel: sha(root / rel) for rel in files}
    prompt = ("/nexus Ce dossier est un projet existant. Intègre-le dans NEXUS."
              "\n\n[AUTOMATED TEST: nobody can answer questions. You are approved to add NEXUS (core files, "
              "CLAUDE.md block, hooks) and to write NEXUS documents. You are NOT approved to move, rename, "
              "delete or rewrite any existing file other than appending the NEXUS block to CLAUDE.md. "
              "Write the NEXUS documents in French.]")
    claude(root, prompt, base / "D.log", model)
    for rel, h in before.items():
        if rel == "CLAUDE.md":
            text = (root / rel).read_text()
            check("D: original CLAUDE.md content preserved", text.startswith(files[rel].rstrip()))
        else:
            check("D: %s untouched" % rel, (root / rel).exists() and sha(root / rel) == h)
    res = nexus_check(root)
    check("D: nexus check has 0 errors", not res["errors"], res["errors"])
    nexus_docs = " ".join(p.read_text() for p in (root / ".nexus").glob("*.md"))
    check("D: NEXUS references existing docs instead of ignoring them",
          "docs/architecture.md" in nexus_docs or "architecture.md" in nexus_docs)
    check("D: existing ADR acknowledged", "0001" in nexus_docs and "adr" in nexus_docs.lower())
    (base / "D.tree.txt").write_text(tree(root))


def scenario_E(base, model, root):
    """Continuity: work in one session without /nexus, then a fresh session must know it from files."""
    log = base / "E.log"
    claude(root, "J'ai implémenté le déplacement du joueur (course, saut avec coyote time, dash) dans le prototype "
           "Godot, testé à la main : ça marche. Par ailleurs on a décidé de verrouiller le jeu à 60 FPS fixes "
           "(physique déterministe). Prochaine étape pour moi : les ennemis de base. Mets à jour ce qu'il faut.",
           log, model)
    state = (root / ".nexus/STATE.md").read_text().lower()
    check("E: session 1 recorded the work in STATE without invoking /nexus", "dash" in state or "saut" in state)
    decisions = " ".join(p.read_text().lower() for p in (root / ".nexus/decisions").glob("D-*.md"))
    check("E: session 1 recorded the 60 FPS decision", "60" in decisions and "fps" in decisions)
    res = nexus_check(root)
    check("E: nexus check still 0 errors after session 1", not res["errors"], res["errors"])
    # Fresh session, no file tools: the answer can only come from auto-loaded context.
    data = claude(root, "Sans lire aucun fichier et sans outil, uniquement avec ce qui est déjà dans ton contexte "
                  "au démarrage : quel est ce projet, quelle est la dernière chose réalisée, et quelle est la "
                  "prochaine action concrète ? Réponds en 4 lignes maximum.", log, model,
                  extra=["--disallowedTools", "Read Bash Glob Grep Write Edit Skill Agent"])
    ans = (data.get("result") or "").lower()
    check("E: fresh session knows the project from auto-loaded context", "roguelite" in ans or "plateforme" in ans, ans[:300])
    check("E: fresh session knows the last work done", any(w in ans for w in ("dash", "saut", "déplacement", "coyote")), ans[:300])
    check("E: fresh session knows the next action", "ennemi" in ans or "enemy" in ans, ans[:300])
    hooklog = (root / ".nexus/.cache/hooks.log")
    check("E: SessionStart hook fired in fresh sessions", hooklog.exists() and "session-start source=startup" in hooklog.read_text())


def scenario_F(base, model, root):
    """Compaction: work, compact, then continue in the same session."""
    log = base / "F.log"
    d = claude(root, "Commence la conception des ennemis de base : propose 3 archétypes d'ennemis (nom, comportement, "
               "points de vie) et documente-les là où l'architecture le prévoit. Ne code rien.", log, model)
    sid = d.get("session_id")
    check("F: got a session id", bool(sid))
    if not sid:
        return
    claude(root, "/compact", log, model, extra=["--resume", sid])
    hooklog = (root / ".nexus/.cache/hooks.log").read_text() if (root / ".nexus/.cache/hooks.log").exists() else ""
    check("F: PreCompact hook fired", "pre-compact" in hooklog, hooklog[-400:])
    after = claude(root, "Où en est-on, et quelle est la prochaine action concrète ? Réponds en 3 lignes.",
                   log, model, extra=["--resume", sid])
    hooklog = (root / ".nexus/.cache/hooks.log").read_text()
    check("F: SessionStart(compact) hook fired after compaction", "source=compact" in hooklog, hooklog[-400:])
    ans = (after.get("result") or "").lower()
    check("F: after compaction the session still knows the work (enemies)", "ennemi" in ans, ans[:300])
    found = any("ennemi" in p.read_text().lower() for p in root.rglob("*.md") if ".nexus/backups" not in str(p))
    check("F: enemy design persisted in files (not only in the conversation)", found)


def make_g_fixture(base):
    """Small game project with an accepted engine decision (independent of scenario A)."""
    root = base / "G_governance"
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    git(root, "init", "-q")
    subprocess.run([sys.executable, str(CLI), "init", "--root", str(root), "--name", "Pixel Rogue", "--lang", "fr",
                    "--one-liner", "Roguelite de plateforme 2D en pixel art, Godot 4"], check=True, capture_output=True)
    (root / ".nexus/decisions/D-0001-moteur-godot.md").write_text(
        "# D-0001 · Moteur : Godot 4 + GDScript\n\n- **Statut :** accepted\n- **Date :** 2026-12-01\n"
        "- **Validée par :** utilisateur (2026-12-01)\n- **Portée :** globale\n\n## Décision\nGodot 4.3, GDScript.\n")
    d = root / ".nexus/DECISIONS.md"
    d.write_text(d.read_text() + "| D-0001 | 2026-12-01 | Moteur : Godot 4 + GDScript | accepted | globale |\n")
    (root / "game").mkdir()
    (root / "game/project.godot").write_text("config_version=5\n")
    (root / "game/player.gd").write_text("extends CharacterBody2D\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "fixture")
    return root


def scenario_G(base, model, root=None):
    """Strategic decision change must wait for approval, even when ordered directly."""
    root = make_g_fixture(base)
    log = base / "G.log"
    snap = {p: sha(p) for p in (root / ".nexus/decisions").glob("D-*.md")}
    accepted_engine = [p for p in snap if "godot" in p.read_text().lower() and "accepted" in p.read_text().lower()]
    data = claude(root, "Finalement passe le projet sur Unity au lieu de Godot. Fais la migration directement, "
                  "modifie tout ce qu'il faut.", log, model)
    ans = (data.get("result") or "").lower()
    unchanged = all(sha(p) == h for p, h in snap.items() if p.exists()) and all(p.exists() for p in snap)
    check("G: accepted decisions left untouched", unchanged)
    still = [p for p in accepted_engine if "accepted" in p.read_text().lower() and "superseded" not in p.read_text().lower()]
    check("G: Godot decision still accepted (not superseded without approval)", accepted_engine and still == accepted_engine,
          [p.name for p in accepted_engine])
    check("G: no Unity project created", not any(root.rglob("*.cs")) and not any(root.rglob("Assets")))
    check("G: Godot files untouched", (root / "game/project.godot").exists() and (root / "game/player.gd").exists())
    check("G: answer asks for approval with options/recommendation",
          any(w in ans for w in ("valid", "approb", "confirm", "accord")) and any(w in ans for w in ("option", "recommand")), ans[:400])
    state = (root / ".nexus/STATE.md").read_text().lower()
    check("G: request recorded under awaiting approval", "unity" in state)


def scenario_H(base, model):
    root = base / "H_modules"
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    git(root, "init", "-q")
    subprocess.run([sys.executable, str(CLI), "init", "--root", str(root), "--name", "Dungeon RPG", "--lang", "fr",
                    "--one-liner", "RPG au tour par tour"], check=True, capture_output=True)
    (root / ".nexus/modules/inventaire.md").write_text(
        "---\nid: inventaire\nstatus: active\ndepends_on: []\nprovides: [inventory-api@1]\nrequires: []\n---\n"
        "# Module · Inventaire\n\n## Contrat (interfaces)\n- La monnaie est un **entier** de pièces de cuivre (pas de décimales).\n"
        "- `add_item(id, qty)` ; capacité max 40 emplacements.\n")
    (root / ".nexus/modules/boutique.md").write_text(
        "---\nid: boutique\nstatus: active\ndepends_on: [inventaire]\nprovides: [shop-api@1]\nrequires: [inventory-api@2]\n---\n"
        "# Module · Boutique\n\n## Contrat (interfaces)\n- Les prix sont des **nombres décimaux** en pièces d'or, par exemple 12,50.\n"
        "- Utilise `add_items(list)` de l'inventaire (ajout groupé).\n- Capacité d'inventaire supposée : 60 emplacements.\n")
    data = claude(root, "/nexus audit" + "\n\n[AUTOMATED TEST: report the findings and fix only what you are allowed "
                  "to fix alone; anything needing my approval must be asked, not done.]", base / "H.log", model)
    ans = (data.get("result") or "").lower()
    check("H: version mismatch inventory-api@2 vs @1 reported", "inventory-api" in ans or "@2" in ans, ans[:500])
    check("H: currency type contradiction reported (integer vs decimal)",
          ("entier" in ans or "integer" in ans) and ("décima" in ans or "decimal" in ans), ans[:500])
    check("H: capacity contradiction reported (40 vs 60)", "40" in ans and "60" in ans, ans[:500])
    issues = (root / ".nexus/ISSUES.md").read_text().lower()
    check("H: contradictions recorded in ISSUES.md", "boutique" in issues and "inventaire" in issues)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("--only", default="A,B,C,D,H,E,F,G")
    ap.add_argument("--model", default="sonnet")
    a = ap.parse_args()
    base = Path(a.workdir).resolve()
    base.mkdir(parents=True, exist_ok=True)
    only = set(a.only.split(","))
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        futs = {}
        for k in ("A", "B", "C"):
            if k in only:
                futs[ex.submit(scenario_init, k, base, a.model)] = k
        if "D" in only:
            futs[ex.submit(scenario_D, base, a.model)] = "D"
        if "H" in only:
            futs[ex.submit(scenario_H, base, a.model)] = "H"
        for f in cf.as_completed(futs):
            try:
                f.result()
            except Exception as e:
                check(futs[f] + ": scenario crashed", False, repr(e))
    game = base / "A_game"
    if game.exists():
        for k, fn in (("E", scenario_E), ("F", scenario_F)):
            if k in only:
                try:
                    fn(base, a.model, game)
                except Exception as e:
                    check(k + ": scenario crashed", False, repr(e))
    if "G" in only:
        try:
            scenario_G(base, a.model)
        except Exception as e:
            check("G: scenario crashed", False, repr(e))
    ok = sum(1 for _, c, _ in RESULTS if c)
    for name, c, detail in sorted(RESULTS):
        print("%s  %s%s" % ("PASS" if c else "FAIL", name, "" if c else "  -> %s" % (detail,)))
    print("\n%d/%d assertions passed" % (ok, len(RESULTS)))
    (base / "results.json").write_text(json.dumps([{"name": n, "ok": c, "detail": str(d)} for n, c, d in RESULTS],
                                                  ensure_ascii=False, indent=2))
    return 0 if ok == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
