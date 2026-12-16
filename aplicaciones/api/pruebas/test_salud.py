from fastapi.testclient import TestClient

from aplicacion.principal import app

cliente = TestClient(app)


def test_salud_raiz_responde_ok() -> None:
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["estado"] == "ok"
    assert datos["servicio"] == "nexora-maps-api"


def test_salud_v1_responde_ok() -> None:
    respuesta = cliente.get("/api/v1/salud")
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "ok"