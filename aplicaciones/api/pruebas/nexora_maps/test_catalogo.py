from uuid import uuid4

from fastapi.testclient import TestClient

from aplicacion.principal import app

cliente = TestClient(app)


def datos_lugar(nombre=None, identificador_externo=None):
    token = uuid4().hex[:12]
    return {
        "nombre": nombre or f"Restaurante catalogo {token}",
        "latitud": 20.5888,
        "longitud": -100.3899,
        "direccion": f"Calle de prueba {token}",
        "ciudad": "Queretaro",
        "estado": "Queretaro",
        "pais": "Mexico",
        "identificador_externo": identificador_externo or f"externo-{token}",
    }


def datos_lote(lugares=None, categoria="restaurantes"):
    return {
        "categoria": categoria,
        "fuente_datos": "prueba_automatizada",
        "lugares": lugares if lugares is not None else [datos_lugar()],
    }


def test_listar_categorias_catalogo():
    respuesta = cliente.get("/api/v1/catalogo/categorias")

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["total"] == 20
    assert len(datos["categorias"]) == 20
    assert any(x["id"] == "restaurantes" for x in datos["categorias"])


def test_importar_lote_de_20_lugares():
    lugares = [datos_lugar() for _ in range(20)]

    respuesta = cliente.post(
        "/api/v1/catalogo/lotes",
        json=datos_lote(lugares),
    )

    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos["cantidad"] == 20
    assert len(datos["identificadores"]) == 20
    assert datos["estado"] == "pendiente_revision"

    for identificador in datos["identificadores"]:
        consulta = cliente.get(f"/api/v1/lugares/{identificador}")
        assert consulta.status_code == 200
        lugar = consulta.json()
        assert lugar["verificado"] is False
        assert lugar["estado_revision"] == "pendiente"
        assert lugar["categoria"] == "restaurantes"
        assert lugar["lote_importacion"] == datos["identificador_lote"]


def test_rechazar_lote_de_21_lugares():
    lugares = [datos_lugar() for _ in range(21)]

    respuesta = cliente.post(
        "/api/v1/catalogo/lotes",
        json=datos_lote(lugares),
    )

    assert respuesta.status_code == 422


def test_rechazar_categoria_inexistente():
    respuesta = cliente.post(
        "/api/v1/catalogo/lotes",
        json=datos_lote(categoria="categoria_inexistente"),
    )

    assert respuesta.status_code == 400


def test_lote_duplicado_no_guarda_registros_parciales():
    token = uuid4().hex[:10]
    duplicado = datos_lugar(
        nombre=f"Restaurante duplicado {token}",
        identificador_externo=f"duplicado-{token}",
    )

    primera = cliente.post(
        "/api/v1/catalogo/lotes",
        json=datos_lote([duplicado]),
    )
    assert primera.status_code == 201

    nuevo = datos_lugar(
        nombre=f"Restaurante que no debe guardarse {token}",
        identificador_externo=f"nuevo-{token}",
    )

    segunda = cliente.post(
        "/api/v1/catalogo/lotes",
        json=datos_lote([nuevo, duplicado]),
    )

    assert segunda.status_code == 409

    consulta = cliente.get(
        "/api/v1/lugares",
        params={"busqueda": nuevo["nombre"]},
    )

    assert consulta.status_code == 200
    assert consulta.json()["total"] == 0
