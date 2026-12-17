from uuid import uuid4
from fastapi.testclient import TestClient

from aplicacion.principal import app

cliente = TestClient(app)


def datos_lugar():
    return {
        "nombre": f"Restaurante de prueba {uuid4().hex[:8]}",
        "categoria": "restaurante",
        "latitud": 20.5888,
        "longitud": -100.3899,
        "ciudad": "Queretaro",
        "estado": "Queretaro",
        "pais": "Mexico",
    }


def test_crear_y_consultar_lugar():
    respuesta = cliente.post("/api/v1/lugares", json=datos_lugar())
    assert respuesta.status_code == 201

    lugar = respuesta.json()
    identificador = lugar["identificador"]

    consulta = cliente.get(f"/api/v1/lugares/{identificador}")
    assert consulta.status_code == 200
    assert consulta.json()["nombre"].startswith("Restaurante de prueba ")


def test_listar_lugares():
    respuesta = cliente.get("/api/v1/lugares")
    assert respuesta.status_code == 200
    assert "elementos" in respuesta.json()


def test_validar_coordenadas():
    datos = datos_lugar()
    datos["latitud"] = 120

    respuesta = cliente.post("/api/v1/lugares", json=datos)
    assert respuesta.status_code == 422


def test_actualizar_lugar():
    creado = cliente.post("/api/v1/lugares", json=datos_lugar())
    identificador = creado.json()["identificador"]

    respuesta = cliente.patch(
        f"/api/v1/lugares/{identificador}",
        json={"nombre": "Restaurante actualizado"},
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["nombre"] == "Restaurante actualizado"


def test_desactivar_lugar():
    creado = cliente.post("/api/v1/lugares", json=datos_lugar())
    identificador = creado.json()["identificador"]

    respuesta = cliente.patch(
        f"/api/v1/lugares/{identificador}/estado",
        json={"activo": False},
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["activo"] is False


def test_eliminar_es_baja_logica():
    creado = cliente.post("/api/v1/lugares", json=datos_lugar())
    identificador = creado.json()["identificador"]

    respuesta = cliente.delete(f"/api/v1/lugares/{identificador}")
    assert respuesta.status_code == 204

    consulta = cliente.get(f"/api/v1/lugares/{identificador}")
    assert consulta.status_code == 200
    assert consulta.json()["activo"] is False
