"""Comprueba el árbol y ejecuta comprobaciones aisladas en Docker local desde la raíz."""

import argparse
import hashlib
import io
import json
import os
import re
import runpy
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "miinflacion-checks:r2"
TIMEOUT = 120
NOTEBOOK = "notebooks/01_eda_ipc.ipynb"
BASELINE = "baseline/01_eda_ipc.ipynb"
EXTRA = {NOTEBOOK, ".opencode/notebook_checks.py", "data/raw/ipc_nacional_2026-12-10.csv"}
PYTEST = ("pytest", "--disable-plugin-autoload", "-p", "no:cacheprovider", "-q", "-o", "pythonpath=.opencode")
CHECKS = {
    "pytest": (*PYTEST, "tests"),
    "notebook": (*PYTEST, "-o", "python_files=test_notebook_*.py", "tests"),
    "ruff": ("ruff", "check", "--isolated", "--no-fix", "--no-cache", "tests"),
}
VERSIONS = ("3.14.5", "9.2.0", "0.17.6")

# Se comprueban las versiones en el propio contenedor antes de importar el
# proyecto. -I impide resolver módulos de la copia en el arranque de Python.
START = """
import os, platform, sys
from importlib.metadata import PackageNotFoundError, version
try:
    for package, expected in (("numpy", "2.5.4"), ("pandas", "3.1.1"), ("matplotlib", "3.11.2"),
                              ("matplotlib-inline", "0.2.2")):
        if version(package) != expected:
            sys.exit(125)
    version("ipython")
    actual = (platform.python_version(), version("pytest"), version("ruff"))
except PackageNotFoundError as error:
    print(error, file=sys.stderr)
    sys.exit(125)
if not os.statvfs("/work").f_flag & os.ST_RDONLY or os.getuid() == 0:
    sys.exit(125)
if actual != tuple(sys.argv[1:4]):
    print("Versiones incompatibles", actual, file=sys.stderr)
    sys.exit(125)
os.execv(sys.executable, [sys.executable, "-I", "-B", "-m", *sys.argv[4:]])
"""


