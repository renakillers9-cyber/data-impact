"""Fuente pública y alcance explícito del proyecto."""

from pathlib import Path

API_URL = "https://datos.gob.cl/api/3/action/datastore_search"
RESOURCE_ID = "8d893d0f-ae37-459d-be3e-e10d22526a51"
DATASET_URL = "https://datos.gob.cl/dataset/afafa3fb-a442-4fa5-99c8-222081f230b6"
RESOURCE_URL = f"{DATASET_URL}/resource/{RESOURCE_ID}"
YEAR = 2025
FIELDS = [
    "_id", "ano", "id_vu", "region", "comuna", "cut", "rubro",
    "cantidad_transferencia", "unidad_abreviacion", "estado",
]
SNAPSHOT_PATH = Path(__file__).resolve().parents[1] / "data" / "residuos_2025.json.gz"
