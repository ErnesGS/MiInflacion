"""Ejecución selectiva del EDA para pruebas dentro del contenedor o del runner de CI."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = "01_eda_ipc.ipynb"
BRONZE = ROOT / "data/raw/ipc_nacional_2026-12-10.csv"


def ejecutar_celdas(ids, *, base=False, parametros=None):
    """Ejecuta celdas Python en orden y devuelve su espacio de nombres independiente.

    Los parámetros se inyectan antes de la primera celda. Las celdas pueden
    reasignarlos, por lo que conviene omitir la configuración al probar filtros.
    """
    path = ROOT / ("baseline" if base else "notebooks") / NOTEBOOK
    cells = {}
    for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]:
        if cell["cell_type"] == "code" and cell.get("id"):
            key = cell["id"]
            if key in cells:
                raise ValueError(f"Identificador duplicado en {path.name}: {key}")
            cells[key] = "".join(cell["source"])

    if not ids or isinstance(ids, str):
        raise ValueError("Indica una secuencia de identificadores de celda.")
    namespace = {"__name__": "__main__", **(parametros or {})}
    for key in ids:
        if key not in cells:
            raise ValueError(f"Falta la celda Python {key} en {path}")
        # Ejecución deliberada de Python en el entorno de pruebas aislado.
        code = compile(cells[key], f"{path}#{key}", "exec")
        exec(code, namespace)  # noqa: S102
    return namespace
