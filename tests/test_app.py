from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src import api_client
from src.data_processor import calcular_metricas, filtrar_datos, formato, limpiar_datos


@pytest.fixture
def app(monkeypatch):
    payload = api_client.leer_respaldo()
    monkeypatch.setattr(api_client, "cargar_datos", lambda mode: (payload, "Respaldo verificado", None))
    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=45).run()
    assert not at.exception
    return at, payload


def test_tabs_graficos_metricas_y_filtros_sin_errores(app):
    at, payload = app
    assert [t.label for t in at.tabs] == ["Resumen Ejecutivo", "Análisis Detallado", "Datos Crudos"]
    assert len(at.metric) == 4 and len(at.get("plotly_chart")) == 2
    assert len(at.get("imgs")) == 1
    at.selectbox(key="region").set_value("Antofagasta").run()
    assert not at.exception
    df, _ = limpiar_datos(payload)
    selected = filtrar_datos(df, ["Antofagasta"], df.comuna.unique(), df.rubro.unique(), df.estado.unique())
    expected = calcular_metricas(selected, df)
    assert at.metric[0].value == f"{formato(expected['total'], 0)} t"
    assert at.dataframe[-1].value.region.unique().tolist() == ["Antofagasta"]
    assert len(at.dataframe[-1].value) == len(selected)
    at.radio(key="vista").set_value("Registros originales de la API").run()
    assert not at.exception and "toneladas" not in at.dataframe[-1].value
    assert len(at.dataframe[-1].value) == len(selected)


def test_cambio_region_restablace_comuna_y_reset(app):
    at, _ = app
    at.selectbox(key="region").set_value("Antofagasta").run()
    at.selectbox(key="comuna").set_value("Calama").run()
    at.selectbox(key="region").set_value("Atacama").run()
    assert not at.exception and at.selectbox(key="comuna").value == "Todas las comunas"
    next(b for b in at.button if b.label == "Restablecer filtros").click().run()
    assert not at.exception and at.selectbox(key="region").value == "Todas las regiones"


def test_combinacion_sin_datos_no_falla(app):
    at, payload = app
    df, _ = limpiar_datos(payload)
    at.selectbox(key="region").set_value("Antofagasta").run()
    at.selectbox(key="comuna").set_value("Calama").run()
    present = set(df.loc[df.comuna.eq("Calama"), "rubro"])
    absent = next(x for x in df.rubro.unique() if x not in present)
    at.selectbox(key="rubro").set_value(absent).run()
    assert not at.exception and len(at.metric) == 0
    assert any("No hay datos" in i.value for i in at.info)
