"""Importación de digimones desde un JSON con el formato de la Digimon API.

Cada registro tiene name, img y level. La usan scripts/seed.py y el botón
"Importar datos" de la vista, así la lógica está en un solo sitio.

Es idempotente: se puede ejecutar varias veces seguidas y no duplica nada
ni da error, porque antes de crear algo comprueba si ya existe.
Solo usa repositorios, nunca SQLAlchemy directamente.
"""
import json
from pathlib import Path

from app.repositories import digimones_repository, niveles_repository, usuarios_repository
from app.repositories.digimones_repository import DigimonError, NombreRepetidoError
from app.repositories.niveles_repository import NivelError

# datos/muestra_api_digimon.json, contando desde la raíz del proyecto
RUTA_MUESTRA = Path(__file__).resolve().parents[2] / "datos" / "muestra_api_digimon.json"

# Tamaños de las columnas en app/models.py (SQLite no los comprueba, MariaDB sí)
MAX_NOMBRE = 100
MAX_NIVEL = 30
MAX_URL = 500


class ImportacionError(Exception):
    """No se puede importar: falta el archivo, no es un JSON válido o falta el usuario."""


def _leer_json(ruta):
    """Lee el archivo y devuelve la lista de registros."""
    ruta = Path(ruta)
    try:
        with open(ruta, encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except FileNotFoundError:
        raise ImportacionError(f"No existe el archivo {ruta}.")
    except json.JSONDecodeError as error:
        raise ImportacionError(f"{ruta.name} no es un JSON válido: {error}")

    if not isinstance(datos, list):
        raise ImportacionError(f"{ruta.name} tiene que ser una lista de digimones.")
    return datos


def _texto(valor):
    """Devuelve el valor como texto sin espacios a los lados ("" si no es texto)."""
    return valor.strip() if isinstance(valor, str) else ""


def importar_digimones(creado_por_id, ruta=RUTA_MUESTRA):
    """Importa los digimones del JSON y devuelve un resumen (diccionario).

    - Crea los niveles que falten (con orden = el mayor que haya + 1).
    - Crea los digimones nuevos con name, img y level.
    - Salta los nombres que ya existen (en la base de datos o repetidos en el JSON).
    - Descarta los registros sin nombre, sin nivel o con datos demasiado largos.
    """
    if usuarios_repository.obtener_usuario(creado_por_id) is None:
        raise ImportacionError(
            f"No existe el usuario con id {creado_por_id}. Crea primero un usuario admin."
        )

    registros = _leer_json(ruta)
    resumen = {"leidos": len(registros), "creados": 0, "saltados": 0,
               "niveles_creados": 0, "descartados": 0}

    # Lo que ya hay en la base de datos, leído UNA vez al principio
    niveles = {nivel.nombre: nivel for nivel in niveles_repository.listar_niveles()}
    nombres = {digimon.nombre for digimon in digimones_repository.listar_digimones()}
    siguiente_orden = max((n.orden for n in niveles.values()), default=0) + 1

    for registro in registros:
        if not isinstance(registro, dict):
            resumen["descartados"] += 1
            continue

        nombre = _texto(registro.get("name"))
        nombre_nivel = _texto(registro.get("level"))
        imagen_url = _texto(registro.get("img")) or None

        # Datos que no se pueden guardar
        if not nombre or not nombre_nivel:
            resumen["descartados"] += 1
            continue
        if len(nombre) > MAX_NOMBRE or len(nombre_nivel) > MAX_NIVEL:
            resumen["descartados"] += 1
            continue
        if imagen_url and len(imagen_url) > MAX_URL:
            imagen_url = None  # el digimon se guarda igual, sin imagen

        # Idempotencia 1: si el nombre ya existe, se salta
        if nombre in nombres:
            resumen["saltados"] += 1
            continue

        # Idempotencia 2: el nivel solo se crea si no existe todavía
        if nombre_nivel not in niveles:
            try:
                niveles[nombre_nivel] = niveles_repository.crear_nivel(
                    nombre_nivel, siguiente_orden
                )
            except NivelError:
                resumen["descartados"] += 1
                continue
            siguiente_orden += 1
            resumen["niveles_creados"] += 1

        try:
            digimones_repository.crear_digimon(
                nombre, niveles[nombre_nivel].id, creado_por_id, imagen_url=imagen_url
            )
        except NombreRepetidoError:
            resumen["saltados"] += 1  # por si otro lo creó justo a la vez
            nombres.add(nombre)
            continue
        except DigimonError:
            resumen["descartados"] += 1
            continue

        nombres.add(nombre)  # así un nombre repetido dentro del JSON también se salta
        resumen["creados"] += 1

    return resumen


def describir_resumen(resumen):
    """Convierte el resumen en un texto corto para el script y para el SnackBar."""
    return (
        f"Leídos {resumen['leidos']}: {resumen['creados']} creados, "
        f"{resumen['saltados']} ya existían, {resumen['descartados']} descartados "
        f"y {resumen['niveles_creados']} niveles nuevos."
    )
