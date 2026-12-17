"""Pruebas de integración HTTP del módulo de usuarios."""

from uuid import uuid4

from fastapi.testclient import TestClient

from aplicacion.principal import app

cliente = TestClient(app)


def datos_usuario():
    identificador = uuid4().hex[:10]
    return {
        "nombre": "Usuario",
        "apellido": "Prueba",
        "correo": f"{identificador}@ejemplo.com",
        "nombre_usuario": f"usr_{identificador}",
        "biografia": "Perfil de prueba.",
    }


def test_registrar_y_obtener_usuario():
    respuesta = cliente.post("/api/v1/usuarios", json=datos_usuario())

    assert respuesta.status_code == 201
    usuario = respuesta.json()
    assert usuario["activo"] is True
    assert usuario["nombre"] == "Usuario"

    consulta = cliente.get(f"/api/v1/usuarios/{usuario['id']}")
    assert consulta.status_code == 200
    assert consulta.json()["id"] == usuario["id"]


def test_correo_duplicado():
    datos = datos_usuario()

    primera = cliente.post("/api/v1/usuarios", json=datos)
    segunda = cliente.post("/api/v1/usuarios", json=datos)

    assert primera.status_code == 201
    assert segunda.status_code == 409


def test_actualizar_perfil():
    respuesta = cliente.post("/api/v1/usuarios", json=datos_usuario())
    usuario = respuesta.json()

    actualizacion = cliente.patch(
        f"/api/v1/usuarios/{usuario['id']}",
        json={"biografia": "Nueva biografía"},
    )

    assert actualizacion.status_code == 200
    assert actualizacion.json()["biografia"] == "Nueva biografía"


def test_listado_paginado():
    respuesta = cliente.get("/api/v1/usuarios?pagina=1&limite=10")

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert "elementos" in datos
    assert datos["pagina"] == 1
    assert datos["limite"] == 10


def test_usuario_inexistente():
    respuesta = cliente.get(f"/api/v1/usuarios/{uuid4()}")

    assert respuesta.status_code == 404


def test_datos_invalidos():
    datos = datos_usuario()
    datos["correo"] = "correo-no-valido"

    respuesta = cliente.post("/api/v1/usuarios", json=datos)

    assert respuesta.status_code == 422