"""Conexión a la base de datos: engine y fábrica de sesiones.

El engine se crea una sola vez para toda la aplicación.
Las sesiones se piden con SessionLocal() cada vez que se necesitan.
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from config import DATABASE_URL

# echo=True muestra en la terminal todo el SQL que genera SQLAlchemy.
# Útil para aprender y depurar; en producción se pondría a False.
engine = create_engine(DATABASE_URL, echo=True)


# SQLite ignora las FOREIGN KEY si no se activan en CADA conexión.
# Este evento se ejecuta cada vez que el engine abre una conexión nueva.
if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def _activar_claves_foraneas(conexion_dbapi, registro_conexion):
        """Ejecuta PRAGMA foreign_keys=ON al abrir cada conexión SQLite."""
        cursor = conexion_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


# Fábrica de sesiones: cada SessionLocal() es una sesión nueva
SessionLocal = sessionmaker(bind=engine)


def crear_tablas():
    """Crea en la base de datos las tablas que falten (CREATE TABLE IF NOT EXISTS).

    No modifica tablas que ya existan: si cambias un modelo, create_all
    no hace ALTER TABLE.
    """
    # Importar aquí los modelos para que queden registrados en Base.metadata
    from app.models import Base

    Base.metadata.create_all(engine)