"""Pruebas básicas de la API del catálogo de documentos."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402
from app import create_app  # noqa: E402


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_health_responde_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    datos = r.get_json()
    assert datos["status"] == "ok"
    assert datos["documentos_cargados"] > 0


def test_documentos_lista_catalogo(client):
    r = client.get("/api/documentos")
    assert r.status_code == 200
    datos = r.get_json()
    assert datos["total"] == len(datos["documentos"]) > 0
    campos = {"id", "codigo", "titulo", "categoria", "version", "estado"}
    assert campos.issubset(datos["documentos"][0].keys())


def test_documentos_filtra_por_categoria(client):
    r = client.get("/api/documentos?categoria=Formularios")
    datos = r.get_json()
    assert datos["total"] >= 1
    assert all(d["categoria"] == "Formularios" for d in datos["documentos"])


def test_documento_inexistente_devuelve_404(client):
    assert client.get("/api/documentos/9999").status_code == 404


def test_categorias(client):
    datos = client.get("/api/categorias").get_json()
    nombres = [c["nombre"] for c in datos["categorias"]]
    assert "Procedimientos" in nombres
