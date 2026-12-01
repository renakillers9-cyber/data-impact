import gzip
import json

import pytest
import requests

from src import api_client as api
from test_processor import row


class Response:
    def __init__(self, records, total=3, success=True):
        self.payload = {"success": success, "result": {"records": records, "total": total}}
    def raise_for_status(self):
        pass
    def json(self):
        return self.payload


def test_paginacion_completa_con_orden_y_timeout(monkeypatch):
    calls = []
    def get(url, params, timeout):
        calls.append(params)
        assert timeout == (8, 35)
        return Response([row(1), row(2)] if params["offset"] == 0 else [row(3)])
    monkeypatch.setattr(api.requests, "get", get)
    result = api.obtener_datos(page_size=2)
    assert [c["offset"] for c in calls] == [0, 2]
    assert all(c["sort"] == "_id asc" for c in calls)
    assert len(result["result"]["records"]) == 3
    assert result["provenance"]["sha256_records"] == api.huella_registros(result["result"]["records"])


@pytest.mark.parametrize("kind", ["empty", "repeat", "change", "failure"])
def test_no_acepta_descarga_incompleta(monkeypatch, kind):
    def get(url, params, timeout):
        if params["offset"] == 0:
            return Response([row(1)], success=kind != "failure")
        return Response([] if kind == "empty" else [row(1)] if kind == "repeat" else [row(2)], total=4 if kind == "change" else 3)
    monkeypatch.setattr(api.requests, "get", get)
    with pytest.raises(api.ErrorAPI):
        api.obtener_datos(page_size=1)


def test_error_de_red_activa_respaldo_visible(monkeypatch):
    def fail(*args, **kwargs):
        raise requests.Timeout("test")
    monkeypatch.setattr(api.requests, "get", fail)
    payload, mode, warning = api.cargar_datos()
    assert payload["result"]["total"] > 0
    assert "falla" in mode and warning


def test_integridad_respaldo_y_no_inventa_datos(tmp_path):
    payload = api.leer_respaldo()
    payload["result"]["records"][0]["cantidad_transferencia"] = "999999999"
    path = tmp_path / "alterado.gz"
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(payload, f)
    with pytest.raises(api.ErrorAPI, match="integridad"):
        api.leer_respaldo(path)
