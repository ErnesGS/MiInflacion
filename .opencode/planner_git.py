"""Expone al Planner operaciones concretas de Git, GitHub y OpenCode."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import date
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "github.com/ErnesGS/MiInflacion"
ORIGIN_URL = f"https://{REPOSITORY}.git"
MAIN_REF = "refs/remotes/origin/main"
WORK_BRANCH = re.compile(r"issue-([1-9][0-9]*)-([a-z0-9]+(?:-[a-z0-9]+)*)")


def run(program, *arguments, capture=False, env=None, input_text=None):
    """Ejecuta argumentos separados desde la raíz con un binario del entorno."""
    # En Windows, los lanzadores .cmd pueden reinterpretar los argumentos.
    binary = f"{program}.exe" if os.name == "nt" and program in {"git", "gh"} else program
    executable = shutil.which(binary)
    if not executable or Path(executable).resolve().is_relative_to(ROOT):
        raise ValueError(f"Se necesita un ejecutable de confianza para {program}.")
    return subprocess.run(
        [executable, *arguments],
        cwd=ROOT,
        env=env,
        input=input_text,
        check=True,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE if capture else None,
    ).stdout


def git(*arguments, capture=False, index=None):  # Aplica la configuración común de Git.
    """Fija el checkout, desactiva hooks y limita el transporte Git a HTTPS."""
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env["GIT_ALLOW_PROTOCOL"] = "https"
    env["GIT_NO_LAZY_FETCH"] = "1"
    if index is not None:
        env["GIT_INDEX_FILE"] = index
    return run(
        "git", "--no-pager", "--no-replace-objects", "-c", f"core.hooksPath={os.devnull}",
        "-c", "core.fsmonitor=false", *arguments, capture=capture, env=env,
    )


def gh(*arguments, capture=False):  # Fija el destino de todas las solicitudes.
    """Dirige todos los comandos de GitHub CLI al repositorio de MiInflación."""
    env = {key: value for key, value in os.environ.items() if key.upper() != "GH_REPO"}
    env["GH_PROMPT_DISABLED"] = "1"
    return run("gh", *arguments, "--repo", REPOSITORY, capture=capture, env=env)


def validated(pattern, value, description):  # Rechaza coincidencias parciales.
    """Devuelve el argumento si coincide por completo con el formato esperado."""
    if not re.fullmatch(pattern, value):
        raise ValueError(f"{description} no válido.")
    return value


def issue_text(value, *, title=False):
    """Decodifica el interior de una cadena JSON recibida como un solo argumento."""
    text = json.loads(f'"{value}"')
    if not isinstance(text, str) or not text.strip() or "\0" in text:
        raise ValueError("Se necesita texto no vacío y sin caracteres nulos.")
    if title and text.splitlines() != [text]:
        raise ValueError("El título debe ocupar una sola línea.")
    return text


def publish_issue(args):
    """Crea un issue o añade un comentario. Nunca reintenta una escritura incierta."""
    # gh api no admite --repo. Solo se construyen rutas fijas del repositorio.
    api = ("gh", "api", "--hostname", "github.com")
    endpoint = f"repos/{REPOSITORY.split('/', 1)[1]}/issues"
    url = f"https://{REPOSITORY}/issues/"
    payload = {"body": issue_text(args.body)}
    if args.command == "issue-create":
        payload["title"] = issue_text(args.title, title=True)
        expected = re.escape(url) + r"[1-9][0-9]*"
    else:
        number = validated(r"[1-9][0-9]*", args.number, "Número de issue")
        endpoint += f"/{number}"
        # La API de issues también devuelve PR. Verifica identidad y destino antes del POST.
        target = json.loads(run(*api, endpoint, capture=True))
        if (not isinstance(target, dict) or "pull_request" in target
                or target.get("number") != int(number) or target.get("html_url") != url + number):
            raise ValueError("El destino no es el issue solicitado de MiInflación.")
        endpoint += "/comments"
        expected = re.escape(url + number) + r"#issuecomment-[1-9][0-9]*"

    # El Markdown viaja por stdin. Solo se devuelve un enlace del destino esperado.
    try:
        result = json.loads(run(*api, "--method", "POST", endpoint, "--input", "-",
                                input_text=json.dumps(payload), capture=True))
        link = validated(expected, result["html_url"], "Enlace de publicación")
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        raise ValueError("Publicación sin confirmar. Comprueba GitHub antes de repetirla.") from error
    print(link)


def branch_name(branch):  # Acepta únicamente la convención compartida.
    """Valida una rama de issue de la convención compartida."""
    return validated(WORK_BRANCH, branch, "Nombre de rama de trabajo")


def current_branch():  # Verifica la rama antes de operar sobre ella.
    """Devuelve la rama de trabajo activa o rechaza HEAD separado y main."""
    return branch_name(git("symbolic-ref", "--quiet", "--short", "HEAD", capture=True).strip())


def require_clean():  # Evita arrastrar cambios a otra rama.
    """Evita trasladar cambios al cambiar de rama o publicar el HEAD equivocado."""
    status = git("--no-optional-locks", "status", "--porcelain=v1", "--untracked-files=normal", capture=True)
    if status:
        raise ValueError("La copia debe estar limpia para esta operación.")


def verify_origin(*, pushing=False):  # Distingue la URL de consulta de la de publicación.
    """Comprueba la única URL efectiva de origin antes de utilizarla."""
    options = ["--push"] if pushing else []
    urls = git("remote", "get-url", *options, "--all", "origin", capture=True).splitlines()
    if urls != [ORIGIN_URL]:
        raise ValueError(f"origin debe apuntar únicamente a {ORIGIN_URL}.")


def close_task(branch):  # Deriva la ruta de la ficha a partir del número de issue.
    """Identifica la ficha que corresponde a una rama de cierre."""
    match = WORK_BRANCH.fullmatch(branch)
    if match and match.group(2) == "cierre":
        return f"tasks/TASK-{match.group(1)}.md"
    return None


# El techo de publicación es independiente de quién puede editar. Solo admite
# archivos de producto ordinarios y la ficha derivada de la rama.
PRODUCT = re.compile(
    r"(?:README\.md|data/README\.md|docs/(?:proyecto|roadmap)\.md|"
    r"notebooks/[A-Za-z0-9_][A-Za-z0-9_-]*\.ipynb|tests/test_[A-Za-z0-9_]+\.py)"
)
DIFF_FLAGS = (
    "--no-ext-diff", "--no-textconv", "--no-renames", "--ignore-submodules=none",
    "--raw", "-z",
)


def protected_sections(text):
    """Delimita las secciones 1 y 2 sin confundir los títulos de fichas históricas."""
    lines = text.splitlines(keepends=True)
    offsets = []
    for number in (1, 2, 3):
        matches = [i for i, line in enumerate(lines) if line.startswith(f"## {number}. ")]
        if len(matches) != 1:
            raise ValueError(f"Se necesita una única sección {number} en la ficha.")
        offsets.append(matches[0])
    start, approval, end = offsets
    if not start + 1 < approval < end - 1:
        raise ValueError("Secciones de especificación y aprobación vacías o desordenadas.")
    return "".join(lines[start:approval]), "".join(lines[approval:end])


def field(section, key):
    """Cada campo de control se escribe una sola vez y en su propia línea."""
    prefix = key + ":"
    values = [line[len(prefix):].strip() for line in section.splitlines() if line.startswith(prefix)]
    if len(values) != 1 or not values[0]:
        raise ValueError(f"Falta o está duplicado el campo {key}.")
    return values[0]


def fingerprint(branch, base, content):
    """Vincula la solicitud puntual a la rama, la base y los bytes de la ficha completa."""
    return hashlib.sha256(f"{branch}\0{base}\0".encode() + content).hexdigest()


def validate_approval(approval, revision):
    """Valida la constancia de aprobación. La identidad se coteja con la conversación."""
    if field(approval, "Revisión aprobada") != revision:
        raise ValueError("La aprobación corresponde a otra revisión.")
    day = field(approval, "Fecha")
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError("Usa una fecha de aprobación AAAA-MM-DD.")
    for key in ("Persona", "Referencia a la aprobación"):
        value = field(approval, key)
        if value.startswith("<") or value.lower().rstrip(".") in {"pendiente", "n/a", "-", "por confirmar"}:
            raise ValueError(f"Se necesita un valor real para {key}.")


def regular_file(path):
    """Rechaza enlaces, redirecciones de directorio y archivos especiales."""
    target = ROOT / path
    if target.resolve() != target or target.is_symlink() or (
        target.exists() and (not target.is_file() or target.stat().st_nlink != 1)
    ):
        raise ValueError(f"Ruta de archivo no válida: {path!r}.")
    return target


def approved_base(section):
    return validated(r"[0-9a-f]{40}|[0-9a-f]{64}", field(section, "Base Git"), "Commit base")


def product_paths(section):
    paths = json.loads(field(section, "Rutas Git"))
    if not isinstance(paths, list) or not paths:
        raise ValueError("Indica una lista JSON de archivos individuales.")
    for path in paths:
        if (not isinstance(path, str) or not PRODUCT.fullmatch(path)
                or path.lower() == "tests/test_ipc_silver.py"):
            raise ValueError(f"Archivo fuera del flujo ordinario: {path!r}.")
    if len({p.lower() for p in paths}) != len(paths):
        raise ValueError("Rutas repetidas o ambiguas.")
    return paths


def check_identity(text, issue):
    """La cabecera editable debe seguir identificando el mismo issue."""
    if not re.match(rf"# TASK-{issue} — \S", text) or not re.fullmatch(
            rf"#{issue}", field(text.split("## 1. ", 1)[0], "Issue")):
        raise ValueError("La ficha no corresponde al issue de la rama.")


class Scope(NamedTuple):
    """Vista coherente de la rama. El token solo se usa antes del registro."""

    task: str
    base: str
    head: str
    protected: tuple[str, str]
    allowed: set[str]
    revision: str
    registered: str | None
    token: str | None


def verify_task(text, branch, protected):
    if not close_task(branch):
        check_identity(text, WORK_BRANCH.fullmatch(branch).group(1))
    if protected_sections(text) != protected:
        raise ValueError("Se alteró la especificación o su aprobación. Tramita otra revisión en una rama nueva.")


def verify_history(branch, task, base, head, protected, allowed):
    """Verifica desde el padre real del primer commit, incluso cambios después revertidos."""
    history = git("rev-list", "--reverse", "--parents", f"{base}..{head}", capture=True)
    previous = base
    first = None
    for line in history.splitlines():
        chain = line.split()
        if len(chain) != 2 or chain[1] != previous:
            raise ValueError("Se exige un historial lineal desde la base aprobada.")
        child, parent = chain
        initial = first is None and not close_task(branch)
        raw = git("diff", *DIFF_FLAGS, parent, child, "--", capture=True)
        check_changes(raw, branch, {task} if initial else allowed)
        if initial and raw.count("\0") != 2:
            raise ValueError("El primer commit debe contener exclusivamente la ficha.")
        if task in raw.split("\0")[1::2]:
            verify_task(git("show", f"{child}:{task}", capture=True), branch, protected)
        first = first or child
        previous = child
    if previous != head:
        raise ValueError("No se pudo reconstruir el historial completo de la rama.")
    return first


def scope(branch, *, preview=False):
    """Recupera el registro desde Git. Una vista previa nunca autoriza la implementación."""
    issue = WORK_BRANCH.fullmatch(branch_name(branch)).group(1)
    task = f"tasks/TASK-{issue}.md"
    content = regular_file(task).read_bytes()
    text = content.decode("utf-8").replace("\r\n", "\n")
    protected = protected_sections(text)
    section, approval = protected
    head = git("rev-parse", "--verify", "HEAD", capture=True).strip()
    common = git("merge-base", MAIN_REF, head, capture=True).strip()
    if close_task(branch):
        original = git("show", f"{MAIN_REF}:{task}", capture=True)
        if protected != protected_sections(original):
            raise ValueError("El cierre no puede modificar la especificación ni la aprobación integradas.")
        if head != common:
            verify_history(branch, task, common, head, protected, {task})
        return Scope(task, common, head, protected, {task}, "", None, None)

    check_identity(text, issue)
    base = approved_base(section)
    if base != common or field(section, "Rama Git") != branch:
        raise ValueError("Revisa la base y la rama aprobadas frente a origin/main.")
    revision = validated(r"R[1-9][0-9]*", field(section, "Revisión"), "Revisión")
    objectives = re.findall(r"(?ms)^### Petición y objetivo\n(.*?)(?=^#{1,6}[ \t]|\Z)", section)
    if (len(objectives) != 1 or not objectives[0].strip()
            or "Enlaza la petición original y describe el resultado que debe obtenerse." in objectives[0]):
        raise ValueError("Completa el objetivo de la especificación.")
    criteria = re.findall(r"(?m)^\|[ \t]*`(AC-[0-9]+)`[ \t]*\|([^|\n]*)\|([^|\n]*)\|[ \t]*$", section)
    if (not criteria or len({key for key, _, _ in criteria}) != len(criteria)
            or any(not expected.strip() or not evidence.strip() or expected.strip() == "Describe un resultado observable."
                   for _, expected, evidence in criteria)):
        raise ValueError("Completa la tabla de criterios de aceptación con identificadores únicos.")
    allowed = {task, *product_paths(section)}
    if head == base:
        if not preview:
            raise ValueError("Falta el commit inicial de especificación.")
        return Scope(task, base, head, protected, allowed, revision, None, fingerprint(branch, base, content))

    validate_approval(approval, revision)
    first = verify_history(branch, task, base, head, protected, allowed)
    return Scope(task, base, head, protected, allowed, revision, first, None)


def check_changes(raw, branch, allowed, *, required=True):
    """Comprueba ambos extremos de renombres (D+A), estados y modos del árbol."""
    if not raw and not required:
        return
    fields = raw.split("\0")
    if len(fields) < 3 or fields.pop() or len(fields) % 2:
        raise ValueError("Diff vacío o incompleto.")
    task = close_task(branch)
    if task and len(fields) != 2:
        raise ValueError("El cierre exige exactamente una modificación.")
    for header, path in zip(fields[::2], fields[1::2]):
        before, after, _, _, status = header.split()
        if (path not in allowed or status not in {"A", "M", "D"}
                or before not in {":100644", ":000000"} or after not in {"100644", "000000"}
                or (task and (path != task or status != "M"))
                or (path.startswith("tasks/") and status == "D")):
            raise ValueError(f"Cambio no autorizado: {status} {path!r}.")


def check_index(branch, review, *, required=True):
    raw = git("diff", "--cached", *DIFF_FLAGS, "HEAD", "--", capture=True)
    check_changes(raw, branch, review.allowed, required=required)
    if review.task in raw.split("\0")[1::2]:
        verify_task(git("show", f":{review.task}", capture=True), branch, review.protected)


def require_idle_git():
    for marker in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-apply", "rebase-merge", "sequencer"):
        path = git("rev-parse", "--path-format=absolute", "--git-path", marker, capture=True).strip()
        if Path(path).exists():
            raise ValueError(f"Hay una operación Git en curso ({marker}).")


def check_registration(branch, review):
    """El único cambio visible puede ser la ficha, nueva o modificada, sin preparar."""
    require_idle_git()
    if current_branch() != branch or git("rev-parse", "--verify", "HEAD", capture=True).strip() != review.base:
        raise ValueError("La rama o HEAD cambiaron antes del registro.")
    status = git("--no-optional-locks", "status", "--porcelain=v1", "-z", "--untracked-files=all",
                 "--ignore-submodules=none", capture=True)
    if status not in {f"?? {review.task}\0", f" M {review.task}\0"} or git(
            "diff", "--cached", *DIFF_FLAGS, "HEAD", "--", capture=True):
        raise ValueError("Se exige un índice limpio y únicamente la ficha sin preparar.")
    content = regular_file(review.task).read_bytes()
    if fingerprint(branch, review.base, content) != review.token:
        raise ValueError("La ficha cambió durante el registro.")
    return content.decode("utf-8").replace("\r\n", "\n")


def commit_specification(token):
    """Crea y comprueba el objeto en un índice temporal antes de mover la rama autorizada."""
    validated(r"[0-9a-f]{64}", token, "Huella temporal")
    branch = current_branch()
    if close_task(branch):
        raise ValueError("El cierre no admite commit-spec.")
    review = scope(branch, preview=True)
    if review.registered or token != review.token:
        raise ValueError("Revisa la huella o el registro de especificación ya existente.")
    validate_approval(review.protected[1], review.revision)
    text = check_registration(branch, review)
    message = f"Registrar especificación aprobada de {Path(review.task).stem} {review.revision}"

    # Un error de filtro, identidad o contenido no deja la ficha preparada en el índice real.
    with tempfile.TemporaryDirectory(prefix="miinflacion-spec-") as directory:
        index = str(Path(directory) / "index")
        git("read-tree", review.base, index=index)
        git("--literal-pathspecs", "add", "--", review.task, index=index)
        if git("show", f":{review.task}", capture=True, index=index) != text:
            raise ValueError("Git transformó el contenido autorizado.")
        tree = git("write-tree", capture=True, index=index).strip()
        candidate = git("commit-tree", tree, "-p", review.base, "--no-gpg-sign",
                        "-m", message, capture=True).strip()

    first = verify_history(branch, review.task, review.base, candidate, review.protected, review.allowed)
    if first != candidate or git("show", f"{candidate}:{review.task}", capture=True) != text:
        raise ValueError("El objeto generado no coincide con la ficha autorizada.")
    blob = git("rev-parse", "--verify", f"{candidate}:{review.task}", capture=True).strip()
    check_registration(branch, review)
    # La referencia solo avanza si sigue en la base. Sin reset ni sustitución del índice completo.
    git("update-ref", "--no-deref", "-m", message, f"refs/heads/{branch}", candidate, review.base)
    try:
        if current_branch() != branch or git("rev-parse", "--verify", "HEAD", capture=True).strip() != candidate:
            raise ValueError("La rama cambió tras el registro.")
        git("update-index", "--add", "--cacheinfo", f"100644,{blob},{review.task}")
        require_clean()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise ValueError(f"Registro {candidate} creado. Revisa la rama y el índice antes de continuar.") from error
    print(json.dumps({"task": review.task, "revision": review.revision, "commit": candidate}))


def stage_paths(paths):
    """Valida el índice previo y cada ruta literal, incluidas las bajas."""
    branch = current_branch()
    review = scope(branch)
    check_index(branch, review, required=False)
    for path in paths:
        if path not in review.allowed:
            raise ValueError(f"Ruta fuera de alcance: {path!r}.")
        if not regular_file(path).is_file():
            tracked = git("--literal-pathspecs", "ls-files", "-z", "--", path, capture=True)
            if path == review.task or tracked != path + "\0":
                raise ValueError(f"No se encontró un archivo individual: {path!r}.")
    options = ["--ignore-removal"] if close_task(branch) else []
    git("--literal-pathspecs", "add", *options, "--", *paths)


def commit(message):
    """Crea un commit de seguimiento sin alterar el bloque aprobado."""
    branch = current_branch()
    review = scope(branch)
    require_idle_git()
    check_index(branch, review)
    if not message.strip() or any(c in message for c in "\r\n\0"):
        raise ValueError("Se necesita un mensaje de una línea.")
    verify_task(git("show", f":{review.task}", capture=True), branch, review.protected)
    git("commit", "--no-gpg-sign", "-m", message)


def published_branch():
    """scope verifica el historial completo. Aquí se comprueba además el diff neto."""
    branch = current_branch()
    require_clean()
    review = scope(branch)
    if review.head == review.base or review.head == review.registered:
        raise ValueError("Falta el cambio posterior a la especificación o el cierre.")
    verify_task(git("show", f"{review.head}:{review.task}", capture=True), branch, review.protected)
    raw = git("diff", *DIFF_FLAGS, review.base, review.head, "--", capture=True)
    check_changes(raw, branch, review.allowed)
    return branch, review.head


def require_draft(branch):
    """Una actualización solo puede afectar a un borrador del repositorio y rama previstos."""
    matches = json.loads(gh("pr", "list", "--head", branch, "--state", "open", "--json",
                            "headRefName,baseRefName,isDraft,isCrossRepository", capture=True))
    expected = {"headRefName": branch, "baseRefName": "main", "isDraft": True, "isCrossRepository": False}
    if matches not in ([], [expected]):
        raise ValueError("Confirma el PR de la rama y devuelve el PR a borrador antes de publicar.")


def publish():  # Vincula la rama de origen con un único destino homónimo.
    """Publica una única rama de trabajo con un refspec explícito."""
    branch, head = published_branch()
    verify_origin(pushing=True)
    require_draft(branch)
    ref = f"refs/heads/{branch}"
    git(
        "-c", "remote.origin.mirror=false", "-c", "push.pushOption=",
        "push", "--no-follow-tags", "--no-recurse-submodules", "origin", f"{head}:{ref}",
    )


def create_pr():  # Contrasta el commit remoto antes de abrir el borrador.
    """Abre un borrador de la rama publicada con enlace al issue y a su ficha."""
    branch, head = published_branch()
    verify_origin()
    ref = f"refs/heads/{branch}"
    remote_head = git("ls-remote", "--exit-code", "origin", ref, capture=True).splitlines()
    if remote_head != [f"{head}\t{ref}"]:
        raise ValueError("La rama publicada debe coincidir con el commit local.")
    issue = WORK_BRANCH.fullmatch(branch).group(1)
    task = f"tasks/TASK-{issue}.md"
    git("cat-file", "-e", f"{head}:{task}")
    title = git("log", "-1", "--format=%s", head, capture=True).strip()
    url = f"https://{REPOSITORY}/blob/{head}/{task}"
    body = f"Refs #{issue}\n\nFicha, aprobaciones y evidencias: [{task}]({url})."
    gh("pr", "create", "--draft", "--base", "main", "--head", branch, f"--title={title}", f"--body={body}")


PR_FIELDS = ("number,url,state,baseRefName,baseRefOid,headRefName,headRefOid,"
             "isCrossRepository,isDraft,mergeCommit,mergedAt")


def verify_ci(branch, number, run_id, head):
    """Cruza los checks vigentes del PR con una ejecución concreta del workflow del proyecto."""
    branch_name(branch)
    validated(r"[1-9][0-9]*", number, "PR")
    validated(r"[1-9][0-9]*", run_id, "Ejecución")
    validated(r"[0-9a-f]{40}|[0-9a-f]{64}", head, "HEAD revisado")
    fields = PR_FIELDS + ",potentialMergeCommit,statusCheckRollup"
    pr = json.loads(gh("pr", "view", number, "--json", fields, capture=True))
    validated(r"[0-9a-f]{40}|[0-9a-f]{64}", pr["baseRefOid"], "Base del PR")
    if (pr["number"] != int(number) or pr["state"] not in {"OPEN", "MERGED"}
            or pr["isCrossRepository"] is not False or pr["baseRefName"] != "main"
            or pr["headRefName"] != branch or pr["headRefOid"] != head
            or not isinstance(pr["isDraft"], bool)):
        raise ValueError("El PR no corresponde a la rama y al HEAD revisados.")

    # gh api no admite --repo. Solo se consulta esta ruta fija de GitHub.com.
    repo = REPOSITORY.split("/", 1)[1]
    endpoint = f"repos/{repo}/actions/runs/{run_id}"
    execution = json.loads(run("gh", "api", "--hostname", "github.com", endpoint, capture=True))
    merge = (pr.get("potentialMergeCommit") or {}).get("oid")
    run_sha = execution["head_sha"]
    # La asociación debe constar también en Actions. Ante datos ausentes
    # (por ejemplo, una rama eliminada), recuperar la evidencia previa del PR.
    linked = [item for item in execution["pull_requests"] if item["number"] == int(number)]
    if (len(linked) != 1 or linked[0]["head"]["sha"] != head
            or linked[0]["head"]["ref"] != branch or linked[0]["base"]["ref"] != "main"
            or execution["id"] != int(run_id) or execution["repository"]["full_name"] != repo
            or execution["head_repository"]["full_name"] != repo
            or execution["event"] != "pull_request" or execution["path"] != ".github/workflows/ci.yml"
            or execution["head_branch"] != branch or not run_sha
            or run_sha not in {head, merge}):
        raise ValueError("La ejecución de CI no corresponde al cambio revisado.")

    # El enlace del check actual evita aceptar una ejecución antigua del mismo SHA.
    # El SHA de Actions puede diferir del checkout temporal de integración.
    prefix = f"https://{REPOSITORY}/actions/runs/{run_id}/job/"
    checks = {}
    for name in ("Pytest", "Ruff"):
        matches = [item for item in pr["statusCheckRollup"] if item.get("name") == name]
        if (len(matches) != 1 or not re.fullmatch(
                re.escape(prefix) + r"[1-9][0-9]*", matches[0].get("detailsUrl") or "")):
            raise ValueError(f"No se puede atribuir {name} a la ejecución actual del PR.")
        item = matches[0]
        checks[name] = item["conclusion"] if item["status"] == "COMPLETED" else "PENDING"
    if execution["status"] != "completed" or "PENDING" in checks.values():
        result = "REVIEWING"
    elif execution["conclusion"] == "success" and all(c == "SUCCESS" for c in checks.values()):
        result = "PASSED"
    else:
        result = "FAILED"
    return {"pr": pr["number"], "state": pr["state"], "draft": pr["isDraft"], "branch": branch,
            "head": head, "base": pr["baseRefOid"], "run": execution["id"], "attempt": execution["run_attempt"],
            "run_sha": run_sha, "merge_candidate": merge, "checks": checks, "result": result}


def close_pr(number):  # Verifica que el PR abierto pertenece a la rama activa.
    """Cierra un PR abierto de la rama activa con base main, conservando la rama."""
    fields = "baseRefName,headRefName,isCrossRepository,state"
    pr = json.loads(gh("pr", "view", number, "--json", fields, capture=True))
    expected = {
        "baseRefName": "main", "headRefName": current_branch(),
        "isCrossRepository": False, "state": "OPEN",
    }
    if pr != expected:
        raise ValueError("El PR debe estar abierto y corresponder a la rama activa y a la base main.")
    gh("pr", "close", number)


def session_data(suffix):
    """Solo para el servicio compartido confirmado por la persona operadora."""
    response = run("opencode", "api", "get", f"/api/session/{suffix}", capture=True)
    data = json.loads(response).get("data")
    if not isinstance(data, dict):
        raise TypeError("Respuesta de sesión inesperada. Informe pendiente.")
    return data


def verify_session(parent, child, role):
    """Contrasta las dos sesiones con el registro nativo de delegación."""
    for value in (parent, child):
        validated(r"ses_[A-Za-z0-9]+", value, "Sesión")
    validated(r"developer|reviewer", role, "Rol")
    owner = session_data(parent)
    report = session_data(child)
    times = report.get("time", {})
    if (parent == child or owner.get("id") != parent or owner.get("agent") != "planner"
            or report.get("id") != child or report.get("parentID") != parent
            or report.get("agent") != role or report.get("outcome") != "succeeded"
            or not times.get("idle") or times["idle"] < times.get("busy", 0)
            or not owner.get("projectID") or owner["projectID"] != report.get("projectID")):
        raise ValueError("Relación, rol o finalización sin verificar. Informe pendiente.")
    for session in (owner, report):
        directory = session.get("location", {}).get("directory")
        if not directory or Path(directory).resolve() != ROOT:
            raise ValueError("La sesión no pertenece a esta copia.")
    return times


def report_text(args):
    """Devuelve solo el texto de la respuesta final indicada por la delegación."""
    message = validated(r"msg_[A-Za-z0-9]+", args.message, "Mensaje")
    validated(r"R[1-9][0-9]*", args.revision, "Revisión")
    validated(r"[0-9a-f]{40}|[0-9a-f]{64}", args.change, "Identidad del cambio")
    times = verify_session(args.parent, args.child, args.role)
    # En 2.4.3 la última página empieza por el evento idle y la respuesta
    # anterior. Si la forma o el orden cambian, exigir comprobación nativa.
    response = run("opencode", "api", "get", f"/api/session/{args.child}/message?limit=2",
                   capture=True)
    idle, data = json.loads(response)["data"]
    if idle.get("type") != "idle" or idle.get("time", {}).get("created") != times["idle"]:
        raise ValueError("No se pudo confirmar el final de la ejecución.")
    completed = data.get("time", {}).get("completed")
    if (data.get("id") != message or data.get("agent") != args.role
            or data.get("type") != "assistant" or data.get("finish") != "stop"
            or data.get("error") or not completed or not times.get("busy")
            or not times["busy"] <= completed <= times["idle"]):
        raise ValueError("No se pudo atribuir la respuesta final.")
    text = "\n".join(part["text"] for part in data.get("content", []) if part["type"] == "text")
    if text.splitlines()[:1] != [f"Evidencia {args.revision} {args.change}"]:
        raise ValueError("El informe no identifica la revisión y el cambio esperados.")
    return text


def display_diff(*revisions):
    """Excluye archivos de entorno en ambos lados, incluso en renombres."""
    git("--no-lazy-fetch", "diff", "--no-ext-diff", "--no-textconv", "--no-renames",
        *revisions, "--", ".", ":(exclude,icase)*.env*")


def parse_arguments():  # Limita las opciones disponibles al invocar el programa.
    """Define los únicos subcomandos y argumentos que acepta el Planner."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    arguments = {
        "work-diff": (), "index-diff": (), "branch-diff": (),
        "diff": ("base", "head"), "session": ("parent", "child", "role"),
        "session-messages": ("parent", "child", "role", "message", "revision", "change"),
        "issue-list": (), "issue-view": ("number",),
        "issue-create": ("title", "body"), "issue-comment": ("number", "body"),
        "verify-ci": ("branch", "number", "run_id", "head"),
        "pr-list": (), "pr-view": ("number",), "pr-integration": ("number",), "pr-checks": ("number",),
        "run-list": (), "run-view": ("number",), "pr-close": ("number",),
        "fetch-main": (), "branch-new": ("branch",), "branch-switch": ("branch",),
        "commit-spec": ("token",), "scope": (), "stage": ("paths",), "commit": ("message",), "publish": (), "pr-create": (),
    }
    for name, fields in arguments.items():
        command = commands.add_parser(name, allow_abbrev=False)
        for field in fields:
            command.add_argument(field, nargs="+" if field == "paths" else None)
    return parser.parse_args()


