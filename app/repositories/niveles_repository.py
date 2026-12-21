"""Repositorio de niveles: todo el acceso a la tabla niveles.

Las vistas usan estas funciones y nunca importan SQLAlchemy.
Cada función abre su propia sesión y la cierra al terminar.
"""
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.models import Digimon, Nivel


# ---------------------------------------------------------------------------
# Errores propios: la vista los captura y enseña el mensaje al usuario
# ---------------------------------------------------------------------------

class NivelError(Exception):
    """Error general del repositorio de niveles."""


class NivelRepetidoError(NivelError):
    """Ya existe otro nivel con ese nombre."""


class NivelNoEncontradoError(NivelError):
    """No existe ningún nivel con ese id."""


class NivelEnUsoError(NivelError):
    """El nivel no se puede borrar porque lo usa algún digimon."""


class DatosNivelNoValidosError(NivelError):
    """Falta el nombre o el orden no es válido."""


# ---------------------------------------------------------------------------
# Funciones auxiliares (privadas, empiezan por _)
# ---------------------------------------------------------------------------

def _comprobar_datos(session, nombre, orden, id_a_excluir=None):
    """Comprueba el nombre y el orden antes de guardar.

    id_a_excluir sirve al renombrar: el propio nivel no cuenta
    como repetido aunque conserve su nombre.
    Devuelve el nombre sin espacios al principio ni al final.
    """
    nombre = (nombre or "").strip()
    if not nombre:
        raise DatosNivelNoValidosError("El nombre es obligatorio.")
    if not isinstance(orden, int) or orden < 0:
        raise DatosNivelNoValidosError("El orden tiene que ser un número entero positivo.")

    consulta = select(Nivel.id).where(Nivel.nombre == nombre)
    if id_a_excluir is not None:
        consulta = consulta.where(Nivel.id != id_a_excluir)
    if session.scalar(consulta) is not None:
        raise NivelRepetidoError(f"Ya existe un nivel llamado '{nombre}'.")

    return nombre


# ---------------------------------------------------------------------------
# Lectura
# ---------------------------------------------------------------------------

def listar_niveles():
    """Devuelve todos los niveles ordenados por su campo orden."""
    with SessionLocal() as session:
        return list(session.scalars(select(Nivel).order_by(Nivel.orden, Nivel.nombre)))


def contar_digimones_por_nivel():
    """Devuelve un diccionario {nivel_id: número de digimones}.

    Es una sola consulta (GROUP BY), así la tabla no hace una consulta por nivel.
    Los niveles sin digimones no salen en el diccionario.
    """
    consulta = select(Digimon.nivel_id, func.count(Digimon.id)).group_by(Digimon.nivel_id)
    with SessionLocal() as session:
        return {nivel_id: total for nivel_id, total in session.execute(consulta)}


# ---------------------------------------------------------------------------
# Escritura
# ---------------------------------------------------------------------------

def crear_nivel(nombre, orden):
    """Crea un nivel y lo devuelve.

    Lanza NivelRepetidoError si el nombre ya existe y
    DatosNivelNoValidosError si falta el nombre o el orden no es válido.
    """
    with SessionLocal() as session:
        nombre = _comprobar_datos(session, nombre, orden)
        nivel = Nivel(nombre=nombre, orden=orden)
        session.add(nivel)
        try:
            session.commit()
        except IntegrityError:
            # Por si otro usuario guardó el mismo nombre justo a la vez
            session.rollback()
            raise NivelRepetidoError(f"Ya existe un nivel llamado '{nombre}'.")

        session.refresh(nivel)  # tras el commit los atributos caducan
        return nivel


def renombrar_nivel(nivel_id, nombre, orden):
    """Cambia el nombre y el orden de un nivel y lo devuelve.

    Lanza NivelNoEncontradoError si el id no existe,
    NivelRepetidoError si el nombre es de otro nivel y
    DatosNivelNoValidosError si los datos no son válidos.
    """
    with SessionLocal() as session:
        nivel = session.get(Nivel, nivel_id)
        if nivel is None:
            raise NivelNoEncontradoError(f"No existe el nivel con id {nivel_id}.")

        nivel.nombre = _comprobar_datos(session, nombre, orden, id_a_excluir=nivel_id)
        nivel.orden = orden
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            raise NivelRepetidoError(f"Ya existe un nivel llamado '{nombre}'.")

        session.refresh(nivel)
        return nivel


def borrar_nivel(nivel_id):
    """Borra un nivel si ningún digimon lo usa.

    Lanza NivelNoEncontradoError si el id no existe y
    NivelEnUsoError si algún digimon tiene ese nivel.
    """
    with SessionLocal() as session:
        nivel = session.get(Nivel, nivel_id)
        if nivel is None:
            raise NivelNoEncontradoError(f"No existe el nivel con id {nivel_id}.")

        total = session.scalar(
            select(func.count(Digimon.id)).where(Digimon.nivel_id == nivel_id)
        )
        if total:
            raise NivelEnUsoError(
                f"No se puede borrar '{nivel.nombre}': lo usan {total} digimon(es)."
            )

        session.delete(nivel)
        try:
            session.commit()
        except IntegrityError:
            # Por si alguien le asignó un digimon justo a la vez (la FK lo impide)
            session.rollback()
            raise NivelEnUsoError(f"No se puede borrar '{nivel.nombre}': está en uso.")