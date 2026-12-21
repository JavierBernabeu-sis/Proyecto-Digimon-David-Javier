"""Carga los digimones de un JSON en la base de datos.

Uso, desde la raíz del proyecto:
    python -m scripts.seed                                    (datos/muestra_api_digimon.json)
    python -m scripts.seed datos/muestra_api_casos_limite.json (otro archivo)

Es idempotente: se puede ejecutar varias veces y no duplica nada.
Usa el mismo servicio que el botón "Importar datos" de la vista.
"""
import sys

from app import sesion
from app.database import crear_tablas, engine
from app.services import importacion_service
from app.services.importacion_service import ImportacionError


def main():
    engine.echo = False  # 16 o 209 digimones con echo llenan la terminal
    crear_tablas()       # por si la base de datos está vacía (no borra nada)

    ruta = sys.argv[1] if len(sys.argv) > 1 else importacion_service.RUTA_MUESTRA
    print(f"Importando {ruta} ...")
    try:
        resumen = importacion_service.importar_digimones(sesion.USUARIO_ACTUAL_ID, ruta)
    except ImportacionError as error:
        print(f"ERROR: {error}")
        sys.exit(1)

    print(importacion_service.describir_resumen(resumen))


if __name__ == "__main__":
    main()
