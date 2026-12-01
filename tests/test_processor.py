import io

import pandas as pd
import pytest

from src.data_processor import calcular_metricas, exportar_csv, filtrar_datos, limpiar_datos


def row(rid=1, **changes):
    value = {"_id": rid, "ano": "2025", "id_vu": str(rid), "region": "Norte", "comuna": "Comuna A",
             "cut": "2101", "rubro": "Minería", "cantidad_transferencia": "1000", "unidad_abreviacion": "kg", "estado": "sólido"}
    return value | changes


def clean(rows):
    return limpiar_datos({"result": {"records": rows}})


def test_limpieza_nulos_formatos_unidades_fecha_y_auditoria():
    rows = [row(1, cantidad_transferencia="1.234,5", region=" Norte\u00a0 "), row(2, cantidad_transferencia="2.5", unidad_abreviacion="t"),
            row(3, cantidad_transferencia=None), row(4, cantidad_transferencia="texto"), row(5, cantidad_transferencia="-1"),
            row(6, cantidad_transferencia="inf"), row(7, unidad_abreviacion="litros"), row(8, ano="2024"),
            row(9, region=" "), row(10, cantidad_transferencia="0"), row(10, cantidad_transferencia="0")]
    df, audit = clean(rows)
    assert df.toneladas.tolist() == pytest.approx([1.2345, 2.5, 0])
    assert not df.isna().any().any()
    assert df.region.tolist() == ["Norte"] * 3
    assert df.cut.tolist() == ["02101"] * 3
    assert all(df.fecha_referencia == pd.Timestamp("2025-01-01"))
    assert audit["recibidos"] == 11 and audit["validos"] == 3 and audit["descartados"] == 8
    assert audit["nulos_o_conversion_invalida"] == 3
    assert audit["ids_duplicados"] == 1 and audit["ceros_conservados"] == 1


def test_metricas_agrupan_establecimientos_y_usar_referencia_nacional():
    df, _ = clean([row(1, id_vu="10"), row(2, id_vu="10", cantidad_transferencia="3000"),
                   row(3, region="Sur", comuna="Comuna B", id_vu="20", cantidad_transferencia="6000")])
    selected = filtrar_datos(df, ["Norte"], ["Comuna A"], ["Minería"], ["sólido"])
    m = calcular_metricas(selected, df)
    assert m["total"] == 4 and m["establecimientos"] == 1
    assert m["promedio"] == 4 and m["promedio_nacional"] == 5
    assert m["diferencia_pct"] == pytest.approx(-20)
    assert m["participacion"] == 40 and m["concentracion_pct"] == 100


def test_seleccion_vacia_y_denominador_cero():
    df, _ = clean([row(1, cantidad_transferencia="0")])
    m = calcular_metricas(df, df)
    assert m["diferencia_pct"] is None and m["participacion"] is None
    empty = filtrar_datos(df, [], ["Comuna A"], ["Minería"], ["sólido"])
    m = calcular_metricas(empty, df)
    assert m["promedio"] is None and m["comuna_principal"] is None


def test_csv_se_puede_leer_y_respeta_filas():
    df, _ = clean([row(1, cantidad_transferencia="1234.5")])
    data = exportar_csv(df)
    assert data.startswith(b"\xef\xbb\xbf")
    decoded = pd.read_csv(io.BytesIO(data), sep=";", decimal=",")
    assert len(decoded) == 1 and decoded.iloc[0].toneladas == pytest.approx(1.2345)


def test_esquema_incompleto_da_error_claro():
    with pytest.raises(ValueError, match="Faltan columnas"):
        clean([{"_id": 1}])
