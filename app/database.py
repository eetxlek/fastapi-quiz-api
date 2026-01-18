from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

#direccion de la base de datos
URL_DATABASE= 'postgresql://postgres:1234@localhost:5433/Quiz'

#instancia del motor de conexion mediante direccion de bd
engine= create_engine(URL_DATABASE,pool_size=10, max_overflow=20,pool_timeout=30,)

#instancia de la session mdiante instancia de motor con url  
# usa conexion de pool
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# declarative base es de donde heredan todas las clases o modelos de datos. Es el corazon del ORM
Base= declarative_base()

#memory leak de conexion a BD (fuga de sesion, riesgo de quedarte sin, si no cierras)
#TimeoutError: QueuePool limit exceeded  -> te quedaste sin sesiones en el poool