"""Regresiones de la base oficial del IPC en la transformación Silver del EDA."""

import pandas as pd
from notebook_checks import BRONZE, ejecutar_celdas

# Celdas de importación, preparación, filtros y transformación del Silver.
# Se omiten las celdas de configuración, descarga, gráficos y exportación.
CELDAS_SILVER = (
    "aaf9dd01",
    "413fc619",
    "723bd18e",
    "56260dca",
    "63527f12",
    "6c8b4152",
    "a3a62113",
)
COLUMNAS_SILVER = (
    "codigo",
    "categoria",
    "medida",
    "mes",
    "valor",
    "ambito",
    "base_ipc",
)
CLAVE_SILVER = ("ambito", "codigo", "mes", "base_ipc", "medida")
MEDIDAS_ESPERADAS = {
    "Índice",
    "Variación mensual",
    "Variación anual",
    "Variación en lo que va de año",
}


def leer_bronze_texto() -> pd.DataFrame:
    """Lee la copia Bronze versionada como texto, sin interpretar números."""
    return pd.read_csv(BRONZE, dtype="string")


def ejecutar_silver(
    bronze: pd.DataFrame,
    *,
    limitar: bool,
    fecha_inicio: str,
    fecha_fin: str | None,
    base: bool = False,
) -> pd.DataFrame:
    """Ejecuta las celdas Silver sobre una copia independiente de la entrada."""
    parametros = {
        "bronze": bronze.copy(),
        "LIMITAR_PERIODO_DATOS": limitar,
        "FECHA_INICIO": fecha_inicio,
        "FECHA_FIN": fecha_fin,
    }
    estado = ejecutar_celdas(CELDAS_SILVER, base=base, parametros=parametros)
    return estado["silver"]


def test_p01_base_ipc_con_filtro_de_periodo() -> None:
    """P-01 / AC-01: la ventana filtrada conserva su alcance y la base oficial."""
    silver = ejecutar_silver(
        leer_bronze_texto(),
        limitar=True,
        fecha_inicio="2026M01",
        fecha_fin="2026M10",
    )

    meses_esperados = [f"2026-{mes:02d}" for mes in range(1, 11)]
    assert len(silver) == 240
    assert sorted(silver["mes"].unique().tolist()) == meses_esperados
    assert pd.api.types.is_integer_dtype(silver["base_ipc"])
    assert silver["base_ipc"].unique().tolist() == [2025]


def test_p02_base_ipc_sin_filtro_con_mes_anterior() -> None:
    """P-02 / AC-02: sin filtro el grupo 01 conserva ambos meses y la base oficial."""
    # Cabecera de la tabla 76125 y dos observaciones de índice del grupo 01;
    # 2024M12 queda antes de la base 2025 para probar que no se deriva del mes.
    # Una observación de índice en 2026M01 completa cada grupo restante para
    # superar la validación de los seis grupos antes de filtrar períodos.
    bronze = pd.DataFrame(
        {
            "Grupos ECOICOP ver.2": [
                "01 Alimentos y bebidas no alcohólicas",
                "01 Alimentos y bebidas no alcohólicas",
                "02 Bebidas alcohólicas y tabaco",
                "04 Vivienda, agua, electricidad, gas y otros combustibles",
                "07 Transporte",
                "09 Actividades recreativas, deporte y cultura",
                "11 Restaurantes y servicios de alojamiento",
            ],
            "Tipo de dato": [
                "Índice",
                "Índice",
                "Índice",
                "Índice",
                "Índice",
                "Índice",
                "Índice",
            ],
            "Periodo": [
                "2024M12",
                "2026M01",
                "2026M01",
                "2026M01",
                "2026M01",
                "2026M01",
                "2026M01",
            ],
            "Total": [
                "97,5",
                "102,5",
                "100,0",
                "100,0",
                "100,0",
                "100,0",
                "100,0",
            ],
        },
        dtype="string",
    )
    silver = ejecutar_silver(
        bronze,
        limitar=False,
        fecha_inicio="2025M01",
        fecha_fin=None,
    )

    silver_01 = silver.loc[silver["codigo"] == "01"]
    assert len(silver_01) == 2
    assert silver_01["mes"].tolist() == ["2024-12", "2026-01"]
    assert silver_01["valor"].tolist() == [97.5, 102.5]
    assert pd.api.types.is_integer_dtype(silver["base_ipc"])
    assert silver_01["base_ipc"].tolist() == [2025, 2025]


def test_p03_resultado_silver_igual_a_la_base() -> None:
    """P-03 / AC-03: el cambio no altera el Silver de la ventana habitual."""
    bronze = leer_bronze_texto()
    parametros = {
        "limitar": True,
        "fecha_inicio": "2025M01",
        "fecha_fin": None,
    }
    actual = ejecutar_silver(bronze, **parametros)
    referencia = ejecutar_silver(bronze, base=True, **parametros)

    for silver in (actual, referencia):
        assert len(silver) == 528
        assert list(silver.columns) == list(COLUMNAS_SILVER)
        assert set(silver["medida"]) == MEDIDAS_ESPERADAS
        assert not silver.duplicated(subset=list(CLAVE_SILVER)).any()

    claves = list(CLAVE_SILVER)
    actual = actual.sort_values(claves).reset_index(drop=True)
    referencia = referencia.sort_values(claves).reset_index(drop=True)
    pd.testing.assert_frame_equal(actual, referencia, check_exact=True)
