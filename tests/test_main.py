from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_get_preguntas_vacio():
    response = client.get("/preguntas/")
    assert response.status_code in [200, 404]


def test_crear_pregunta():
    data = {
        "pregunta_text": "¿Capital de España?",
        "eleccion": [
            {"eleccion_text": "Madrid", "es_correcto": True},
            {"eleccion_text": "Barcelona", "es_correcto": False}
        ]
    }

    response = client.post("/preguntas/", json=data)
    assert response.status_code == 200
    assert "id" in response.json()


def test_delete_pregunta():
    # crear primero
    data = {
        "pregunta_text": "Pregunta para borrar",
        "eleccion": [
            {"eleccion_text": "A", "es_correcto": True}
        ]
    }
    res = client.post("/preguntas/", json=data)
    pregunta_id = res.json()["id"]

    delete_res = client.delete(f"/preguntas/{pregunta_id}")
    assert delete_res.status_code == 200
