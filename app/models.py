from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from app.database import Base
from sqlalchemy.orm import relationship

# crea modelos de tablas de BD

class Preguntas(Base):
    __tablename__ = 'preguntas'

    id = Column(Integer, primary_key=True, index=True) # uso de index optimiza el acceso al dato
    pregunta_text= Column(String, index=True)
    elecciones = relationship("Elecciones", back_populates="pregunta", cascade="all, delete")


class Elecciones(Base):
    __tablename__ = 'elecciones'

    id= Column(Integer, primary_key=True, index=True)
    eleccion_text= Column(String, index=True)
    es_correcto = Column(Boolean, default=False)
    pregunta_id= Column(Integer, ForeignKey("preguntas.id"))
    pregunta = relationship("Preguntas", back_populates="elecciones")




