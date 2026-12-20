"""Comprueba el árbol y ejecuta comprobaciones aisladas en Docker local desde la raíz."""

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "miinflacion-checks:r1"
TIMEOUT = 120
CHECKS = {
    "pytest": ("pytest", "--disable-plugin-autoload", "-p", "no:cacheprovider", "-q", "tests"),
    "ruff": ("ruff", "check", "--isolated", "--no-fix", "--no-cache", "tests"),
}
VERSIONS = ("3.14.5", "9.2.0", "0.17.6")

# Se comprueban las versiones en el propio contenedor antes de importar el
# proyecto. -I impide resolver módulos de la copia en el arranque de Python.
START = """
import os, platform, sys
from importlib.metadata import PackageNotFoundError, version
try:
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
        [executable("git"), "--no-optional-locks", "--no-lazy-fetch", "-c",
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
        "head": head, "untracked": sorted(new), "files": inventory(ROOT, names),
        "deleted": sorted(files("ls-tree", "-r", "--name-only", head) - names),
        "index": hashlib.sha256(index.encode()).hexdigest(), "modes": modes,
    }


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
            or (config.get("Labels") or {}).get("miinflacion.checks") != "r1"
            or config.get("Volumes") or info["Os"] != "linux"):
        raise ValueError("Reconstruye la imagen local desde el Dockerfile revisado.")
    return info["Id"]


def archive(inputs):
    """Transfiere archivos regulares con su modo Git, sin los +x que añade Windows."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for path, (digest, mode) in inputs.items():
            data = (ROOT / path).read_bytes()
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


def run_container(client, image, inputs, check):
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
        subprocess.run([*client, "cp", "-", f"{holder}:/work"], input=archive(inputs),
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
    """Calcula la identidad completa, pero solo expone las pruebas y Silver."""
    temp = Path(tempfile.gettempdir()).resolve()
    if temp.is_relative_to(ROOT):
        raise ValueError("El directorio temporal debe estar fuera del proyecto.")
    with tempfile.TemporaryDirectory(prefix="miinflacion-", dir=temp) as folder:
        client = docker_client(Path(folder) / "docker")
        image = checked_image(client)
        manifest = snapshot()
        # Cada ejecución conserva su volumen y contenedor propios. Solo un fallo
        # ordinario (1) permite seguir. Un bloqueo o cambio del árbol interrumpe el lote.
        results = {}
        for name in (CHECKS if check == "all" else (check,)):
            inputs = {
                path: (sha, manifest["modes"].get(path, 0o644))
                for path, sha in manifest["files"].items()
                if path.startswith("tests/") or
                (name == "pytest" and path.startswith("data/silver/") and path.endswith(".csv"))
            }
            if not inputs:
                raise ValueError("No hay archivos para comprobar.")
            code = run_container(client, image, inputs, name)
            if snapshot() != manifest:
                raise ValueError("Cambió el checkout. Descarta los resultados.")
            results[name] = {"exit": code, "result": "FAILED" if code else "PASSED",
                             "inputs": sorted(inputs)}
    code = max(item["exit"] for item in results.values())
    digest = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
    print(json.dumps({
        "check": check, "result": "PASSED" if code == 0 else "FAILED", "exit": code,
        "head": manifest["head"], "sha256": digest, "image": image,
        "python": VERSIONS[0], "pytest": VERSIONS[1], "ruff": VERSIONS[2],
        **({"checks": results} if check == "all" else {"inputs": results[check]["inputs"]}),
        "untracked": manifest["untracked"],
        "deleted": manifest["deleted"], "integrity": "OK", "cleanup": "OK",
    }))
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=["preflight", "all", *CHECKS])
    args = parser.parse_args()
    if Path.cwd().resolve() != ROOT:
        parser.error("Ejecuta el auxiliar desde la raíz.")
    if args.action == "preflight":
        preflight(ROOT)
        print("Sin alias ni archivos de entorno detectados fuera de .git.")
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
