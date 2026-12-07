"""API del catálogo de documentos (Set A - DEVPS1301).

Entrega datos simulados de un catálogo de documentos administrativos para
reemplazar el uso de carpetas compartidas y archivos enviados por correo.
Endpoints:
  GET /health                  -> estado del servicio
  GET /api/documentos          -> lista de documentos (filtro opcional ?categoria=)
  GET /api/documentos/<id>     -> detalle de un documento
  GET /api/categorias          -> categorías disponibles con su cantidad
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, request

DATA_FILE = Path(os.getenv("DATA_FILE", Path(__file__).parent / "data" / "documentos.json"))
APP_NAME = os.getenv("APP_NAME", "catalogo-documentos-api")
APP_ENV = os.getenv("APP_ENV", "local")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")


def cargar_documentos():
    """Lee el catálogo simulado desde el archivo JSON."""
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


def create_app():
    app = Flask(__name__)
    app.json.ensure_ascii = False  # tildes legibles en las respuestas
    # La clave se lee desde variables de entorno; nunca se escribe en el código.
    app.config["SECRET_KEY"] = os.getenv("API_SECRET_KEY", "valor-ficticio-solo-desarrollo")

    @app.get("/health")
    def health():
        try:
            total = len(cargar_documentos())
            estado, codigo = "ok", 200
        except (OSError, ValueError):
            total, estado, codigo = 0, "error", 503
        return jsonify(
            status=estado,
            servicio=APP_NAME,
            entorno=APP_ENV,
            version=APP_VERSION,
            documentos_cargados=total,
            timestamp=datetime.now(timezone.utc).isoformat(),
        ), codigo

    @app.get("/api/documentos")
    def listar_documentos():
        documentos = cargar_documentos()
        categoria = request.args.get("categoria")
        if categoria:
            documentos = [d for d in documentos if d["categoria"].lower() == categoria.lower()]
        return jsonify(total=len(documentos), documentos=documentos)

    @app.get("/api/documentos/<int:doc_id>")
    def detalle_documento(doc_id):
        for d in cargar_documentos():
            if d["id"] == doc_id:
                return jsonify(d)
        return jsonify(error="Documento no encontrado", id=doc_id), 404

    @app.get("/api/categorias")
    def listar_categorias():
        conteo = {}
        for d in cargar_documentos():
            conteo[d["categoria"]] = conteo.get(d["categoria"], 0) + 1
        categorias = [{"nombre": k, "cantidad": v} for k, v in sorted(conteo.items())]
        return jsonify(total=len(categorias), categorias=categorias)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("API_PORT", "5000")))