def execute(args):  # Traduce la petición a una operación concreta.
    """Traduce cada subcomando validado a una operación concreta."""
    command = args.command
    queries = {
        "issue-list": ("issue", "list"), "issue-view": ("issue", "view"),
        "pr-list": ("pr", "list"), "pr-view": ("pr", "view"),
        "pr-integration": ("pr", "view"), "pr-checks": ("pr", "checks"),
        "run-list": ("run", "list"), "run-view": ("run", "view"),
    }
    # Tras -- se reciben los textos literales, aunque empiecen por guiones.
    if command in {"issue-create", "issue-comment"}:
        publish_issue(args)
    elif command in queries:
        target = [validated(r"[1-9][0-9]*", args.number, "Número")] if hasattr(args, "number") else []
        options = {
            "issue-view": ["--comments"],
            "pr-view": ["--comments"],
            "pr-integration": ["--json", PR_FIELDS],
        }.get(command, [])
        gh(*queries[command], *target, *options)
    elif command in {"work-diff", "index-diff"}:
        display_diff("HEAD" if command == "work-diff" else "--cached")
    elif command == "branch-diff":
        branch = current_branch()
        review = scope(branch)
        display_diff(f"{review.base}...HEAD")
    elif command == "diff":
        ids = [validated(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", oid, "Hash") for oid in (args.base, args.head)]
        # Comprueba los objetos locales antes de comparar sus contenidos.
        for oid in ids:
            try:
                git(
                    "--no-lazy-fetch", "rev-parse", "--verify", "--quiet",
                    "--end-of-options", f"{oid}^{{commit}}", capture=True,
                )
            except subprocess.CalledProcessError as error:
                if error.returncode != 1:
                    raise
                raise ValueError(f"El commit {oid} no está disponible en esta copia.") from None
        display_diff(*ids)
    elif command == "verify-ci":
        report = verify_ci(args.branch, args.number, args.run_id, args.head)
        print(json.dumps(report))
        if report["result"] != "PASSED":
            raise SystemExit(1 if report["result"] == "FAILED" else 125)
    elif command == "session":
        verify_session(args.parent, args.child, args.role)
        print(args.parent, args.child, args.role, "succeeded")
    elif command == "session-messages":
        print(report_text(args))
    elif command == "fetch-main":
        verify_origin()
        git(
            "fetch", "--no-tags", "--no-recurse-submodules", "--no-prune", "--no-prune-tags",
            "--no-write-fetch-head", "--no-auto-maintenance", "--no-write-commit-graph",
            "--refmap=", "origin", f"refs/heads/main:{MAIN_REF}",
        )
    elif command == "branch-new":
        require_clean()
        git(
            "switch", "--no-recurse-submodules", "--no-overwrite-ignore",
            "--no-track", "-c", branch_name(args.branch), MAIN_REF,
        )
    elif command == "branch-switch":
        require_clean()
        branch = args.branch if args.branch == "main" else branch_name(args.branch)
        git("switch", "--no-guess", "--no-recurse-submodules", "--no-overwrite-ignore", branch)
    elif command == "scope":
        branch = current_branch()
        review = scope(branch, preview=True)
        print(json.dumps({"branch": branch, "task": review.task, "base": review.base,
                          "paths": sorted(review.allowed), "revision": review.revision,
                          "spec_commit": review.registered, "token": review.token}))
    elif command == "commit-spec":
        commit_specification(args.token)
    elif command == "stage":
        stage_paths(args.paths)
    elif command == "commit":
        commit(args.message)
    elif command == "publish":
        publish()
    elif command == "pr-create":
        create_pr()
    elif command == "pr-close":
        close_pr(validated(r"[1-9][0-9]*", args.number, "Número de PR"))


def main():  # Comprueba la raíz y comunica el resultado al proceso llamante.
    """Devuelve un diagnóstico y un código de error si la operación falla."""
    args = parse_arguments()
    try:
        top = Path(git("rev-parse", "--show-toplevel", capture=True).strip()).resolve()
        if top != ROOT:
            raise ValueError("El punto de entrada debe estar en la raíz de este checkout.")
        execute(args)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.CalledProcessError) as error:
        if isinstance(error, subprocess.CalledProcessError):
            raise SystemExit(error.returncode) from None
        raise SystemExit(str(error)) from None


if __name__ == "__main__":
    main()
