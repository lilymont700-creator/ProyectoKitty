import threading
import webbrowser
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from tikky_core import Tikky

BASE = Path(__file__).parent
URL = "http://127.0.0.1:5000"

app = Flask(__name__)
tikky = Tikky()          


def con_estado(resp):
    resp["aprendidas"] = tikky.contar_aprendidas()
    resp["modo"] = tikky.estado()["modo"]
    return jsonify(resp)


@app.get("/")
def inicio():
    return send_from_directory(BASE, "index.html")


@app.get("/api/inicio")
def api_inicio():
    return con_estado(tikky.bienvenida(str(request.args.get("sid", "anon"))[:64]))


@app.get("/api/estado")
def api_estado():
    return jsonify(tikky.estado())


@app.post("/api/chat")
def api_chat():
    d = request.get_json(silent=True) or {}
    mensaje = str(d.get("mensaje", "")).strip()[:500]
    if not mensaje:
        return jsonify(error="mensaje vacío"), 400
    return con_estado(tikky.responder(str(d.get("sid", "anon"))[:64], mensaje))


@app.post("/api/feedback")
def api_feedback():
    d = request.get_json(silent=True) or {}
    try:
        eid, voto = int(d["id"]), int(d["voto"])
    except (KeyError, ValueError, TypeError):
        return jsonify(error="datos inválidos"), 400
    return con_estado(tikky.feedback(str(d.get("sid", "anon"))[:64], eid, voto,
                                     str(d.get("texto", ""))[:500]))


if __name__ == "__main__":
    modo = tikky.estado()["modo"]
    print(f"\nTikky 🐱 lista [{'entiendo significados' if modo == 'embeddings' else 'modo básico'}]")
    print(f"Abre {URL}  (Ctrl+C para apagar)\n")
    threading.Timer(1.2, lambda: webbrowser.open(URL)).start()
    app.run(host="127.0.0.1", port=5000, debug=False)