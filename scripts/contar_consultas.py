"""Cuenta cuántas consultas lanza el listado de digimones con y sin selectinload.

Se ejecuta desde la raíz:  python -m scripts.contar_consultas
Con echo=True se ve cada SELECT en la terminal, y además un contador
las suma para no tener que contarlas a mano.
No modifica la base de datos: solo lee.
"""
from sqlalchemy import event, select
from sqlalchemy.orm import selectinload

from app.database import SessionLocal, engine
from app.models import Digimon

consultas = 0


@event.listens_for(engine, "before_cursor_execute")
def _contar(conexion, cursor, sentencia, parametros, contexto, executemany):
    """Se ejecuta justo antes de cada sentencia SQL que se manda a la base de datos."""
    global consultas
    consultas += 1


def listar(con_selectinload):
    """Lista los digimones y usa digimon.nivel.nombre, como hace la tabla."""
    global consultas
    consultas = 0

    consulta = select(Digimon).order_by(Digimon.nombre)
    if con_selectinload:
        consulta = consulta.options(selectinload(Digimon.nivel))

    with SessionLocal() as session:
        digimones = list(session.scalars(consulta))
        for digimon in digimones:
            # Igual que la columna Nivel de la tabla
            print(f"   {digimon.nombre}: nivel_id={digimon.nivel_id} -> {digimon.nivel.nombre}")

    return len(digimones), consultas


if __name__ == "__main__":
    engine.echo = True  # para ver cada SELECT

    print("\n===== SIN selectinload (carga lazy) =====")
    total, sin = listar(con_selectinload=False)

    print("\n===== CON selectinload =====")
    total, con = listar(con_selectinload=True)

    engine.echo = False
    print("\n===== RESUMEN =====")
    print(f"Digimones listados: {total}")
    print(f"Sin selectinload: {sin} consultas")
    print(f"Con selectinload: {con} consultas")
