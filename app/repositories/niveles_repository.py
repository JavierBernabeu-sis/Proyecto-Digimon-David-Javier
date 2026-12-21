"""Repositorio de niveles: acceso a la tabla niveles.

De momento solo hace falta listarlos para el desplegable del formulario.
"""
from sqlalchemy import select

from app.database import SessionLocal
from app.models import Nivel


def listar_niveles():
    """Devuelve todos los niveles ordenados por su campo orden."""
    with SessionLocal() as session:
        return list(session.scalars(select(Nivel).order_by(Nivel.orden)))