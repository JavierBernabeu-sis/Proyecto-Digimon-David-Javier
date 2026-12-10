"""Configuración de la aplicación.

Lee las variables del archivo .env (que NO se sube a Git) y las expone
como constantes para el resto del proyecto.
"""
import os

from dotenv import load_dotenv

# Carga las variables del .env en os.environ (si el archivo existe)
load_dotenv()

# URL de conexión a la base de datos.
# Si no está en el .env, se usa SQLite en la raíz del proyecto.
# Para MariaDB solo habría que cambiar esta línea en el .env.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///digimones.db")