def preflight(root):
    """Inspecciona también los ignorados, sin abrir su contenido ni seguir alias."""
    with os.scandir(root) as entries:
        for entry in entries:
            # En Windows DirEntry.stat puede devolver st_nlink=0 aun sin alias.
            info = os.lstat(entry.path)
            directory = stat.S_ISDIR(info.st_mode)
            if (stat.S_ISLNK(info.st_mode)
                    or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                raise ValueError(f"Enlace o punto de reanálisis: {entry.path!r}")
            if ".env" in entry.name.lower() and (entry.name != ".env.example" or directory):
                raise ValueError(f"Archivo de entorno en el árbol: {entry.path!r}")
            if directory:
                if entry.name.lower() != ".git":
                    preflight(entry.path)
            elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError(f"Archivo especial o con alias: {entry.path!r}")


def inventory(root, names):
    """Calcula las huellas de archivos regulares del árbol de trabajo."""
    hashes = {}
    for name in sorted(names):
        source = root / name
        if not source.is_relative_to(root) or ".." in source.parts:
            raise ValueError(f"Ruta fuera del árbol: {name!r}")
        for component in source.relative_to(root).parts:
            if ((".env" in component.lower() and component != ".env.example")
                    or component.lower() == ".git"):
                raise ValueError(f"Revisa el archivo sensible: {name!r}")
        if source.resolve() != source or source.is_symlink() or source.is_junction():
            raise ValueError(f"Enlace o redirección: {name!r}")
        info = source.stat()
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(f"No es un archivo regular independiente: {name!r}")
        with source.open("rb") as stream:
            hashes[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    return hashes


def executable(name):
    """Descarta ejecutables situados en el propio checkout y lanzadores .cmd."""
    path = shutil.which(name + ".exe" if os.name == "nt" else name)
    if not path or Path(path).resolve().is_relative_to(ROOT):
        raise ValueError(f"No se encontró un ejecutable de confianza para {name}.")
    return path


def git(*args):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    return subprocess.check_output(
        [executable("git"), "--no-optional-locks", "--no-lazy-fetch", "--no-replace-objects", "-c",
         "core.fsmonitor=false", *args], cwd=ROOT, timeout=30, env=env,
    ).decode("utf-8")


def files(*args):
    """Las listas NUL de Git conservan nombres con espacios y caracteres especiales."""
    return set(git(*args, "-z", "--").split("\0")) - {""}


def snapshot():
    """Identifica el estado actual. La base aprobada de la ficha se coteja aparte."""
    preflight(ROOT)
    if Path(git("rev-parse", "--show-toplevel").strip()).resolve() != ROOT:
        raise ValueError("El checkout no corresponde a la raíz del auxiliar.")
    if files("ls-files", "--unmerged"):
        raise ValueError("Resuelve el conflicto antes de probar.")
    head = git("rev-parse", "--verify", "HEAD").strip()
    new = files("ls-files", "--others", "--exclude-standard")
    index = git("ls-files", "--stage", "-z")
    modes = {}
    for entry in index.split("\0")[:-1]:
        fields, path = entry.split("\t", 1)
        mode = fields.split()[0]
        if mode not in {"100644", "100755"}:
            raise ValueError(f"Modo de archivo no admitido: {path!r}")
        modes[path] = int(mode[-3:], 8)
    names = (modes.keys() - files("ls-files", "--deleted")) | new
    return {
        "branch": git("branch", "--show-current").strip(),
        "head": head, "untracked": sorted(new), "files": inventory(ROOT, names),
        "deleted": sorted(files("ls-tree", "-r", "--name-only", head) - names),
        "index": hashlib.sha256(index.encode()).hexdigest(), "modes": modes,
    }


def review_identity(manifest):
    """Identifica los archivos revisados aunque cambien el índice, HEAD o el seguimiento."""
    branch = manifest["branch"]
    task = registered = None
    if branch.startswith("issue-"):
        planner = runpy.run_path(str(ROOT / ".opencode/planner_git.py"))
        if planner["WORK_BRANCH"].fullmatch(branch) and not planner["close_task"](branch):
            # Solo se excluye la ficha tras validar sus secciones 1 y 2 y su historial.
            review = planner["scope"](branch)
            if review.head != manifest["head"] or not review.registered:
                raise ValueError("Revisa el registro y HEAD antes de comparar el cambio.")
            task, registered = review.task, review.registered
    files = {path: (sha, manifest["modes"].get(path, 0o644))
             for path, sha in manifest["files"].items() if path != task}
    content = json.dumps([branch, registered, files], sort_keys=True).encode()
    return {"branch": branch, "head": manifest["head"], "spec_commit": registered,
            "review_sha256": hashlib.sha256(content).hexdigest()}


def docker_client(config):
    """Usa solo el motor local y un perfil vacío, sin proxies ni credenciales del usuario."""
    host = ("npipe:////./pipe/dockerDesktopLinuxEngine" if os.name == "nt"
            else "unix:///var/run/docker.sock")
    return [executable("docker"), "--config", str(config), "--host", host]


def docker(client, *args):
    return subprocess.check_output([*client, *args], timeout=30, text=True, encoding="utf-8").strip()


def checked_image(client):
    """Fija el ID local para evitar que un cambio de etiqueta altere la ejecución."""
    info, = json.loads(docker(client, "image", "inspect", IMAGE))
    config = info["Config"]
    if (not re.fullmatch(r"sha256:[a-f0-9]{64}", info["Id"])
            or (config.get("Labels") or {}).get("miinflacion.checks") != "r2"
            or config.get("Volumes") or info["Os"] != "linux"):
        raise ValueError("Reconstruye la imagen local desde el Dockerfile revisado.")
    return info["Id"]


def notebook_reference(branch, head, *, pr_base=None):
    """Obtiene el blob local de la base aprobada o del ancestro común en mantenimiento."""
    # Se carga solo el auxiliar protegido. El notebook se trata como bytes en el host.
    planner = runpy.run_path(str(ROOT / ".opencode/planner_git.py"))
    match = planner["WORK_BRANCH"].fullmatch(branch)
    if pr_base is not None:
        for oid in (head, pr_base):
            planner["validated"](r"[0-9a-f]{40}|[0-9a-f]{64}", oid, "SHA del PR")
        base = git("merge-base", pr_base, head).strip()
        if match and not planner["close_task"](branch):
            task = f"tasks/TASK-{match[1]}.md"
            section, _ = planner["protected_sections"](git("show", f"{head}:{task}"))
            if planner["approved_base"](section) != base or planner["field"](section, "Rama Git") != branch:
                raise ValueError("La base o rama del PR no coincide con la ficha.")
    elif match:
        review = planner["scope"](branch)
        if review.head != head:
            raise ValueError("HEAD cambió durante la comprobación.")
        base = review.base
    else:
        base = git("merge-base", planner["MAIN_REF"], head).strip()

    entry = git("ls-tree", base, "--", NOTEBOOK)
    if not entry.startswith("100644 blob "):
        raise ValueError("Falta el notebook regular en la base.")
    data = git("cat-file", "blob", f"{base}:{NOTEBOOK}").encode("utf-8")
    return {"commit": base, "sha256": hashlib.sha256(data).hexdigest()}, data


def archive(inputs, baseline=None):
    """Transfiere archivos regulares con su modo Git, sin los +x que añade Windows."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for path, (digest, mode) in inputs.items():
            data = baseline if path == BASELINE else (ROOT / path).read_bytes()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Cambio durante la copia de {path!r}.")
            item = tarfile.TarInfo(path)
            item.size, item.mode = len(data), mode
            tar.addfile(item, io.BytesIO(data))
    return buffer.getvalue()


def verify_volume(client, holder, inputs):
    """Contrasta la copia sin extraer archivos del contenedor sobre el host."""
    data = subprocess.check_output([*client, "cp", f"{holder}:/work/.", "-"], timeout=30)
    actual = {}
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for item in tar:
            if item.isdir():
                continue
            if not item.isfile():
                raise ValueError("Archivo especial en el volumen.")
            with tar.extractfile(item) as stream:
                actual[item.name.removeprefix("./")] = (
                    hashlib.file_digest(stream, "sha256").hexdigest(), item.mode,
                )
    if actual != inputs:
        raise ValueError("El volumen de pruebas difiere del inventario.")


def run_container(client, image, inputs, check, *, baseline=None):
    """Un contenedor sin arrancar conserva el volumen hasta su verificación final."""
    name = "miinflacion-check-" + uuid.uuid4().hex
    holder = name + "-data"
    flags = [
        "--pull=never", "--network=none", "--user=65534:65534", "--read-only",
        "--cap-drop=ALL", "--security-opt=no-new-privileges", "--cpus=1",
        "--memory=1g", "--pids-limit=128", "--workdir=/work",
        "--entrypoint=/usr/local/bin/python",
    ]
    try:
        # Docker cp crea la copia en el volumen anónimo. No se monta ninguna ruta del host.
        docker(client, "create", "--name", holder, "--volume=/work", *flags, image, "-V")
        subprocess.run([*client, "cp", "-", f"{holder}:/work"], input=archive(inputs, baseline),
                       timeout=30, check=True)
        verify_volume(client, holder, inputs)
        args = [
            "run", "--rm", "--name", name, *flags, "--volumes-from", f"{holder}:ro",
            "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=128m",
            image, "-I", "-B", "-c", START, *VERSIONS, *CHECKS[check],
        ]
        result = subprocess.run([*client, *args], timeout=TIMEOUT, stdin=subprocess.DEVNULL, check=False)
        verify_volume(client, holder, inputs)
    finally:
        # Si expira el cliente, el proceso del contenedor puede seguir vivo.
        for own in (name, holder):
            if docker(client, "ps", "-aq", "--filter", f"name=^/{own}$"):
                docker(client, "rm", "-fv", own)
    if result.returncode not in {0, 1}:
        raise ValueError(f"Fallo del entorno Docker (código {result.returncode}).")
    return result.returncode


def run_check(check):
    """Limita la copia de cada prueba a sus entradas y registra la referencia utilizada."""
    temp = Path(tempfile.gettempdir()).resolve()
    if temp.is_relative_to(ROOT):
        raise ValueError("El directorio temporal debe estar fuera del proyecto.")
    with tempfile.TemporaryDirectory(prefix="miinflacion-", dir=temp) as folder:
        client = docker_client(Path(folder) / "docker")
        image = checked_image(client)
        manifest = snapshot()
        identity = review_identity(manifest)
        reference = baseline = None
        has_tests = any(re.fullmatch(r"tests/test_notebook_[^/]*[.]py", path) for path in manifest["files"])
        if check == "notebook" and not has_tests:
            raise ValueError("No hay pruebas tests/test_notebook_*.py.")
        if has_tests and check != "ruff":
            missing = EXTRA - manifest["files"].keys()
            if missing:
                raise ValueError(f"Faltan entradas del notebook: {sorted(missing)}")
            branch = manifest["branch"]
            reference, baseline = notebook_reference(branch, manifest["head"])
            manifest["reference"] = reference

        # Cada ejecución conserva su volumen y contenedor propios. Solo un fallo
        # ordinario (1) permite seguir. Un bloqueo o cambio del árbol interrumpe el lote.
        results = {}
        selected = ("pytest", "ruff") if check == "all" else (check,)
        for name in selected:
            inputs = {
                path: (sha, manifest["modes"].get(path, 0o644))
                for path, sha in manifest["files"].items()
                if path.startswith("tests/") or
                (reference and name != "ruff" and path in EXTRA) or
                (name != "ruff" and path.startswith("data/silver/") and path.endswith(".csv"))
            }
            if not inputs:
                raise ValueError("No hay archivos para comprobar.")
            if reference and name != "ruff":
                inputs[BASELINE] = (reference["sha256"], 0o644)
                code = run_container(client, image, inputs, name, baseline=baseline)
            else:
                code = run_container(client, image, inputs, name)
            current = snapshot()
            if reference:
                current["reference"], _ = notebook_reference(branch, current["head"])
            if current != manifest:
                raise ValueError("Cambió el checkout. Descarta los resultados.")
            results[name] = {"exit": code, "result": "FAILED" if code else "PASSED",
                             "inputs": sorted(inputs)}
    code = max(item["exit"] for item in results.values())
    digest = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
    print(json.dumps({
        "check": check, "result": "PASSED" if code == 0 else "FAILED", "exit": code,
        "reference": reference,
        **identity, "sha256": digest, "image": image,
        "python": VERSIONS[0], "pytest": VERSIONS[1], "ruff": VERSIONS[2],
        **({"checks": results} if check == "all" else {"inputs": results[check]["inputs"]}),
        "untracked": manifest["untracked"],
        "deleted": manifest["deleted"], "integrity": "OK", "cleanup": "OK",
    }))
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=["preflight", "identity", "all", *CHECKS])
    args = parser.parse_args()
    if Path.cwd().resolve() != ROOT:
        parser.error("Ejecuta el auxiliar desde la raíz.")
    if args.action == "preflight":
        preflight(ROOT)
        print("Sin alias ni archivos de entorno detectados fuera de .git.")
        return 0
    if args.action == "identity":
        # Consulta local del Planner. No arranca Docker ni ejecuta código de producto.
        manifest = snapshot()
        print(json.dumps({**review_identity(manifest), "untracked": manifest["untracked"],
                          "deleted": manifest["deleted"]}))
        return 0
    return run_check(args.action)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.TimeoutExpired as exc:
        print(f"BLOCKED: tiempo de espera agotado ({exc.timeout} s).", file=sys.stderr)
        sys.exit(125)
    except (ValueError, KeyError, OSError, tarfile.TarError, subprocess.SubprocessError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        sys.exit(125)
