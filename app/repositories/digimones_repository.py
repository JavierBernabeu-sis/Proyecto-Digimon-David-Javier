"""Repositorio de digimones: todo el acceso a la tabla digimones.

Las vistas usan estas funciones y nunca importan SQLAlchemy.
Cada función abre su propia sesión y la cierra al terminar.

Los digimones que se devuelven llevan ya cargado su nivel (selectinload),
así que la vista puede usar digimon.nivel.nombre con la sesión cerrada.
"""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.database import SessionLocal
from app.models import Digimon, Nivel, Usuario


# ---------------------------------------------------------------------------
# Errores propios: la vista los captura y enseña el mensaje al usuario
# ---------------------------------------------------------------------------

class DigimonError(Exception):
    """Error general del repositorio de digimones."""


class NombreRepetidoError(DigimonError):
    """Ya existe otro digimon con ese nombre."""


class DigimonNoEncontradoError(DigimonError):
    """No existe ningún digimon con ese id."""


class DatosNoValidosError(DigimonError):
    """El nivel o el usuario no existen, o falta un dato obligatorio."""


# ---------------------------------------------------------------------------
# Funciones auxiliares (privadas, empiezan por _)
# ---------------------------------------------------------------------------

def _consulta_base():
    """Devuelve un select de digimones con el nivel cargado, ordenado por nombre."""
    return (
        select(Digimon)
        .options(selectinload(Digimon.nivel))
        .order_by(Digimon.nombre)
    )


def _cargar_digimon(session, digimon_id):
    """Lee un digimon por id con su nivel cargado (o None si no existe)."""
    consulta = select(Digimon).options(selectinload(Digimon.nivel)).where(
        Digimon.id == digimon_id
    )
    return session.scalar(consulta)


def _comprobar_datos(session, nombre, nivel_id, id_a_excluir=None):
    """Comprueba el nombre y el nivel antes de guardar.

    id_a_excluir sirve al actualizar: el propio digimon no cuenta
    como repetido aunque conserve su nombre.
    """
    nombre = (nombre or "").strip()
    if not nombre:
        raise DatosNoValidosError("El nombre es obligatorio.")

    consulta = select(Digimon.id).where(Digimon.nombre == nombre)
    if id_a_excluir is not None:
        consulta = consulta.where(Digimon.id != id_a_excluir)
    if session.scalar(consulta) is not None:
        raise NombreRepetidoError(f"Ya existe un digimon llamado '{nombre}'.")

    if session.get(Nivel, nivel_id) is None:
        raise DatosNoValidosError(f"No existe el nivel con id {nivel_id}.")

    return nombre


# ---------------------------------------------------------------------------
# Lectura
# ---------------------------------------------------------------------------

def listar_digimones():
    """Devuelve todos los digimones ordenados por nombre."""
    with SessionLocal() as session:
        return list(session.scalars(_consulta_base()))


def buscar_digimones(texto="", nivel_id=None):
    """Busca digimones por nombre parcial y/o por nivel.

    - texto: parte del nombre, sin distinguir mayúsculas ("agu" encuentra Agumon).
      Si está vacío no se filtra por nombre.
    - nivel_id: id del nivel. Si es None no se filtra por nivel.
    Se pueden usar los dos a la vez.
    """
    consulta = _consulta_base()
    texto = (texto or "").strip()
    if texto:
        # ilike = LIKE sin distinguir mayúsculas
        consulta = consulta.where(Digimon.nombre.ilike(f"%{texto}%"))
    if nivel_id is not None:
        consulta = consulta.where(Digimon.nivel_id == nivel_id)

    with SessionLocal() as session:
        return list(session.scalars(consulta))


def filtrar_por_nivel(nivel_id):
    """Devuelve los digimones de un nivel, ordenados por nombre."""
    return buscar_digimones(nivel_id=nivel_id)


def obtener_digimon(digimon_id):
    """Devuelve el digimon con ese id, o None si no existe."""
    with SessionLocal() as session:
        return _cargar_digimon(session, digimon_id)


# ---------------------------------------------------------------------------
# Escritura
# ---------------------------------------------------------------------------

def crear_digimon(nombre, nivel_id, creado_por_id, tipo=None, imagen_url=None):
    """Crea un digimon y lo devuelve con su nivel cargado.

    Lanza NombreRepetidoError si el nombre ya existe y
    DatosNoValidosError si el nivel o el usuario no existen.
    """
    with SessionLocal() as session:
        nombre = _comprobar_datos(session, nombre, nivel_id)
        if session.get(Usuario, creado_por_id) is None:
            raise DatosNoValidosError(f"No existe el usuario con id {creado_por_id}.")

        digimon = Digimon(
            nombre=nombre,
            nivel_id=nivel_id,
            creado_por_id=creado_por_id,
            tipo=tipo,
            imagen_url=imagen_url,
        )
        session.add(digimon)
        try:
            session.commit()
        except IntegrityError:
            # Por si otro usuario guardó el mismo nombre justo a la vez
            session.rollback()
            raise DatosNoValidosError("No se ha podido guardar el digimon.")

        # Tras el commit los atributos caducan: se vuelve a leer con el nivel
        return _cargar_digimon(session, digimon.id)


def actualizar_digimon(digimon_id, nombre, nivel_id, tipo=None, imagen_url=None):
    """Cambia los datos de un digimon y lo devuelve actualizado.

    Lanza DigimonNoEncontradoError si el id no existe,
    NombreRepetidoError si el nombre es de otro digimon y
    DatosNoValidosError si el nivel no existe.
    """
    with SessionLocal() as session:
        digimon = session.get(Digimon, digimon_id)
        if digimon is None:
            raise DigimonNoEncontradoError(f"No existe el digimon con id {digimon_id}.")

        nombre = _comprobar_datos(session, nombre, nivel_id, id_a_excluir=digimon_id)

        digimon.nombre = nombre
        digimon.nivel_id = nivel_id
        digimon.tipo = tipo
        digimon.imagen_url = imagen_url
        try:
            session.commit()  # fecha_modificacion se actualiza sola (onupdate)
        except IntegrityError:
            session.rollback()
            raise DatosNoValidosError("No se ha podido actualizar el digimon.")

        return _cargar_digimon(session, digimon_id)


def borrar_digimon(digimon_id):
    """Borra un digimon. También desaparece de los equipos donde estaba.

    Lanza DigimonNoEncontradoError si el id no existe.
    """
    with SessionLocal() as session:
        digimon = session.get(Digimon, digimon_id)
        if digimon is None:
            raise DigimonNoEncontradoError(f"No existe el digimon con id {digimon_id}.")

        session.delete(digimon)
        session.commit()