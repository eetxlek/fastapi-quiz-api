from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Annotated
import app.models as models 
from app.database import engine, SessionLocal
from sqlalchemy.orm import Session

app =FastAPI()

models.Base.metadata.create_all(bind=engine) # crea todas las tablas en posgres

#pydentic models, validacion
class EleccionBase(BaseModel):
    eleccion_text: str
    es_correcto: bool

class PreguntaBase(BaseModel):
    pregunta_text: str
    eleccion: List[EleccionBase]

# leak -> por no usar try finally o dependencia/inyeccion
## Dependency que gestiona el ciclo de vida  -> evita leak de sesiones a BD -> usa y cierra o devuelve conexion al pool
# usar Session=Depends(get_db)  --> mejora gestión  -> la inyeccion la gestiona la funcion, a diferencia de java que lo hace el entorno o framework con @autowired
def get_db():
    db= SessionLocal()
    try:
        yield db  # devuelve la conexion a la bd hasta resolver el request luego hace finally. 
        # cada request tiene su propia conexion, coge de pool sin crear fisicamente new
        # sqlalchemy crea internamente conexiones (sockets), cada request ocupa y devuelve
        # abrir conexion fisica es costoso handshake, autenticacion. memoria.. si crea fisicamnte new cada vez, es altamente ineficiente.
        # pool_size 5  // max_overflow=10  // hasta 15 conexiones simultaneas.
        #cada request usa una sesion logica, no fisica.
    finally:
        db.close()

# ANOTATED   

db_dependency = Annotated[Session, Depends(get_db)]  # crea alias db_dependency. Une ambos Session y forma de obtener pero sin mezclar responsabilidad.
## db_dependency = "Session obtenido con get_db"  # db sigue siendo session.
# tipo real Session, metadata extra lo da Depends(get_db)) # Anotation combina  # Edad = Annotated[int, "en años"]   # es int pero con info extra
#forma antigua -> def read_users(db: Session = Depends(get_db)):   #  mezcla tipado con lógica de framework.   
#moderno-> def read_users(db: db_dependency):   # permite su uso por parte de distintos framework

#Navegar a swagger http://127.0.0.1:8000/docs

@app.get("/preguntas/", response_model=List[PreguntaBase])
def obtener_preguntas(db: db_dependency):
    preguntas = db.query(models.Preguntas).all()

    if not preguntas:
        raise HTTPException(status_code=404, detail="No hay preguntas registradas")

    return preguntas

#no es async real, se ejecuta en threadpool. Alchemy es sync -> real usaría AsyncSession con asyncpg.
@app.post("/preguntas/")
def crear_pregunta(pregunta: PreguntaBase, db:db_dependency):

    try: 
        # valida el modelo y obtiene la conexion a bd    
        db_pregunta = models.Preguntas(pregunta_text = pregunta.pregunta_text)
        db.add(db_pregunta)
        #db.commit()   # crea id
        #db.refresh(db_pregunta)  # asegura id actualizado antes de usar
        #flush en vez de commit para obtener id sin confirmar la transaccion
        db.flush()
        eleccion_creada=None
        for eleccion in pregunta.eleccion:
            #filtro que busca en model Elecciones y le pasa los argumentos del objeto
            db_eleccion = models.Elecciones(eleccion_text=eleccion.eleccion_text, es_correcto=eleccion.es_correcto, pregunta_id=db_pregunta.id)
            db.add(db_eleccion)
            eleccion_creada=db_eleccion
        db.commit()
        return {
            "id": db_pregunta.id,
            "pregunta_text": db_pregunta.pregunta_text,
            "eleccion" : eleccion_creada
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al crear la pregunta")

@app.delete("/preguntas/{pregunta_id}")
def eliminar_pregunta(pregunta_id: int, db: db_dependency):
    pregunta = db.query(models.Preguntas).filter(models.Preguntas.id == pregunta_id).first()

    if not pregunta:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada")

    db.delete(pregunta)
    db.commit()

    return {"message": "Pregunta eliminada correctamente"}


