"""Pruebas sin escrituras Git ni GitHub. Las de Docker requieren activación explícita."""

import argparse
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("planner", Path(__file__).with_name("planner_git.py"))
planner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(planner)

checks_spec = importlib.util.spec_from_file_location("checks", Path(__file__).with_name("run_checks.py"))
checks = importlib.util.module_from_spec(checks_spec)
checks_spec.loader.exec_module(checks)

TASK = "tasks/TASK-12.md"
SPEC = "c" * 40
HEAD = "a" * 40
BASE = "b" * 40
DOC = "README.md"


def raw(path=DOC, status="M", mode="100644"):
    return f":100644 {mode} abc def {status}\0{path}\0"


class VersionsTest(unittest.TestCase):
    def test_pins(self):
        root = Path(__file__).resolve().parents[1]
        recipe = (root / ".opencode/Dockerfile.checks").read_text(encoding="utf-8")
        ci = (root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        deps = (root / "requirements.txt").read_text(encoding="utf-8")
        python, pytest, ruff = checks.VERSIONS
        self.assertEqual(re.findall(r"(?m)^FROM python:([0-9.]+)-slim$", recipe), [python])
        self.assertEqual(re.findall(r"""python-version:\s*['"]?([0-9.]+)""", ci), [python, python])
        for name, source, version in (("pytest", deps, pytest), ("ruff", ci, ruff)):
            for text in (source, recipe):
                with self.subTest(package=name):
                    self.assertEqual(re.findall(rf"\b{name}==([^\s]+)", text), [version])
        self.assertIn("-r requirements.txt", ci)
        for package in ("numpy", "pandas", "matplotlib", "matplotlib-inline"):
            pin = next(line for line in deps.splitlines() if line.startswith(package + "=="))
            self.assertIn(pin, recipe)
            self.assertIn(f'("{package}", "{pin.split("==")[1]}")', checks.START)


class IssueTest(unittest.TestCase):
    """Prueba el CLI completo hasta la frontera con gh, sin conexión ni escrituras Git."""

    api = ("gh", "api", "--hostname", "github.com")
    endpoint = "repos/ErnesGS/MiInflacion/issues"
    link = "https://github.com/ErnesGS/MiInflacion/issues/12"
    target = json.dumps({"number": 12, "html_url": link})

    def setUp(self):
        self.run = self.enterContext(patch.object(planner, "run"))
        self.enterContext(patch.object(planner, "git", side_effect=AssertionError))

    def invoke(self, command, *args):
        with (patch.object(sys, "argv", ["planner_git.py", command, "--", *args]),
              redirect_stdout(io.StringIO()) as output):
            planner.execute(planner.parse_arguments())
        return output.getvalue().strip()

    def test_create(self):
        self.run.return_value = self.target
        body = r"## Objetivo\n\n- `IPC` y \u0022SQL\u0022\n- L\u0027índex, $x & C:\\datos"
        self.assertEqual(self.invoke("issue-create", "Inflación", body), self.link)
        payload = {"body": "## Objetivo\n\n- `IPC` y \"SQL\"\n- L'índex, $x & C:\\datos", "title": "Inflación"}
        self.run.assert_called_once_with(*self.api, "--method", "POST", self.endpoint, "--input", "-",
                                         input_text=json.dumps(payload), capture=True)

    def test_comment(self):
        link = self.link + "#issuecomment-34"
        self.run.side_effect = [self.target, json.dumps({"html_url": link})]
        body = "--repo otro/proyecto; $(texto)"
        self.assertEqual(self.invoke("issue-comment", "12", body), link)
        self.assertEqual(self.run.call_count, 2)
        self.assertEqual(self.run.call_args_list[0].args, (*self.api, self.endpoint + "/12"))
        self.run.assert_called_with(*self.api, "--method", "POST", self.endpoint + "/12/comments",
                                    "--input", "-", input_text=json.dumps({"body": body}), capture=True)

    def test_invalid_input(self):
        for command, args in [
            ("issue-create", (" ", "texto")), ("issue-create", ("Título", r"\n ")),
            ("issue-create", (r"Dos\nlíneas", "texto")), ("issue-comment", ("12", "")),
            ("issue-comment", ("12", r"\u0000")), ("issue-create", ("Título", r"\q")),
            *(("issue-comment", (number, "texto")) for number in ("0", "-1", "1/2", "12 --web")),
        ]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.invoke(command, *args)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.invoke("issue-create", "Título", "texto", "--repo", "otro/proyecto")
        self.run.assert_not_called()

    def test_comment_requires_issue(self):
        for change in ({"pull_request": {}}, {"number": 3}, {"html_url": self.link + "3"}, {"html_url": None}):
            self.run.reset_mock()
            self.run.return_value = json.dumps(json.loads(self.target) | change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.invoke("issue-comment", "12", "Inicio")
            self.run.assert_called_once_with(*self.api, self.endpoint + "/12", capture=True)

    def test_uncertain_publication(self):
        for reply in ("", "{}", json.dumps({"html_url": "https://example.invalid/12"}),
                      subprocess.CalledProcessError(1, "gh")):
            self.run.reset_mock()
            self.run.side_effect = [reply]
            with self.subTest(reply=reply), self.assertRaisesRegex(ValueError, "sin confirmar"):
                self.invoke("issue-create", "Título", "Descripción")
            self.run.assert_called_once()
        self.run.reset_mock()
        self.run.side_effect = [self.target, self.target]
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
            self.invoke("issue-comment", "12", "Inicio")
        self.assertEqual(self.run.call_count, 2)


class PlannerTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.branch = "issue-12-doc"
        self.initial = raw(TASK, "A")
        self.temp_calls = []
        self.history = None
        self.status = ""
        self.task = self.root / TASK
        self.task.parent.mkdir()
        self.approve([DOC])
        (self.root / DOC).write_text("demo")
        self.index = self.net = self.change = raw()
        self.remote = HEAD
        self.local_head = HEAD
        self.origin = planner.ORIGIN_URL
        self.writes = []
        self.enterContext(patch.object(planner, "ROOT", self.root))
        self.enterContext(patch.object(planner, "git", side_effect=self.git))
        self.gh = self.enterContext(patch.object(planner, "gh", return_value="[]"))
        self.enterContext(patch.object(planner, "run", side_effect=AssertionError))

    def approve(self, paths, revision="R1"):
        self.text = (
            f"# TASK-12 — Documento\nIssue: #12\n\n## 1. Especificación\nRevisión: {revision}\n"
            f"Rama Git: {self.branch}\nBase Git: {BASE}\nRutas Git: {json.dumps(paths)}\n"
            "### Petición y objetivo\nActualizar documentación.\n"
            "### Criterios de aceptación\n| `AC-01` | Verificar texto | Lectura |\n"
            "## 2. Aprobación de la especificación\nPersona: Ana\nFecha: 2026-12-20\n"
            f"Revisión aprobada: {revision}\nReferencia a la aprobación: Conversación 1\n"
            "## 3. Resultado de implementación\nPendiente.\n"
        )
        self.task.write_text(self.text, encoding="utf-8")
        self.committed = self.text
        self.original = self.text

    def git(self, *args, capture=False, index=None):
        """Doble sin subprocesos. La rama solo avanza tras validar el candidato."""
        if index:
            self.assertFalse(Path(index).is_relative_to(self.root))
            self.temp_calls.append(args)
        if args[0] == "write-tree":
            return "e" * 40
        if args[0] == "commit-tree":
            self.assertEqual(args[2:5], ("-p", BASE, "--no-gpg-sign"))
            self.writes.append(args)
            return SPEC
        if not capture:
            self.writes.append(args)
            if args[0] == "update-ref":
                self.assertEqual(args[-3:], (f"refs/heads/{self.branch}", SPEC, BASE))
                self.local_head = SPEC
            if args[0] == "update-index":
                self.status = ""
            return
        if args[0] == "show":
            if args[1] == f"{SPEC}:{TASK}":
                return self.original
            if args[1] == f"{HEAD}:{TASK}":
                return self.committed
            return self.text
        if args[0] == "diff":
            if "--cached" in args:
                return self.index
            if args[-2] == SPEC:
                return self.initial
            return self.net if args[-3] == BASE else self.change
        if args[0] == "rev-parse":
            if "--git-path" in args:
                return str(self.root / args[-1])
            if args[-1].endswith(":" + TASK):
                return "d" * 40
            return self.local_head
        if args[0] == "rev-list":
            if self.branch.endswith("-cierre"):
                return f"{HEAD} {BASE}"
            if self.history is not None:
                return self.history
            commits = f"{SPEC} {BASE}"
            return commits if args[-1].endswith(SPEC) else commits + f"\n{HEAD} {SPEC}"
        return {
            "symbolic-ref": self.branch, "--no-optional-locks": self.status,
            "remote": self.origin, "merge-base": BASE,
            "ls-remote": f"{self.remote}\trefs/heads/{self.branch}", "log": "Resumen",
            "--literal-pathspecs": args[-1] + "\0",
        }[args[0]]

    def pending(self):
        self.local_head = BASE
        self.status = f"?? {TASK}\0"
        self.index = ""
        return planner.scope(self.branch, preview=True).token

    def register(self, token):
        with redirect_stdout(io.StringIO()) as output:
            planner.execute(argparse.Namespace(command="commit-spec", token=token))
        self.assertEqual(json.loads(output.getvalue())["commit"], SPEC)

    def test_template_and_historical_sections(self):
        tasks = Path(__file__).resolve().parents[1] / "tasks"
        for name in ("TASK-1.md", "TASK-5.md", "TASK-7.md"):
            sections = planner.protected_sections((tasks / name).read_text(encoding="utf-8"))
            self.assertTrue(all(sections))
        template = (tasks / "_template.md").read_text(encoding="utf-8")
        values = {"XXX": "12", "issue-12-descripcion": self.branch, "<nombre>": "Ana",
                  "<AAAA-MM-DD>": "2026-12-20", "<SHA completo del commit de partida>": BASE,
                  "<referencia verificable a la aprobación explícita en la conversación>": "Sesión 1",
                  "Enlaza la petición original y describe el resultado que debe obtenerse.": "Actualizar la guía.",
                  "Describe un resultado observable.": "Enlaces válidos."}
        for source, value in values.items():
            template = template.replace(source, value)
        self.text = self.original = template
        self.task.write_text(template, encoding="utf-8")
        self.register(self.pending())

    def test_registration_and_resume(self):
        token = self.pending()
        self.register(token)
        self.assertEqual([cmd[0] for cmd in self.writes],
                         ["read-tree", "--literal-pathspecs", "commit-tree", "update-ref", "update-index"])
        self.assertEqual(self.temp_calls[1], ("--literal-pathspecs", "add", "--", TASK))
        self.assertIn("TASK-12 R1", self.writes[2][-1])
        self.assertEqual(planner.scope(self.branch).registered, SPEC)
        with self.assertRaises(ValueError):
            planner.commit_specification(token)
        self.assertEqual(self.local_head, SPEC)
        self.assertFalse(list(self.root.rglob("*.sha256")))
        self.gh.assert_not_called()

    def test_scope_and_cli(self):
        token = self.pending()
        with redirect_stdout(io.StringIO()) as output:
            planner.execute(argparse.Namespace(command="scope"))
        pending = json.loads(output.getvalue())
        self.assertIsNone(pending["spec_commit"])
        self.assertEqual(pending["token"], token)
        with patch.object(sys, "argv", ["planner_git.py", "commit-spec", token]):
            self.assertEqual(planner.parse_arguments().token, token)
        with (patch.object(sys, "argv", ["planner_git.py", "commit-spec", token, DOC]),
              redirect_stderr(io.StringIO()), self.assertRaises(SystemExit)):
            planner.parse_arguments()
        self.assertFalse(self.writes)

    def test_no_registration_no_ordinary_operations(self):
        self.pending()
        self.status = ""  # Aísla la ausencia de registro del control de limpieza al publicar.
        for operation in (lambda: planner.stage_paths([TASK]), lambda: planner.commit("Inicio"),
                          planner.publish, planner.create_pr,
                          lambda: planner.execute(argparse.Namespace(command="branch-diff"))):
            with self.assertRaisesRegex(ValueError, "Falta el commit"):
                operation()
        self.assertFalse(self.writes)
        self.gh.assert_not_called()

    def test_invalid_registration(self):
        token = self.pending()
        for before, after in (("Persona: Ana", "Persona: Pendiente."), ("2026-12-20", "2026-02-30"),
                              ("Conversación 1", "<referencia>"), ("Revisión aprobada: R1", "Revisión aprobada: R2"),
                              ("## 2.", "## 3."), ("# TASK-12", "# TASK-13"), ("Issue: #12", "Issue: #11"),
                              ("Actualizar documentación.", ""), ("Verificar texto", ""),
                              (BASE, HEAD), ("AC-01", "AC-XY"), (DOC, "AGENTS.md")):
            content = self.text.replace(before, after)
            self.task.write_text(content, encoding="utf-8")
            with self.subTest(field=before), self.assertRaises(ValueError):
                planner.commit_specification(planner.fingerprint(self.branch, BASE, self.task.read_bytes()))
        self.task.write_text(self.text + "Seguimiento nuevo", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "huella"):
            planner.commit_specification(token)
        for arg in ("", "a" * 63, "g" * 64, "a" * 64 + " --all"):
            with self.assertRaises(ValueError):
                planner.commit_specification(arg)
        for branch in ("main", "issue-12-cierre", "issue-13-doc", "issue-12-otra"):
            self.branch = branch
            with self.assertRaises((ValueError, FileNotFoundError)):
                planner.commit_specification(token)
        self.assertFalse(self.writes)

    def test_other_changes_and_index(self):
        token = self.pending()
        self.index = raw()
        with self.assertRaises(ValueError):
            planner.commit_specification(token)
        self.index = ""
        for status in ("", f"A  {TASK}\0", f"?? {TASK}\0?? other\0", f" M {DOC}\0?? {TASK}\0"):
            self.status = status
            with self.assertRaises(ValueError):
                planner.commit_specification(token)
        self.assertFalse(self.writes)

    def test_candidate_mismatch(self):
        token = self.pending()
        self.text += "Filtro inesperado"
        with self.assertRaisesRegex(ValueError, "transformó"):
            planner.commit_specification(token)
        self.assertFalse(any(c[0] in {"update-ref", "update-index"} for c in self.writes))
        self.assertEqual(self.local_head, BASE)

    def test_changed_during_registration(self):
        token = self.pending()

        def change(*args, **kwargs):
            if args[0] == "commit-tree":
                self.task.write_text(self.text + "Cambio concurrente", encoding="utf-8")
            return self.git(*args, **kwargs)

        with (patch.object(planner, "git", side_effect=change),
              self.assertRaisesRegex(ValueError, "cambió durante")):
            planner.commit_specification(token)
        self.assertEqual(self.local_head, BASE)
        self.assertFalse(any(c[0] in {"update-ref", "update-index"} for c in self.writes))

    def test_invalid_candidate_parent(self):
        token = self.pending()
        self.history = f"{SPEC} {BASE} {HEAD}"
        with self.assertRaisesRegex(ValueError, "lineal"):
            planner.commit_specification(token)
        self.assertEqual(self.local_head, BASE)

    def test_history_and_first_commit(self):
        for initial in (raw(), raw(TASK) + raw(), raw(TASK, "D"), ""):
            self.initial = initial
            with self.assertRaises(ValueError):
                planner.scope(self.branch)
        self.initial = raw(TASK)
        for self.history in ("", f"{SPEC} {HEAD}", f"{HEAD} {BASE} {SPEC}", f"{SPEC} {BASE}"):
            with self.assertRaises(ValueError):
                planner.publish()
        self.assertFalse(self.writes)

    def test_protection_and_reverted_edit(self):
        for before, after in (("Ana", "Luis"), ("AC-01", "AC-02"), ("Conversación 1", "Otra"),
                              (DOC, "docs/proyecto.md")):
            self.task.write_text(self.text.replace(before, after), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "alteró"):
                planner.stage_paths([TASK])
        self.task.write_text(self.text + "Resultado verificado", encoding="utf-8")
        self.assertEqual(planner.scope(self.branch).registered, SPEC)
        # Una alteración intermedia sigue siendo inválida aunque el diff neto sea correcto.
        middle = "f" * 40
        self.history = f"{SPEC} {BASE}\n{middle} {SPEC}\n{HEAD} {middle}"
        self.change = raw(TASK)
        self.text = self.original.replace("Ana", "Luis")
        with self.assertRaisesRegex(ValueError, "alteró"):
            planner.publish()
        self.assertFalse(self.writes)

    def test_base_and_revisions(self):
        self.task.write_text(self.text.replace(BASE, HEAD), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "base"):
            planner.stage_paths([DOC])
        for bad in ("", "HEAD", BASE[:8], "a" * 41):
            with self.assertRaises(ValueError):
                planner.approved_base(f"Base Git: {bad}")
        self.task.write_text(self.text.replace("R1", "R2"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "rama nueva"):
            planner.stage_paths([DOC])
        self.assertFalse(self.writes)
        self.branch = "issue-12-doc-r2"
        self.approve([DOC], "R2")
        self.register(self.pending())
        planner.stage_paths([DOC])
        self.index = raw()
        planner.commit("Implementación R2")
        self.local_head = HEAD
        planner.publish()
        with patch.object(planner, "display_diff") as display:
            planner.execute(argparse.Namespace(command="branch-diff"))
            display.assert_called_once_with(f"{BASE}...HEAD")

    def test_historical_close(self):
        self.branch = "issue-12-cierre"
        self.local_head = BASE
        self.text = "## 1. Especificación R1\nOriginal\n## 2. Aprobación\nAna\n## 3. Resultado\n"
        self.task.write_text(self.text, encoding="utf-8")
        self.index = ""
        planner.stage_paths([TASK])
        for word in ("Original", "Ana"):
            self.task.write_text(self.text.replace(word, "Cambio"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "cierre"):
                planner.stage_paths([TASK])

    def test_draft_only(self):
        pr = {"headRefName": self.branch, "baseRefName": "main", "isDraft": True, "isCrossRepository": False}
        for override in ({"isDraft": False}, {"baseRefName": "dev"}, {"isCrossRepository": True}):
            self.gh.return_value = json.dumps([pr | override])
            with self.assertRaises(ValueError):
                planner.publish()
        self.assertFalse(self.writes)
        self.gh.return_value = json.dumps([pr])
        planner.publish()

    def test_ci_identity(self):
        merge = "c" * 40
        link = f"https://{planner.REPOSITORY}/actions/runs/99/job/"
        checks = [{"name": name, "detailsUrl": link + str(i), "status": "COMPLETED", "conclusion": "SUCCESS"}
                  for i, name in enumerate(("Pytest", "Ruff"), 1)]
        pr = {"number": 7, "state": "OPEN", "isDraft": True, "baseRefName": "main", "baseRefOid": BASE,
              "headRefName": self.branch, "headRefOid": HEAD, "isCrossRepository": False,
              "potentialMergeCommit": {"oid": merge}, "statusCheckRollup": checks}
        repo = {"full_name": "ErnesGS/MiInflacion"}
        linked = {"number": 7, "head": {"ref": self.branch, "sha": HEAD}, "base": {"ref": "main"}}
        run = {"id": 99, "head_sha": HEAD, "repository": repo, "head_repository": repo,
               "pull_requests": [linked],
               "event": "pull_request", "path": ".github/workflows/ci.yml", "head_branch": self.branch,
               "status": "completed", "conclusion": "success", "run_attempt": 1}

        def verify(change=None, execution=None):
            self.gh.return_value = json.dumps(pr | (change or {}))
            with patch.object(planner, "run", return_value=json.dumps(run | (execution or {}))) as api:
                report = planner.verify_ci(self.branch, "7", "99", HEAD)
                api.assert_called_once_with("gh", "api", "--hostname", "github.com",
                                            "repos/ErnesGS/MiInflacion/actions/runs/99", capture=True)
                return report["result"]

        self.assertEqual(verify(), "PASSED")
        self.assertEqual(verify({"state": "MERGED", "isDraft": False}), "PASSED")
        self.assertEqual(verify(execution={"head_sha": merge}), "PASSED")
        self.assertEqual(verify(execution={"status": "in_progress"}), "REVIEWING")
        for status, jobs in (("queued", []), ("in_progress", checks[:1])):
            self.assertEqual(verify({"statusCheckRollup": jobs}, {"status": status}), "REVIEWING")
        waiting = checks[0] | {"detailsUrl": None, "status": "QUEUED"}
        self.assertEqual(verify({"statusCheckRollup": [waiting]}, {"status": "queued"}), "REVIEWING")
        with self.assertRaises(ValueError):
            verify({"statusCheckRollup": [checks[0] | {"detailsUrl": "old"}]}, {"status": "queued"})
        for base in (BASE, HEAD):
            execution = {"pull_requests": [linked | {"base": {"ref": "main", "sha": base}}]}
            if base == BASE:
                self.assertEqual(verify(execution=execution), "PASSED")
            else:
                with self.assertRaisesRegex(ValueError, "base"):
                    verify(execution=execution)
        with self.assertRaisesRegex(ValueError, "desconocido"):
            verify(execution={"status": "unknown"})
        self.assertEqual(verify({"statusCheckRollup": [checks[0] | {"status": "QUEUED"}, checks[1]]}),
                         "REVIEWING")
        self.assertEqual(verify(execution={"conclusion": "failure"}), "FAILED")
        for change in ({"headRefOid": BASE}, {"headRefName": "issue-9-b"}, {"baseRefName": "dev"},
                       {"isCrossRepository": True}, {"state": "CLOSED"}, {"number": 2},
                       {"statusCheckRollup": checks[:1]}, {"statusCheckRollup": checks * 2},
                       {"statusCheckRollup": [checks[0] | {"detailsUrl": "old"}, checks[1]]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify(change)
        for change in ({"pull_requests": []}, {"pull_requests": [linked | {"number": 99}]},
                       {"head_sha": BASE}, {"event": "push"}, {"id": 8}, {"path": "other"},
                       {"repository": {"full_name": "other/project"}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify(execution=change)
        checks[0]["conclusion"] = "FAILURE"
        self.assertEqual(verify(), "FAILED")

    def test_ci_wait_is_distinct_from_docker_error(self):
        args = argparse.Namespace(command="verify-ci", branch=self.branch, number="7", run_id="99", head=HEAD)
        with (patch.object(planner, "verify_ci", return_value={"result": "REVIEWING"}),
              redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as exc):
            planner.execute(args)
        self.assertEqual(exc.exception.code, 8)
        self.assertFalse(self.writes)

    def test_normal(self):
        planner.stage_paths([DOC])
        planner.commit("Mensaje")
        planner.publish()
        planner.create_pr()
        self.assertEqual(self.writes[0], ("--literal-pathspecs", "add", "--", DOC))
        self.assertEqual(self.writes[1][0], "commit")
        self.assertEqual(self.writes[2][-1], f"{HEAD}:refs/heads/{self.branch}")
        self.assertIn("--draft", self.gh.call_args.args)
        self.assertIn(SPEC, self.gh.call_args.args[-1])

    def test_paths(self):
        for path in ["--all", ".", ":(glob)**", "../README.md", "C:/file", "docs/proyecto.md",
                     ".opencode/planner_git.py", "tasks/TASK-2.md", "data/raw/file"]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                planner.stage_paths([path])
        self.assertFalse(self.writes)

    def test_protected_even_if_in_task(self):
        for path in ["AGENTS.md", "opencode.jsonc", ".git/config", ".github/workflows/ci.yml",
                     "docs/harness.md", "docs/harness-historial.md", "docs/harness-referencia.md",
                     "tests/test_ipc_silver.py", "tests/test_IPC_SILVER.py",
                     "tasks/_template.md", "docs/workflow.md", ".env", "tests/test_a/b.py"]:
            self.approve([path])
            with self.subTest(path=path), self.assertRaises(ValueError):
                planner.stage_paths([path])
        self.assertFalse(self.writes)

    def test_index_protected_approval(self):
        self.text = self.original.replace("Ana", "Luis")
        self.index = raw(TASK)
        for action in (lambda: planner.stage_paths([DOC]), lambda: planner.commit("Cambio")):
            with self.assertRaisesRegex(ValueError, "alteró"):
                action()
        self.assertFalse(self.writes)

    def test_index_and_history(self):
        for change in [raw("foreign", "D") + raw(DOC, "A"), raw("docs/roadmap.md"),
                       raw("AGENTS.md", "A"), raw(DOC, "T"), raw(DOC, mode="120000"),
                       raw(TASK, "D"), raw(DOC, "U")]:
            with self.subTest(change=change):
                self.index = self.change = change
                for operation in (lambda: planner.stage_paths([DOC]), lambda: planner.commit("X"),
                                  planner.publish, planner.create_pr):
                    with self.assertRaises(ValueError):
                        operation()
        self.assertFalse(self.writes)
        self.gh.assert_not_called()

    def test_rename_and_deletion(self):
        self.approve([DOC, "data/README.md"])
        self.index = raw("data/README.md", "D", "000000") + raw(DOC, "A")
        planner.stage_paths(["data/README.md", DOC])
        planner.commit("Renombrar")

    def test_close(self):
        self.branch = "issue-12-cierre"
        self.change = raw(TASK)
        for change in [raw(TASK, "A"), raw(TASK, "D"), raw(), raw(TASK) + raw()]:
            self.index = self.net = change
            for operation in (lambda: planner.stage_paths([TASK]), lambda: planner.commit("X"),
                              planner.publish, planner.create_pr):
                with self.assertRaises(ValueError):
                    operation()
        self.assertFalse(self.writes)
        self.index = self.change = self.net = raw(TASK)
        planner.stage_paths([TASK])
        planner.commit("Cerrar")
        planner.publish()
        planner.create_pr()

    def test_no_session_access(self):
        for command in ("session", "session-messages"):
            with (patch.object(sys, "argv", ["planner_git.py", command]), redirect_stderr(io.StringIO()),
                  self.assertRaises(SystemExit) as exc):
                planner.parse_arguments()
            self.assertEqual(exc.exception.code, 2)

    def test_github_queries(self):
        for command in ("issue-view", "pr-view", "pr-checks"):
            planner.execute(argparse.Namespace(command=command, number="12"))
            args = self.gh.call_args.args
            self.assertEqual(args[:4], (command.split("-")[0], "view", "12", "--json"))
            fields = args[4].split(",")
            if command == "pr-checks":
                self.assertIn("statusCheckRollup", fields)
            else:
                self.assertTrue({"number", "body", "title", "comments", "url"} <= set(fields))

    def test_review_identity(self):
        # La misma prueba pasa de nueva a registrada y se actualiza el seguimiento.
        before = {"branch": self.branch, "head": SPEC, "files": {TASK: "old", DOC: "one"},
                  "modes": {TASK: 0o644}, "untracked": [DOC], "index": "before"}
        after = dict(before, head=HEAD, files={TASK: "new", DOC: "one"}, untracked=[],
                     modes={TASK: 0o644, DOC: 0o644}, index="after")

        def digest(manifest):
            with patch.object(checks.runpy, "run_path", return_value=vars(planner)):
                return checks.review_identity(manifest)["review_sha256"]

        self.local_head = SPEC
        expected = digest(before)
        self.local_head = HEAD
        self.assertEqual(digest(after), expected)
        for override in ({"files": {DOC: "two", TASK: "new"}}, {"files": {TASK: "new"}},
                         {"files": after["files"] | {"tests/test_x.py": "new"}},
                         {"modes": {DOC: 0o755}}, {"branch": "main"}):
            self.assertNotEqual(digest(after | override), expected)
        with self.assertRaises(ValueError):
            digest(before)
        self.task.write_text(self.text.replace("Persona: Ana", "Persona: Luis"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "alteró"):
            digest(after)

    def test_bad_arguments(self):
        for command, field, invalid in [
            ("pr-close", "number", "--help"), ("pr-view", "number", "1 --web"),
            ("branch-new", "branch", "issue-1-x --force"), ("branch-switch", "branch", "-"),
            ("diff", "base", "HEAD~2"),
        ]:
            args = argparse.Namespace(command=command, head=HEAD)
            setattr(args, field, invalid)
            with self.subTest(command=command), self.assertRaises(ValueError):
                planner.execute(args)
        self.assertFalse(self.writes)
        self.gh.assert_not_called()

    def test_operations(self):
        for command in ["issue-list", "issue-view", "pr-list", "pr-checks", "pr-view",
                        "pr-integration", "run-list", "run-view"]:
            planner.execute(argparse.Namespace(command=command, number="12"))
            self.assertEqual(self.gh.call_args.args[0], command.split("-")[0])
        for command in ["fetch-main", "branch-new", "branch-switch"]:
            planner.execute(argparse.Namespace(command=command, branch=self.branch))
        self.assertEqual([args[0] for args in self.writes], ["fetch", "switch", "switch"])
        self.gh.return_value = json.dumps({"baseRefName": "main", "headRefName": self.branch,
                                           "isCrossRepository": False, "state": "OPEN"})
        planner.close_pr("12")
        self.gh.assert_called_with("pr", "close", "12")
        self.gh.return_value = "{}"
        with self.assertRaises(ValueError):
            planner.close_pr("12")

    def test_merge_and_message(self):
        with self.assertRaises(ValueError):
            planner.commit("asunto\n--amend")
        (self.root / "MERGE_HEAD").touch()
        with self.assertRaises(ValueError):
            planner.commit("X")
        self.assertFalse(self.writes)

    def test_remote_and_branch(self):
        self.remote = BASE
        with self.assertRaises(ValueError):
            planner.create_pr()
        self.origin = "https://example.invalid"
        with self.assertRaises(ValueError):
            planner.publish()
        for branch in ["main", "-f", "issue-0-test", "issue-1-a:main"]:
            self.branch = branch
            with self.assertRaises(ValueError):
                planner.commit("X")
        self.assertFalse(self.writes)
        self.gh.assert_not_called()


class NotebookTest(unittest.TestCase):
    def test_cells(self):
        spec = importlib.util.spec_from_file_location("cells", Path(__file__).with_name("notebook_checks.py"))
        cells = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cells)
        cells.ROOT = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for folder, factor in (("notebooks", 3), ("baseline", 2)):
            path = cells.ROOT / folder / cells.NOTEBOOK
            path.parent.mkdir()
            code = [{"id": "multiply", "cell_type": "code", "source": [f"x *= {factor}"]},
                    {"id": "add", "cell_type": "code", "source": "x += 1"},
                    {"id": "fail", "cell_type": "code", "source": "raise RuntimeError('demo')"}]
            path.write_text(json.dumps({"cells": code}))
        for base, expected in ((True, 6), (False, 9)):
            result = cells.ejecutar_celdas(["add", "multiply"], base=base, parametros={"x": 2})
            self.assertEqual(result["x"], expected)
        with self.assertRaises(NameError):
            cells.ejecutar_celdas(["add"])
        with self.assertRaises(RuntimeError):
            cells.ejecutar_celdas(["fail"])
        for ids in ([], ["missing"]):
            with self.assertRaises(ValueError):
                cells.ejecutar_celdas(ids)
        path.write_text(json.dumps({"cells": code + code}))
        with self.assertRaisesRegex(ValueError, "duplicado"):
            cells.ejecutar_celdas(["add"], base=True)

    def test_reference(self):
        branch = "issue-12-doc"
        task = f"## 1. Plan\nBase Git: {BASE}\nRama Git: {branch}\n## 2. Aprobación\nSí\n## 3. Fin"
        with patch.object(checks, "git", side_effect=[BASE, task, "100644 blob abc", "demo"]):
            reference, data = checks.notebook_reference(branch, HEAD, pr_base=BASE)
        self.assertEqual(reference, {"commit": BASE, "sha256": hashlib.sha256(data).hexdigest()})
        with patch.object(checks, "git", side_effect=[HEAD, task]), self.assertRaises(ValueError):
            checks.notebook_reference(branch, HEAD, pr_base=BASE)
        with patch.object(checks, "git", side_effect=[BASE, "120000 blob abc"]), self.assertRaises(ValueError):
            checks.notebook_reference("main", HEAD)


class ChecksTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(checks, "ROOT", self.root))
        self.path = "tests/test_demo.py"
        (self.root / "tests").mkdir()
        (self.root / self.path).write_text("def test_demo(): pass")
        self.enterContext(patch.object(checks, "git", side_effect=self.git))

    def git(self, *args):
        # La prueba nueva no está en el índice. La baja existía en HEAD.
        return {
            "--show-toplevel": str(self.root), "--verify": HEAD, "--show-current": "main",
            "--unmerged": "", "--stage": "100755 abc 0\told.py\0",
            "--deleted": "old.py\0", "--others": self.path + "\0",
            "-r": "old.py\0",
        }[args[1]]

    def test_combined(self):
        silver = self.root / "data/silver/sample.csv"
        silver.parent.mkdir(parents=True)
        silver.write_text("demo")
        manifest = checks.snapshot()
        manifest["files"]["data/silver/sample.csv"] = "d" * 64
        output = io.StringIO()
        with (patch.object(checks, "docker_client"), patch.object(checks, "checked_image", return_value="img"),
              patch.object(checks, "snapshot", return_value=manifest),
              patch.object(checks, "run_container", side_effect=[1, 0]) as run, redirect_stdout(output)):
            self.assertEqual(checks.run_check("all"), 1)
        self.assertEqual([call.args[-1] for call in run.call_args_list], ["pytest", "ruff"])
        report = json.loads(output.getvalue())["checks"]
        self.assertEqual(report["pytest"]["result"], "FAILED")
        self.assertIn("data/silver/sample.csv", report["pytest"]["inputs"])
        self.assertEqual(report["ruff"]["inputs"], [self.path])
        self.assertEqual(report["ruff"]["result"], "PASSED")

    def test_notebook_batch(self):
        manifest = checks.snapshot()
        for path in checks.EXTRA | {"tests/test_notebook_demo.py", "data/raw/private.csv",
                                   "notebooks/otro.ipynb", ".opencode/planner_git.py"}:
            manifest["files"][path] = "d" * 64
        reference = {"commit": BASE, "sha256": hashlib.sha256(b"demo").hexdigest()}
        output = io.StringIO()
        with (patch.object(checks, "docker_client"), patch.object(checks, "checked_image", return_value="img"),
              patch.object(checks, "snapshot", side_effect=lambda: dict(manifest)),
              patch.object(checks, "git", return_value="issue-12-demo"),
              patch.object(checks, "notebook_reference", return_value=(reference, b"demo")),
              patch.object(checks, "run_container", return_value=0) as run, redirect_stdout(output)):
            self.assertEqual(checks.run_check("all"), 0)
            report = json.loads(output.getvalue())
            self.assertEqual(report["reference"], reference)
            output.seek(0)
            output.truncate()
            self.assertEqual(checks.run_check("ruff"), 0)
            ruff = json.loads(output.getvalue())
            self.assertNotEqual(ruff["sha256"], report["sha256"])
            self.assertEqual(ruff["review_sha256"], report["review_sha256"])
            self.assertEqual([call.args[-1] for call in run.call_args_list], ["pytest", "ruff", "ruff"])
            tests = {self.path, "tests/test_notebook_demo.py"}
            self.assertEqual(set(run.call_args_list[0].args[2]), tests | checks.EXTRA | {checks.BASELINE})
            self.assertEqual(set(run.call_args_list[1].args[2]), tests)
            self.assertEqual(checks.run_check("notebook"), 0)
            self.assertEqual(run.call_args.args[-1], "notebook")
            del manifest["files"][checks.NOTEBOOK]
            with self.assertRaisesRegex(ValueError, "Faltan entradas"):
                checks.run_check("notebook")

    def test_inventory(self):
        result = checks.snapshot()
        self.assertEqual(result["deleted"], ["old.py"])
        self.assertEqual(result["untracked"], [self.path])
        inputs = {self.path: (result["files"][self.path], 0o644)}
        with tarfile.open(fileobj=io.BytesIO(checks.archive(inputs))) as tar:
            self.assertEqual(tar.getnames(), [self.path])
            self.assertEqual(tar.getmember(self.path).mode, 0o644)
        (self.root / self.path).write_text("cambio")
        with self.assertRaises(ValueError):
            checks.archive(inputs)

    def test_sensitive(self):
        (self.root / "tests/.env.local").write_text("señuelo", encoding="utf-8")
        with self.assertRaises(ValueError):
            checks.snapshot()

    def test_identity_read_only(self):
        output = io.StringIO()
        with (patch.object(sys, "argv", ["run_checks.py", "identity"]),
              patch.object(Path, "cwd", return_value=self.root), patch.object(checks, "docker_client") as docker,
              redirect_stdout(output)):
            self.assertEqual(checks.main(), 0)
        docker.assert_not_called()
        report = json.loads(output.getvalue())
        self.assertEqual(report["untracked"], [self.path])
        self.assertEqual(report["review_sha256"], checks.review_identity(checks.snapshot())["review_sha256"])

    def test_closed_cli(self):
        for args in [["build"], ["all", "extra"], ["pytest", "other"], ["ruff", "--fix"], ["docker"], ["pytest; echo"]]:
            with (self.subTest(args=args), patch.object(sys, "argv", ["run_checks.py", *args]),
                  redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc):
                checks.main()
            self.assertEqual(exc.exception.code, 2)

    def test_docker_required(self):
        with (patch.object(checks, "docker_client", return_value=["docker"]),
              patch.object(checks, "docker", side_effect=FileNotFoundError),
              patch.object(checks, "run_container") as run, self.assertRaises(FileNotFoundError)):
            checks.run_check("pytest")
        run.assert_not_called()

    def test_untrusted_image(self):
        info = {"Id": "sha256:" + "a" * 64, "Os": "linux", "Config": {"Labels": {}}}
        with patch.object(checks, "docker", return_value=json.dumps([info])), self.assertRaises(ValueError):
            checks.checked_image(["docker"])

    def test_environment_error_stops_batch(self):
        with (patch.object(checks, "docker_client"), patch.object(checks, "checked_image"),
              patch.object(checks, "run_container", side_effect=ValueError("entorno")) as run,
              self.assertRaisesRegex(ValueError, "entorno")):
            checks.run_check("all")
        run.assert_called_once()

    def test_change_during_run(self):
        def modify(*args):
            (self.root / self.path).write_text("cambio")
            return 0

        with (patch.object(checks, "docker_client"), patch.object(checks, "checked_image"),
              patch.object(checks, "run_container", side_effect=modify),
              self.assertRaisesRegex(ValueError, "Cambió el checkout")):
            checks.run_check("all")


@unittest.skipUnless(os.environ.get("MIINFLACION_TEST_DOCKER") == "1", "Requiere Docker local")
class DockerTest(unittest.TestCase):
    """Pruebas reales sobre señuelos independientes, sin montar el repositorio."""

    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(checks, "ROOT", self.root))
        (self.root / "tests").mkdir()
        self.path = self.root / "tests/test_probe.py"
        self.client = checks.docker_client(self.root / "config")
        self.image = checks.checked_image(self.client)

    def execute(self, source):
        self.path.write_text(source, encoding="utf-8")
        digest = hashlib.sha256(self.path.read_bytes()).hexdigest()
        inputs = {"tests/test_probe.py": (digest, 0o644)}
        return checks.run_container(self.client, self.image, inputs, "pytest")

    def test_notebook(self):
        # La prueba ordinaria fallaría si el selector de notebooks la ejecutara.
        self.path.write_text("def test_other(): assert False")
        helper = ".opencode/notebook_checks.py"
        (self.root / helper).parent.mkdir()
        (self.root / helper).write_bytes(Path(__file__).with_name("notebook_checks.py").read_bytes())
        current = self.root / checks.NOTEBOOK
        current.parent.mkdir()
        cell = {"id": "demo", "cell_type": "code", "source": "resultado = x + 1"}
        current.write_text(json.dumps({"cells": [cell]}))
        cell["source"] = "resultado = x"
        baseline = json.dumps({"cells": [cell]}).encode()
        probe = "tests/test_notebook_demo.py"
        (self.root / probe).write_text("""
from notebook_checks import ejecutar_celdas

def test_versions():
    for base, expected in [(False, 3), (True, 2)]:
        assert ejecutar_celdas(["demo"], base=base, parametros={"x": 2})["resultado"] == expected
""")
        paths = [helper, checks.NOTEBOOK, probe, "tests/test_probe.py"]
        inputs = {path: (sha, 0o644) for path, sha in checks.inventory(self.root, paths).items()}
        inputs[checks.BASELINE] = (hashlib.sha256(baseline).hexdigest(), 0o644)
        self.assertEqual(checks.run_container(self.client, self.image, inputs, "notebook", baseline=baseline), 0)

    def test_isolation(self):
        # Ni este archivo del host ni la credencial ficticia deben cruzar el límite.
        marker = self.root / "private.txt"
        marker.write_text("demo")
        self.enterContext(patch.dict(os.environ, {"GH_TOKEN": "ficticio", "GITHUB_TOKEN": "ficticio"}))
        self.assertEqual(self.execute("""
import errno
import os
import re
import socket
from pathlib import Path

def test_limits():
    assert not ({"GH_TOKEN", "GITHUB_TOKEN"} & set(os.environ))
    assert os.getuid() == 65534
    assert {name for _, name in socket.if_nameindex()} == {"lo"}
    assert not Path("/var/run/docker.sock").exists()
    assert not Path(".git").exists() and not Path("private.txt").exists()
    assert not Path(".opencode").exists()
    assert os.statvfs("/").f_flag & os.ST_RDONLY
    assert os.statvfs("/work").f_flag & os.ST_RDONLY
    assert "CapEff:\\t0000000000000000" in Path("/proc/self/status").read_text()
    assert "NoNewPrivs:\\t1" in Path("/proc/self/status").read_text()
    try:
        Path(__file__).write_text("no")
    except OSError as error:
        assert error.errno in {errno.EROFS, errno.EACCES}
    else:
        raise AssertionError("Copia modificable")
    Path("/tmp/ok").write_text("demo")
"""), 0)
        self.assertEqual(marker.read_text(), "demo")

    def test_failure(self):
        self.assertEqual(self.execute("def test_failure(): assert False"), 1)

    def test_wrong_version(self):
        with (patch.object(checks, "VERSIONS", ("0.0.0", "9.2.0", "0.17.6")),
              self.assertRaisesRegex(ValueError, "125")):
            self.execute("def test_must_not_run(): assert False")

    def test_timeout(self):
        with patch.object(checks, "TIMEOUT", 2), self.assertRaises(subprocess.TimeoutExpired):
            self.execute("def test_timeout(): import time; time.sleep(60)")


if __name__ == "__main__":
    unittest.main()
