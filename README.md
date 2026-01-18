# 📌 FastAPI Quiz API

API REST para gestionar preguntas tipo quiz con múltiples elecciones, desarrollada con **FastAPI**, **SQLAlchemy** y **PostgreSQL**.

Permite crear preguntas, listar todas y eliminar, aplicando **buenas prácticas de backend**, manejo de errores y tests automáticos.

---

## 🚀 Tecnologías

- **Python 3.11+**  
- **FastAPI**  
- **SQLAlchemy ORM**  
- **PostgreSQL**  
- **Pydantic**  
- **Uvicorn**  
- **Pytest / HTTPX** para tests  
- **python-dotenv** para variables de entorno  

---

## 🧩 Estructura del proyecto

app/
├── main.py # Endpoints FastAPI
├── models.py # SQLAlchemy models
├── database.py # Configuración de la base de datos
└── init.py
tests/
└── test_main.py # Tests básicos con pytest


---

## 🔗 Endpoints

### 1️⃣ Crear pregunta (POST)

POST /preguntas/


**Request ejemplo:**

```json
{
  "pregunta_text": "¿Capital de Francia?",
  "eleccion": [
    {"eleccion_text": "París", "es_correcto": true},
    {"eleccion_text": "Londres", "es_correcto": false}
  ]
}

Response ejemplo:

{
  "id": 1,
  "pregunta_text": "¿Capital de Francia?"
}

Manejo de errores:

500 Internal Server Error si falla la transacción (rollback automático).

2️⃣ Listar todas las preguntas (GET)

GET /preguntas/

Response ejemplo:

[
  {
    "pregunta_text": "¿Capital de Francia?",
    "eleccion": [
      {"eleccion_text": "París", "es_correcto": true},
      {"eleccion_text": "Londres", "es_correcto": false}
    ]
  }
]

Manejo de errores:

404 Not Found si no hay preguntas registradas.

3️⃣ Eliminar pregunta (DELETE)

DELETE /preguntas/{pregunta_id}

Response ejemplo:

{"message": "Pregunta eliminada correctamente"}

Manejo de errores:

404 Not Found si la pregunta no existe.

💾 Base de datos

PostgreSQL

Tablas:

class Preguntas(Base):
    __tablename__ = "preguntas"
    id = Column(Integer, primary_key=True)
    pregunta_text = Column(String, nullable=False)
    elecciones = relationship("Elecciones", back_populates="pregunta", cascade="all, delete")

class Elecciones(Base):
    __tablename__ = "elecciones"
    id = Column(Integer, primary_key=True)
    eleccion_text = Column(String, nullable=False)
    es_correcto = Column(Boolean)
    pregunta_id = Column(Integer, ForeignKey("preguntas.id"))
    pregunta = relationship("Preguntas", back_populates="elecciones")

Cada request usa una sesión independiente con Depends y rollback automático ante errores.

🧪 Tests automáticos

Se usan pytest y HTTPX TestClient.

Ejemplo básico:

def test_crear_pregunta():
    data = {
        "pregunta_text": "¿Capital de España?",
        "eleccion": [{"eleccion_text": "Madrid", "es_correcto": True}]
    }
    response = client.post("/preguntas/", json=data)
    assert response.status_code == 200
    assert "id" in response.json()

Testea endpoints POST, GET y DELETE.

Garantiza integridad de la API.

⚡ Instalación

Crear y activar entorno virtual:

python -m venv venv
source venv/bin/activate  # Linux / Mac
venv\Scripts\Activate.ps1 # Windows PowerShell

Instalar dependencias:

pip install -r requirements.txt

Configurar PostgreSQL y .env con la URL de conexión:

DATABASE_URL=postgresql://usuario:password@localhost:5432/mi_db

Crear tablas:

from app.database import engine
import app.models as models

models.Base.metadata.create_all(bind=engine)

Lanzar servidor:

uvicorn app.main:app --reload

Swagger UI: http://127.0.0.1:8000/docs

🔹 Buenas prácticas aplicadas

Inyección de dependencias con Depends

Sesiones de base de datos por request

Flush y commit controlados

Rollback ante errores

Validación de datos con Pydantic

Endpoints async con FastAPI
