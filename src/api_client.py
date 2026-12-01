"""Acceso HTTP, paginación completa y respaldo de datos reales.

Las peticiones requests.get están exclusivamente en este módulo.
El respaldo nunca se presenta como una consulta en vivo.
"""

import gzip
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import requests

from src.config import API_URL, FIELDS, RESOURCE_ID, SNAPSHOT_PATH


class ErrorAPI(RuntimeError):
    """La fuente no entregó una respuesta completa y válida."""


def huella_registros(records: list) -> str:
    """Huella reproducible del contenido, independiente de la compresión."""
    content = json.dumps(records, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def obtener_datos(url: str = API_URL, page_size: int = 10000) -> dict:
    """Consulta todas las páginas CKAN sin aceptar resultados truncados.

    El orden por _id estabiliza la paginación. El timeout limita esperas.
    Si la fuente cambia durante la lectura, falla en vez de mezclar páginas.
    """
    if not 1 <= page_size <= 10000:
        raise ValueError("page_size debe estar entre 1 y 10000")
    records, seen = [], set()
    total = None
    fields = None
    for _ in range(100):  # Límite explícito para evitar consultas infinitas.
        params = {
            "resource_id": RESOURCE_ID, "limit": page_size,
            "offset": len(records), "sort": "_id asc",
            "fields": ",".join(FIELDS), "include_total": "true",
        }
        try:
            response = requests.get(url, params=params, timeout=(8, 35))
            response.raise_for_status()
            payload = response.json()
        except (requests.RequestException, ValueError) as exc:
            raise ErrorAPI("No se pudo consultar la API de datos.gob.cl.") from exc
        if not isinstance(payload, dict) or payload.get("success") is not True:
            raise ErrorAPI("CKAN informó una consulta fallida.")
        result = payload.get("result", {})
        batch, current_total = result.get("records"), result.get("total")
        if not isinstance(batch, list) or not isinstance(current_total, int):
            raise ErrorAPI("La API cambió su estructura o no informó el total.")
        if result.get("total_was_estimated"):
            raise ErrorAPI("La fuente solo entregó un total estimado.")
        if total is None:
            total, fields = current_total, result.get("fields", [])
        if current_total != total:
            raise ErrorAPI("El recurso cambió durante la descarga. Vuelve a actualizar.")
        for row in batch:
            if not isinstance(row, dict) or any(field not in row for field in FIELDS):
                raise ErrorAPI("Faltan columnas obligatorias en la API.")
            rid = row["_id"]
            if rid is None or str(rid) in seen:
                raise ErrorAPI("La paginación repitió un identificador o lo omitió.")
            seen.add(str(rid))
        records.extend(batch)
        if len(records) == total and total > 0:
            return {
                "success": True,
                "result": {"records": records, "total": total, "fields": fields},
                "provenance": {
                    "api_url": url, "resource_id": RESOURCE_ID,
                    "fields": FIELDS, "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
                    "sha256_records": huella_registros(records),
                },
            }
        if not batch or len(records) > total:
            raise ErrorAPI("La API entregó una descarga vacía o incompleta.")
    raise ErrorAPI("El recurso excede el límite de seguridad de 100 páginas.")


def leer_respaldo(path: Path = SNAPSHOT_PATH) -> dict:
    """Lee una captura verificable, completa y obtenida de la misma API."""
    try:
        with gzip.open(path, "rt", encoding="utf-8") as file:
            payload = json.load(file)
        records = payload["result"]["records"]
        origin = payload["provenance"]
        if (origin["resource_id"] != RESOURCE_ID or not records
                or len(records) != payload["result"]["total"]
                or origin["sha256_records"] != huella_registros(records)):
            raise ValueError("Respaldo inconsistente")
        return payload
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ErrorAPI("El respaldo no está disponible o su integridad no es válida.") from exc


def cargar_datos(modo: str = "En línea") -> tuple[dict, str, str | None]:
    """Devuelve datos, modo efectivo y advertencia visible en la interfaz."""
    if modo == "Respaldo verificado":
        return leer_respaldo(), "Respaldo verificado", None
    if modo != "En línea":
        raise ValueError("Modo de datos desconocido")
    try:
        return obtener_datos(), "API en línea", None
    except ErrorAPI as exc:
        try:
            return leer_respaldo(), "Respaldo por falla de conexión", str(exc)
        except ErrorAPI as backup_error:
            raise ErrorAPI("Fallaron la API y el respaldo. Revisa la conexión y actualiza.") from backup_error
