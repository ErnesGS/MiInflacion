import csv
from collections import Counter
from pathlib import Path

DIRECTORIO_SILVER = Path(__file__).resolve().parents[1] / "data" / "silver"
PATRON_SILVER_INE = "ipc_nacional_grupos_????-??-??.csv"
COLUMNAS_ESPERADAS = (
    "codigo",
    "categoria",
    "medida",
    "mes",
    "valor",
    "ambito",
    "base_ipc",
)
MEDIDAS_ESPERADAS = {
    "Índice",
    "Variación mensual",
    "Variación anual",
    "Variación en lo que va de año",
}
CLAVE_SERIE_MENSUAL = ("ambito", "codigo", "mes", "base_ipc", "medida")


def test_contrato_del_ipc_silver() -> None:
    """Comprueba el esquema, las medidas y la unicidad del Silver del INE."""
    # El nombre con fecha permite elegir la última descarga del INE.
    archivos_ine = (
        ruta for ruta in DIRECTORIO_SILVER.glob(PATRON_SILVER_INE) if ruta.is_file()
    )
    ruta_csv = max(archivos_ine, default=None)
    assert ruta_csv is not None, "Genera el CSV Silver desde la API del INE."

    with ruta_csv.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        assert sorted(lector.fieldnames or []) == sorted(COLUMNAS_ESPERADAS)
        filas = list(lector)

    assert filas, f"El CSV Silver {ruta_csv.name} debe contener registros."
    medidas_presentes = {fila["medida"] for fila in filas}
    medidas_ausentes = MEDIDAS_ESPERADAS - medidas_presentes
    assert not medidas_ausentes, f"Faltan medidas del INE {sorted(medidas_ausentes)}."

    # La medida distingue el índice de las tasas para el mismo grupo y mes.
    recuento_por_clave = Counter(
        tuple(fila[columna] for columna in CLAVE_SERIE_MENSUAL) for fila in filas
    )
    duplicadas = [
        clave for clave, recuento in recuento_por_clave.items() if recuento > 1
    ]
    assert not duplicadas, f"El CSV Silver contiene claves repetidas {duplicadas}."

