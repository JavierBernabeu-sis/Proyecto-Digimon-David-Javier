"""Repositorio de usuarios: acceso a la tabla usuarios.

De momento solo hace falta comprobar que un usuario existe
(para la importación). El resto llegará con el login.
"""
from app.database import SessionLocal
from app.models import Usuario


def obtener_usuario(usuario_id):
    """Devuelve el usuario con ese id, o None si no existe."""
    with SessionLocal() as session:
        return session.get(Usuario, usuario_id)
