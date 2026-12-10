"""Script de prueba del ORM.

Crea las tablas en la base de datos e inserta un registro de cada una:
un usuario, un nivel, un digimon, un equipo y su fila en equipo_digimon.
Si los datos de prueba ya existen, no inserta nada y solo los muestra.

Ejecutar desde la raíz del proyecto:
    python -m scripts.probar_orm
"""
from sqlalchemy import select

from app.database import SessionLocal, crear_tablas
from app.models import Digimon, Equipo, Nivel, Usuario


def insertar_datos_prueba(session):
    """Inserta un registro en cada tabla y confirma la transacción."""
    usuario = Usuario(
        nombre_usuario="admin_prueba",
        hash_contrasena="hash-falso-solo-para-pruebas",  # el hash real llegará con el login
        rol="admin",
    )
    nivel = Nivel(nombre="Rookie", orden=3)
    digimon = Digimon(
        nombre="Agumon",
        tipo="Vaccine",
        nivel=nivel,          # se asigna el objeto, no el id
        creado_por=usuario,
    )
    equipo = Equipo(nombre="Mi primer equipo", usuario=usuario)
    equipo.digimones.append(digimon)  # genera la fila en equipo_digimon

    # Basta con añadir el usuario: los objetos enlazados se guardan con él
    session.add(usuario)
    session.commit()


def mostrar_datos(session):
    """Lee los datos usando las relaciones para comprobar que funcionan."""
    for digimon in session.scalars(select(Digimon).order_by(Digimon.nombre)):
        print(f"Digimon: {digimon.nombre}")
        print(f"  nivel:      {digimon.nivel.nombre}")
        print(f"  creado por: {digimon.creado_por.nombre_usuario}")
        print(f"  equipos:    {[e.nombre for e in digimon.equipos]}")
        print(f"  fecha_alta: {digimon.fecha_alta}")


def main():
    """Crea las tablas, inserta los datos de prueba si no existen y los muestra."""
    print("\n=== 1. Creando tablas ===")
    crear_tablas()

    with SessionLocal() as session:
        ya_existe = session.scalar(
            select(Usuario).where(Usuario.nombre_usuario == "admin_prueba")
        )
        if ya_existe:
            print("\n=== 2. Los datos de prueba ya existen, no se insertan ===")
        else:
            print("\n=== 2. Insertando datos de prueba ===")
            insertar_datos_prueba(session)

        print("\n=== 3. Leyendo datos ===")
        mostrar_datos(session)


if __name__ == "__main__":
    main()