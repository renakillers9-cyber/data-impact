"""Limpieza auditable, filtros y métricas. No contiene elementos Streamlit."""

import numpy as np
import pandas as pd
from pandas import json_normalize
from datetime import datetime
from zoneinfo import ZoneInfo

from src.config import FIELDS, YEAR


def _numero_chileno(series: pd.Series) -> pd.Series:
    """Acepta el punto decimal de la API y coma decimal con miles chilenos."""
    text = series.astype("string").str.strip().str.replace("\u00a0", "", regex=False)
    comma = text.str.contains(",", na=False)
    text.loc[comma] = text.loc[comma].str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(text, errors="coerce")


def limpiar_datos(data_json: dict) -> tuple[pd.DataFrame, dict]:
    """Aplana result.records y descarta datos no interpretables sin imputarlos.

    El recurso es de 2025. La fecha creada identifica el año, no el día de
    una transferencia. Las toneladas describen cantidades declaradas.
    """
    try:
        df = json_normalize(data_json["result"]["records"])
    except (KeyError, TypeError) as exc:
        raise ValueError("Se esperaba un JSON CKAN con result.records.") from exc
    missing = sorted(set(FIELDS) - set(df.columns))
    if missing:
        raise ValueError("Faltan columnas de origen: " + ", ".join(missing))
    df = df[FIELDS].copy()
    audit = {"recibidos": len(df)}
    text_cols = ["id_vu", "region", "comuna", "cut", "rubro", "unidad_abreviacion", "estado"]
    for col in text_cols:
        df[col] = df[col].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
        df[col] = df[col].replace({"": pd.NA, "ND": pd.NA, "N/D": pd.NA, "null": pd.NA})
    df["cantidad_transferencia"] = _numero_chileno(df["cantidad_transferencia"])
    df["ano"] = pd.to_numeric(df["ano"], errors="coerce")
    df["_id"] = pd.to_numeric(df["_id"], errors="coerce")
    before = len(df)
    df = df.dropna(subset=FIELDS).copy()
    audit["nulos_o_conversion_invalida"] = before - len(df)
    before = len(df)
    df = df.loc[(df["ano"] == YEAR) & (df["_id"] > 0) & (df["_id"] % 1 == 0)].copy()
    audit["ano_o_id_invalido"] = before - len(df)
    before = len(df)
    df = df.loc[np.isfinite(df["cantidad_transferencia"]) & (df["cantidad_transferencia"] >= 0)].copy()
    audit["cantidad_negativa_o_no_finita"] = before - len(df)
    df["unidad_abreviacion"] = df["unidad_abreviacion"].str.lower()
    factors = {"kg": 0.001, "t": 1.0, "ton": 1.0, "tonelada": 1.0, "toneladas": 1.0}
    before = len(df)
    df = df.loc[df["unidad_abreviacion"].isin(factors)].copy()
    audit["unidad_no_reconocida"] = before - len(df)
    before = len(df)
    df = df.drop_duplicates(subset=["_id"]).copy()
    audit["ids_duplicados"] = before - len(df)
    df["ano"] = df["ano"].astype(int)
    df["_id"] = df["_id"].astype(int)
    df["cut"] = df["cut"].str.zfill(5)
    # Columna calculada obligatoria: unifica unidades usando NumPy.
    df["toneladas"] = np.multiply(df["cantidad_transferencia"], df["unidad_abreviacion"].map(factors).astype(float))
    df["fecha_referencia"] = pd.to_datetime(df["ano"].astype(str) + "-01-01", format="%Y-%m-%d", errors="coerce")
    df = df.sort_values("_id").reset_index(drop=True)
    audit["validos"] = len(df)
    audit["descartados"] = audit["recibidos"] - audit["validos"]
    audit["ceros_conservados"] = int(df["toneladas"].eq(0).sum())
    return df, audit


def filtrar_datos(df, regiones, comunas, rubros, estados):
    """Una lista vacía significa ninguna selección, nunca todos los datos."""
    return df.loc[
        df["region"].isin(regiones) & df["comuna"].isin(comunas)
        & df["rubro"].isin(rubros) & df["estado"].isin(estados)
    ].copy()


def por_establecimiento(df):
    return df.groupby(["region", "comuna", "id_vu"], as_index=False, observed=True)["toneladas"].sum()


def por_comuna(df):
    return df.groupby(["region", "comuna", "cut"], as_index=False, observed=True)["toneladas"].sum().sort_values("toneladas", ascending=False)


def calcular_metricas(df, referencia):
    """Referencia nacional con los mismos rubros y estados físicos.

    La diferencia relativa compara medias por establecimiento reportante.
    No es una variación temporal ni una tasa por población.
    """
    total = float(df["toneladas"].sum())
    total_ref = float(referencia["toneladas"].sum())
    establishments, ref_establishments = por_establecimiento(df), por_establecimiento(referencia)
    mean = float(establishments["toneladas"].mean()) if len(establishments) else None
    ref_mean = float(ref_establishments["toneladas"].mean()) if len(ref_establishments) else None
    delta = (mean / ref_mean - 1) * 100 if mean is not None and ref_mean and ref_mean > 0 else None
    communes = por_comuna(df)
    leader = communes.iloc[0] if len(communes) else None
    return {
        "total": total, "participacion": 100 * total / total_ref if total_ref > 0 else None,
        "promedio": mean, "promedio_nacional": ref_mean, "diferencia_pct": delta,
        "establecimientos": len(establishments), "comunas": len(communes),
        "comuna_principal": str(leader["comuna"]) if leader is not None else None,
        "region_principal": str(leader["region"]) if leader is not None else None,
        "concentracion_pct": 100 * float(leader["toneladas"]) / total if leader is not None and total > 0 else None,
    }


def datos_originales_filtrados(payload, df):
    """Conserva los valores originales de las filas válidas seleccionadas."""
    raw = json_normalize(payload["result"]["records"])
    return raw.loc[pd.to_numeric(raw["_id"], errors="coerce").isin(df["_id"])].copy()


def exportar_csv(df):
    """CSV UTF-8 con BOM, punto y coma y coma decimal para Excel en español."""
    return df.to_csv(index=False, sep=";", decimal=",", date_format="%Y-%m-%d").encode("utf-8-sig")


def formato(valor, decimales=1):
    if valor is None or not np.isfinite(valor):
        return "Sin base"
    return f"{valor:,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fecha_consulta(iso):
    return datetime.fromisoformat(iso).astimezone(ZoneInfo("America/Santiago")).strftime("%d/%m/%Y a las %H:%M (Chile)")
