"""Regresiones de extracción y normalización de códigos ECOICOP del EDA."""

import pandas as pd
import pytest
from notebook_checks import BRONZE, ejecutar_celdas

GRUPOS_ESPERADOS = {
    "01": "Alimentos y bebidas no alcohólicas",
    "02": "Bebidas alcohólicas y tabaco",
    "04": "Vivienda, agua, electricidad, gas y otros combustibles",
    "07": "Transporte",
    "09": "Actividades recreativas, deporte y cultura",
    "11": "Restaurantes y servicios de alojamiento",
}
CELDAS_EDA = ("aaf9dd01", "413fc619", "ipc-04")
CELDAS_SILVER = (
    "aaf9dd01",
    "413fc619",
    "723bd18e",
    "56260dca",
    "63527f12",
    "6c8b4152",
    "a3a62113",
)


def bronze_sintetico(*, incluir_11: bool = True) -> pd.DataFrame:
    """Devuelve una observación de índice por grupo, con 011 para el grupo 11."""
    etiquetas = {
        "01": "01 Alimentos y bebidas no alcohólicas",
        "02": "02 Bebidas alcohólicas y tabaco",
        "04": "04 Vivienda, agua, electricidad, gas y otros combustibles",
        "07": "07 Transporte",
        "09": "09 Actividades recreativas, deporte y cultura",
        "11": "011 Restaurantes y servicios de alojamiento",
    }
    codigos = ["01", "02", "04", "07", "09"]
    if incluir_11:
        codigos.append("11")
    return pd.DataFrame(
        {
            "Grupos ECOICOP ver.2": [etiquetas[codigo] for codigo in codigos],
            "Tipo de dato": ["Índice"] * len(codigos),
            "Periodo": ["2025M01"] * len(codigos),
            "Total": ["100,0"] * len(codigos),
        },
        dtype="string",
    )


def test_p01_eda_normaliza_codigo_011_y_conserva_categoria() -> None:
    """P-01 / AC-01: el EDA acepta 011 como 11 y conserva la categoría."""
    estado = ejecutar_celdas(
        CELDAS_EDA,
        parametros={"bronze": bronze_sintetico()},
    )
    muestra = estado["muestra"]

    assert len(muestra) == 6
    assert sorted(muestra["codigo"].tolist()) == sorted(GRUPOS_ESPERADOS)
    fila_11 = muestra.loc[muestra["codigo"] == "11"].iloc[0]
    assert fila_11["codigo_ine"] == "011"
    assert fila_11["codigo"] == "11"
    assert fila_11["categoria"] == GRUPOS_ESPERADOS["11"]


def test_p02_silver_normaliza_codigo_011_y_conserva_categoria() -> None:
    """P-02 / AC-01: la ruta Silver acepta 011 como 11 sin filtro de período."""
    estado = ejecutar_celdas(
        CELDAS_SILVER,
        parametros={
            "bronze": bronze_sintetico(),
            "LIMITAR_PERIODO_DATOS": False,
            "FECHA_INICIO": "2025M01",
            "FECHA_FIN": None,
        },
    )
    silver = estado["silver"]

    assert len(silver) == 6
    assert sorted(silver["codigo"].tolist()) == sorted(GRUPOS_ESPERADOS)
    fila_11 = silver.loc[silver["codigo"] == "11"].iloc[0]
    assert fila_11["categoria"] == GRUPOS_ESPERADOS["11"]


def test_p03_carga_exige_los_seis_grupos_antes_de_filtrar() -> None:
    """P-03 / AC-02: la carga falla si falta el grupo 11 antes de filtrar."""
    with pytest.raises(ValueError) as error:
        ejecutar_celdas(
            ("aaf9dd01", "413fc619", "723bd18e"),
            parametros={
                "bronze": bronze_sintetico(incluir_11=False),
                "LIMITAR_PERIODO_DATOS": False,
                "FECHA_INICIO": "2025M01",
                "FECHA_FIN": None,
            },
        )

    assert "11" in str(error.value)


def test_p04_bronze_versionado_pasa_la_carga_de_los_seis_grupos() -> None:
    """P-04 / AC-02: el Bronze versionado termina la carga con seis grupos."""
    bronze = pd.read_csv(BRONZE, dtype="string")
    estado = ejecutar_celdas(
        CELDAS_SILVER,
        parametros={
            "bronze": bronze.copy(),
            "LIMITAR_PERIODO_DATOS": True,
            "FECHA_INICIO": "2025M01",
            "FECHA_FIN": None,
        },
    )
    silver = estado["silver"]

    assert set(silver["codigo"]) == set(GRUPOS_ESPERADOS)
    for codigo, categoria in GRUPOS_ESPERADOS.items():
        filas = silver.loc[silver["codigo"] == codigo]
        assert not filas.empty
        assert filas["categoria"].unique().tolist() == [categoria]
