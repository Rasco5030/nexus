"""Unit and integration tests for scripts/nexus.py (stdlib unittest, Python 3.9+).

Run:  python3 -m unittest discover -s tests -v     (from the repository root)
"""

import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CLI = REPO / "scripts" / "nexus.py"
TODAY = dt.date.today().isoformat()


def run(args, cwd=None, stdin=None, env=None):
    e = dict(os.environ)
    e.pop("CLAUDE_PROJECT_DIR", None)
    if env:
        e.update(env)
    return subprocess.run([sys.executable, str(CLI), *args], cwd=cwd, input=stdin,
                          capture_output=True, encoding="utf-8", env=e)


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                   env=dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                            GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t"))


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="nexus-test-"))

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def init(self, *extra, lang="en"):
        r = run(["init", "--root", str(self.dir), "--name", "Demo", "--lang", lang, *extra])
        self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def check(self):
        r = run(["check", "--root", str(self.dir), "--json"])
        return r.returncode, json.loads(r.stdout)

    def write(self, rel, text):
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def hook(self, event, payload):
        return run(["hook", event], stdin=json.dumps(dict(payload, cwd=str(self.dir))))


# --------------------------------------------------------------------------- init

class TestInit(Base):
    def test_fresh_init_creates_core_and_passes_check(self):
        self.init()
        for f in ("INDEX.md", "PROJECT.md", "STATE.md", "DECISIONS.md", "ISSUES.md",
                  "nexus.json", "bin/nexus.py", "decisions/_TEMPLATE.md", "modules/_TEMPLATE.md"):
            self.assertTrue((self.dir / ".nexus" / f).exists(), f)
        cm = (self.dir / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("<!-- NEXUS:BEGIN", cm)
        self.assertIn("@.nexus/STATE.md", cm)
        code, res = self.check()
        self.assertEqual(code, 0, res)
        self.assertEqual(res["errors"], [])

    def test_french_templates(self):
        self.init(lang="fr")
        state = (self.dir / ".nexus/STATE.md").read_text(encoding="utf-8")
        self.assertIn("## Prochaine action", state)
        self.assertIn("Mis à jour : " + TODAY, state)
        r = run(["status", "--root", str(self.dir)])
        self.assertIn("Next action: Terminer l'initialisation", r.stdout)
        self.assertNotIn("Aucune", r.stdout, "placeholder bullets must not count as items")

    def test_existing_claude_md_is_preserved_and_backed_up(self):
        original = "# My rules\n\nUse tabs.\n"
        self.write("CLAUDE.md", original)
        self.init()
        cm = (self.dir / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertTrue(cm.startswith(original.rstrip()))
        backups = list((self.dir / ".nexus/backups").rglob("CLAUDE.md"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(encoding="utf-8"), original)

    def test_dot_claude_claude_md_gets_relative_import(self):
        self.write(".claude/CLAUDE.md", "# rules\n")
        self.init()
        self.assertFalse((self.dir / "CLAUDE.md").exists())
        self.assertIn("@../.nexus/STATE.md", (self.dir / ".claude/CLAUDE.md").read_text(encoding="utf-8"))
        self.assertEqual(self.check()[0], 0)

    def test_settings_merge_keeps_existing_hooks_and_keys(self):
        existing = {"permissions": {"allow": ["Bash(npm test)"]},
                    "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "echo hi"}]}]}}
        self.write(".claude/settings.json", json.dumps(existing))
        self.init()
        s = json.loads((self.dir / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertEqual(s["permissions"], existing["permissions"])
        cmds = [h["command"] for g in s["hooks"]["SessionStart"] for h in g["hooks"]]
        self.assertIn("echo hi", cmds)
        self.assertTrue(any(".nexus/bin/nexus.py" in c for c in cmds))
        self.assertIn("PreCompact", s["hooks"])
        self.assertNotIn("Stop", s["hooks"], "Stop nudge is opt-in")

    def test_invalid_settings_json_is_never_touched(self):
        self.write(".claude/settings.json", "{not json")
        r = self.init()
        self.assertIn("SKIPPED", r.stdout)
        self.assertEqual((self.dir / ".claude/settings.json").read_text(encoding="utf-8"), "{not json")

    def test_idempotent_and_non_destructive_rerun(self):
        self.init("--one-liner", "first")
        (self.dir / ".nexus/STATE.md").write_text("# custom state\n_Last updated: 2026-01-01_\n", encoding="utf-8")
        cm_before = (self.dir / "CLAUDE.md").read_text(encoding="utf-8").replace("first", "customized one-liner")
        (self.dir / "CLAUDE.md").write_text(cm_before, encoding="utf-8")
        settings_before = (self.dir / ".claude/settings.json").read_text(encoding="utf-8")
        r = self.init("--one-liner", "second")
        self.assertIn("kept existing", r.stdout)
        self.assertEqual((self.dir / ".nexus/STATE.md").read_text(encoding="utf-8"), "# custom state\n_Last updated: 2026-01-01_\n")
        self.assertEqual((self.dir / "CLAUDE.md").read_text(encoding="utf-8"), cm_before, "customized block must be kept")
        self.assertEqual((self.dir / ".claude/settings.json").read_text(encoding="utf-8"), settings_before, "no duplicate hooks")

    def test_refresh_block_replaces_only_the_block(self):
        self.write("CLAUDE.md", "# Mine\n")
        self.init("--one-liner", "old")
        text = (self.dir / "CLAUDE.md").read_text(encoding="utf-8") + "\n## After\nkeep me\n"
        (self.dir / "CLAUDE.md").write_text(text, encoding="utf-8")
        self.init("--one-liner", "new", "--refresh-block")
        cm = (self.dir / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("# Mine", cm)
        self.assertIn("keep me", cm)
        self.assertIn("new", cm)
        self.assertEqual(cm.count("NEXUS:BEGIN"), 1)

    def test_stop_check_flag_and_no_hooks_flag(self):
        self.init("--stop-check")
        self.assertIn("Stop", json.loads((self.dir / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"])
        other = Path(tempfile.mkdtemp())
        try:
            run(["init", "--root", str(other), "--name", "X", "--no-hooks"])
            self.assertFalse((other / ".claude/settings.json").exists())
        finally:
            shutil.rmtree(other)


# --------------------------------------------------------------------------- hooks

class TestHooks(Base):
    def test_session_start_outputs_valid_compact_json(self):
        self.init()
        for source in ("startup", "resume", "clear", "compact"):
            r = self.hook("session-start", {"source": source})
            self.assertEqual(r.returncode, 0)
            out = json.loads(r.stdout)["hookSpecificOutput"]
            self.assertEqual(out["hookEventName"], "SessionStart")
            self.assertIn("[NEXUS] Demo", out["additionalContext"])
            self.assertLess(len(out["additionalContext"]), 10000)
            if source == "compact":
                self.assertIn("compacted", out["additionalContext"])

    def test_session_start_reports_pending_approvals_and_claims(self):
        self.init()
        st = self.dir / ".nexus/STATE.md"
        st.write_text(st.read_text(encoding="utf-8").replace("## Awaiting approval\n- _None._",
                                             "## Awaiting approval\n- D-0002: switch engine? asked " + TODAY), encoding="utf-8")
        self.write(".nexus/modules/combat.md", "---\nid: combat\nstatus: active\nclaimed_by: s1\nclaimed_at: %s\n---\n# c\n" % TODAY)
        ctx = json.loads(self.hook("session-start", {"source": "startup"}).stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("Awaiting user approval (1)", ctx)
        self.assertIn("D-0002", ctx)
        self.assertIn("combat → s1", ctx)

    def test_hooks_silent_outside_nexus_project(self):
        r = self.hook("session-start", {"source": "startup"})
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.strip(), "")

    def test_hook_never_fails_on_garbage_input(self):
        self.init()
        r = run(["hook", "session-start"], cwd=self.dir, stdin="not json")
        self.assertEqual(r.returncode, 0)

    def test_pre_compact_gives_summary_instructions(self):
        self.init()
        git(self.dir, "init", "-q")
        self.write("src/main.py", "print(1)\n")
        r = self.hook("pre-compact", {"trigger": "auto"})
        self.assertEqual(r.returncode, 0)
        self.assertIn("NOT YET SAVED", r.stdout)
        self.assertIn("src/main.py", r.stdout)

    def test_stop_nudges_once_per_batch_and_respects_stop_hook_active(self):
        self.init("--stop-check")
        git(self.dir, "init", "-q")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "init")
        old = time.time() - 100
        os.utime(self.dir / ".nexus/STATE.md", (old, old))
        self.write("src/a.py", "x=1\n")
        payload = {"session_id": "abc", "stop_hook_active": False}
        out = json.loads(self.hook("stop", payload).stdout)
        self.assertEqual(out["decision"], "block")
        self.assertIn("src/a.py", out["reason"])
        self.assertEqual(self.hook("stop", payload).stdout.strip(), "", "only once for the same changes")
        self.assertEqual(self.hook("stop", dict(payload, stop_hook_active=True)).stdout.strip(), "")
        # STATE updated after the change -> silent
        self.write("src/b.py", "y=2\n")
        time.sleep(0.05)
        (self.dir / ".nexus/STATE.md").touch()
        self.assertEqual(self.hook("stop", {"session_id": "zzz"}).stdout.strip(), "")

    def test_debug_log(self):
        self.init()
        run(["hook", "session-start"], stdin=json.dumps({"source": "compact", "cwd": str(self.dir)}),
            env={"NEXUS_DEBUG": "1"})
        log = (self.dir / ".nexus/.cache/hooks.log").read_text(encoding="utf-8")
        self.assertIn("session-start source=compact", log)


# --------------------------------------------------------------------------- check

class TestCheck(Base):
    def setUp(self):
        super().setUp()
        self.init()

    def errors(self):
        return " | ".join(self.check()[1]["errors"])

    def warnings(self):
        return " | ".join(self.check()[1]["warnings"])

    def add_decision(self, num, status="accepted", extra=""):
        self.write(".nexus/decisions/D-%04d-x.md" % num,
                   "# D-%04d · x\n\n- **Status:** %s %s\n" % (num, status, extra))

    def index(self, *rows):
        p = self.dir / ".nexus/DECISIONS.md"
        p.write_text(p.read_text(encoding="utf-8") + "".join("| D-%04d | %s | x | accepted | global |\n" % (n, TODAY) for n in rows), encoding="utf-8")

    def test_decision_register_consistency(self):
        self.add_decision(1)
        self.assertIn("not listed in DECISIONS.md", self.errors())
        self.index(1, 2)
        self.assertIn("D-0002 but", self.errors())
        self.add_decision(2, "superseded", "by D-0009")
        self.assertIn("D-0009, which does not exist", self.errors())
        self.add_decision(2, "superseded", "by D-0001")
        self.assertEqual(self.errors(), "")

    def test_french_decision_status(self):
        self.write(".nexus/decisions/D-0001-x.md", "# D-0001\n- **Statut :** acceptée\n")
        self.index(1)
        self.assertEqual(self.errors(), "")
        self.assertNotIn("unknown status", self.warnings())

    def test_module_dependency_and_interface_mismatch(self):
        self.write(".nexus/modules/inventory.md",
                   "---\nid: inventory\nstatus: active\nprovides: [inventory-api@1]\n---\n# inv\n")
        self.write(".nexus/modules/combat.md",
                   "---\nid: combat\nstatus: active\ndepends_on: [inventory, audio]\nrequires: [inventory-api@2, loot-api@1]\n---\n# c\n")
        err = self.errors()
        self.assertIn("depends on 'audio'", err)
        self.assertIn("interface mismatch: combat requires inventory-api@2 but inventory provides inventory-api@1", err)
        self.assertIn("'loot-api', which no module provides", err)

    def test_dependency_cycle(self):
        self.write(".nexus/modules/a.md", "---\nid: a\ndepends_on: [b]\n---\n")
        self.write(".nexus/modules/b.md", "---\nid: b\ndepends_on: [a]\n---\n")
        self.assertIn("dependency cycle", self.errors())

    def test_broken_link_and_secret_detection(self):
        p = self.dir / ".nexus/INDEX.md"
        p.write_text(p.read_text(encoding="utf-8") + "\nSee [spec](../docs/missing.md).\n", encoding="utf-8")
        self.write(".nexus/PROJECT.md", "# P\n_Last updated: %s_\napi_key = sk-abcdefghijklmnopqrstuvwxyz123\n" % TODAY)
        err = self.errors()
        self.assertIn("broken link", err)
        self.assertIn("possible secret", err)

    def test_state_budget_and_missing_date(self):
        self.write(".nexus/STATE.md", "# State\n" + "- line\n" * 130)
        self.assertIn("no 'Last updated", self.errors())
        self.assertIn("budget", self.warnings())

    def test_missing_block_and_core_file(self):
        (self.dir / "CLAUDE.md").write_text("# nothing\n", encoding="utf-8")
        (self.dir / ".nexus/ISSUES.md").unlink()
        err = self.errors()
        self.assertIn("no NEXUS block", err)
        self.assertIn("missing core file .nexus/ISSUES.md", err)

    def test_stale_state_vs_git(self):
        git(self.dir, "init", "-q")
        st = self.dir / ".nexus/STATE.md"
        st.write_text(st.read_text(encoding="utf-8").replace("Last updated: " + TODAY, "Last updated: 2020-01-01"), encoding="utf-8")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "x")
        self.assertIn("older than the last commit", self.warnings())
        status = run(["status", "--root", str(self.dir)]).stdout
        self.assertIn("WARNING: STATE.md is older than the last commit", status)

    def test_same_day_drift_detected_by_commit_count(self):
        git(self.dir, "init", "-q")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "init")
        self.write("src/app.py", "print(1)\n")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "work")
        self.assertIn("not updated in the last 1 commit(s)", self.warnings())
        self.assertIn("1 commit(s) outside .nexus/", run(["status", "--root", str(self.dir)]).stdout)
        st = self.dir / ".nexus/STATE.md"
        st.write_text(st.read_text() + "\n- updated\n")
        self.assertNotIn("commit(s)", self.warnings())  # STATE being updated: no nag

    def test_register_status_and_pending_approval_consistency(self):
        self.add_decision(1, "proposed")
        self.index(1)  # register row says accepted
        w = self.warnings()
        self.assertIn("status 'accepted' in DECISIONS.md but 'proposed'", w)
        self.assertIn("D-0001 is proposed but not listed under 'Awaiting approval'", w)
        st = self.dir / ".nexus/STATE.md"
        st.write_text(st.read_text().replace("## Awaiting approval\n- _None._",
                                             "## Awaiting approval\n- D-0001: engine?"))
        self.assertNotIn("Awaiting approval", self.warnings())

    def test_project_copy_of_cli_works_standalone(self):
        r = subprocess.run([sys.executable, str(self.dir / ".nexus/bin/nexus.py"), "check"],
                           cwd=self.dir, capture_output=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # root discovery from a subdirectory
        (self.dir / "src/deep").mkdir(parents=True)
        r = subprocess.run([sys.executable, str(self.dir / ".nexus/bin/nexus.py"), "status", "--short"],
                           cwd=self.dir / "src/deep", capture_output=True, encoding="utf-8")
        self.assertIn("[NEXUS] Demo", r.stdout)

    def test_missing_local_cli_is_an_error_only_when_hooks_use_it(self):
        (self.dir / ".nexus/bin/nexus.py").unlink()
        self.assertIn(".nexus/bin/nexus.py missing (hooks will fail)", self.errors())
        (self.dir / ".claude/settings.json").unlink()
        self.assertEqual(self.errors(), "")
        self.assertIn(".nexus/bin/nexus.py missing", self.warnings())


# --------------------------------------------------------------------------- examples

class TestExamples(unittest.TestCase):
    def test_examples_pass_check(self):
        examples = [d for d in (REPO / "examples").iterdir() if (d / ".nexus").is_dir()]
        self.assertTrue(examples)
        for ex in examples:
            with self.subTest(example=ex.name):
                r = run(["check", "--root", str(ex)])
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
