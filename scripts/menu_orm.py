"""Menú interactivo para practicar el CRUD de digimones con SQLAlchemy.

Antes de cada operación muestra el código SQLAlchemy que se usa y el SQL
equivalente que escribiríamos a mano. Después, con echo activado, se ve
el SQL real que ejecuta SQLAlchemy.

NO borra la base de datos: trabaja con lo que haya. Si está vacía,
ejecuta antes:  python -m scripts.probar_orm

Ejecutar desde la raíz del proyecto:
    python -m scripts.menu_orm
"""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal, engine
from app.models import Digimon, Nivel, Usuario


# ----------------------------------------------------------------------
# Utilidades de pantalla y entrada
# ----------------------------------------------------------------------

def mostrar_ejemplo(codigo, sql):
    """Muestra el código SQLAlchemy de la operación y su SQL equivalente."""
    print("\n┌─ Código SQLAlchemy")
    for linea in codigo.strip().splitlines():
        print(f"│   {linea}")
    print("├─ SQL equivalente a mano")
    for linea in sql.strip().splitlines():
        print(f"│   {linea}")
    print("└─ SQL real generado (si echo está activado) ↓\n")


def pedir_entero(texto):
    """Pide un número entero. Devuelve None si se deja vacío o no es un número."""
    valor = input(texto).strip()
    if not valor.isdigit():
        return None
    return int(valor)


def imprimir_digimones(digimones):
    """Imprime una lista de digimones en forma de tabla.

    Hay que llamarla con la sesión abierta, porque lee digimon.nivel (carga lazy).
    """
    if not digimones:
        print("  (no hay resultados)")
        return
    print(f"\n  {'ID':>3}  {'NOMBRE':<16} {'NIVEL':<12} TIPO")
    print(f"  {'-' * 3}  {'-' * 16} {'-' * 12} {'-' * 10}")
    for d in digimones:
        print(f"  {d.id:>3}  {d.nombre:<16} {d.nivel.nombre:<12} {d.tipo or '-'}")


def elegir_nivel(session):
    """Muestra los niveles y devuelve el objeto Nivel elegido (o None)."""
    niveles = session.scalars(select(Nivel).order_by(Nivel.orden)).all()
    for nivel in niveles:
        print(f"  {nivel.id}. {nivel.nombre}")
    id_nivel = pedir_entero("Número de nivel: ")
    return session.get(Nivel, id_nivel) if id_nivel else None


# ----------------------------------------------------------------------
# Operaciones CRUD
# ----------------------------------------------------------------------

def listar():
    """LISTAR todos los digimones ordenados por nombre."""
    mostrar_ejemplo(
        """
consulta = select(Digimon).order_by(Digimon.nombre)
digimones = session.scalars(consulta).all()
""",
        "SELECT * FROM digimones ORDER BY nombre;",
    )
    with SessionLocal() as session:
        consulta = select(Digimon).order_by(Digimon.nombre)
        digimones = session.scalars(consulta).all()
        imprimir_digimones(digimones)


def buscar():
    """BUSCAR digimones por parte del nombre, sin distinguir mayúsculas."""
    texto = input("Texto a buscar en el nombre: ").strip()
    mostrar_ejemplo(
        f"""
consulta = (select(Digimon)
            .where(Digimon.nombre.ilike("%{texto}%"))
            .order_by(Digimon.nombre))
digimones = session.scalars(consulta).all()
""",
        f"""
SELECT * FROM digimones
WHERE LOWER(nombre) LIKE LOWER('%{texto}%')
ORDER BY nombre;
""",
    )
    with SessionLocal() as session:
        consulta = (
            select(Digimon)
            .where(Digimon.nombre.ilike(f"%{texto}%"))
            .order_by(Digimon.nombre)
        )
        imprimir_digimones(session.scalars(consulta).all())


def filtrar_por_nivel():
    """FILTRAR digimones por nivel usando un JOIN con la tabla niveles."""
    with SessionLocal() as session:
        nivel = elegir_nivel(session)
        if nivel is None:
            print("Nivel no válido.")
            return
        mostrar_ejemplo(
            f"""
consulta = (select(Digimon)
            .join(Digimon.nivel)
            .where(Nivel.nombre == "{nivel.nombre}")
            .order_by(Digimon.nombre))
digimones = session.scalars(consulta).all()
""",
            f"""
SELECT d.* FROM digimones d
JOIN niveles n ON n.id = d.nivel_id
WHERE n.nombre = '{nivel.nombre}'
ORDER BY d.nombre;
""",
        )
        consulta = (
            select(Digimon)
            .join(Digimon.nivel)
            .where(Nivel.nombre == nivel.nombre)
            .order_by(Digimon.nombre)
        )
        imprimir_digimones(session.scalars(consulta).all())


def crear():
    """CREAR un digimon nuevo (lo registra como creado por el primer admin)."""
    nombre = input("Nombre del nuevo digimon: ").strip()
    if not nombre:
        print("El nombre es obligatorio.")
        return

    with SessionLocal() as session:
        nivel = elegir_nivel(session)
        if nivel is None:
            print("Nivel no válido.")
            return
        tipo = input("Tipo (Enter = sin tipo): ").strip() or None

        admin = session.scalar(select(Usuario).where(Usuario.rol == "admin").limit(1))
        if admin is None:
            print("No hay ningún admin. Ejecuta antes: python -m scripts.probar_orm")
            return

        mostrar_ejemplo(
            f"""
digimon = Digimon(nombre="{nombre}", tipo={tipo!r},
                  nivel=nivel, creado_por=admin)
session.add(digimon)
session.commit()
""",
            f"""
INSERT INTO digimones (nombre, tipo, nivel_id, creado_por_id)
VALUES ('{nombre}', {f"'{tipo}'" if tipo else 'NULL'}, {nivel.id}, {admin.id});
COMMIT;
""",
        )
        digimon = Digimon(nombre=nombre, tipo=tipo, nivel=nivel, creado_por=admin)
        session.add(digimon)
        try:
            session.commit()
        except IntegrityError:
            # Por ejemplo, el nombre ya existe (UNIQUE): se deshace la transacción
            session.rollback()
            print(f"\nError: ya existe un digimon llamado '{nombre}'. Se ha hecho ROLLBACK.")
            return
        print(f"\nCreado '{digimon.nombre}' con id {digimon.id}.")


def actualizar():
    """ACTUALIZAR el nombre y/o el tipo de un digimon elegido por id."""
    id_digimon = pedir_entero("Id del digimon a modificar: ")

    with SessionLocal() as session:
        digimon = session.get(Digimon, id_digimon) if id_digimon else None
        if digimon is None:
            print("No existe un digimon con ese id.")
            return

        print(f"Actual: nombre={digimon.nombre!r}, tipo={digimon.tipo!r}")
        nuevo_nombre = input("Nuevo nombre (Enter = no cambiar): ").strip()
        nuevo_tipo = input("Nuevo tipo (Enter = no cambiar, '-' = quitar): ").strip()

        if nuevo_nombre:
            digimon.nombre = nuevo_nombre
        if nuevo_tipo == "-":
            digimon.tipo = None
        elif nuevo_tipo:
            digimon.tipo = nuevo_tipo

        mostrar_ejemplo(
            f"""
digimon = session.get(Digimon, {id_digimon})
digimon.nombre = {digimon.nombre!r}
digimon.tipo = {digimon.tipo!r}
session.commit()   # la sesión detecta los cambios y genera el UPDATE
""",
            f"""
UPDATE digimones
SET nombre = '{digimon.nombre}', tipo = {f"'{digimon.tipo}'" if digimon.tipo else 'NULL'},
    fecha_modificacion = CURRENT_TIMESTAMP
WHERE id = {id_digimon};
COMMIT;
""",
        )
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            print("\nError: ya existe otro digimon con ese nombre. Se ha hecho ROLLBACK.")
            return
        print(f"\nActualizado: nombre={digimon.nombre!r}, tipo={digimon.tipo!r}")


def borrar():
    """BORRAR un digimon elegido por id (y sus filas en equipo_digimon)."""
    id_digimon = pedir_entero("Id del digimon a borrar: ")

    with SessionLocal() as session:
        digimon = session.get(Digimon, id_digimon) if id_digimon else None
        if digimon is None:
            print("No existe un digimon con ese id.")
            return

        confirmar = input(f"¿Seguro que quieres borrar a '{digimon.nombre}'? (s/n): ")
        if confirmar.strip().lower() != "s":
            print("Cancelado.")
            return

        mostrar_ejemplo(
            f"""
digimon = session.get(Digimon, {id_digimon})
session.delete(digimon)
session.commit()
""",
            f"""
DELETE FROM digimones WHERE id = {id_digimon};
COMMIT;
""",
        )
        session.delete(digimon)
        session.commit()
        print(f"\nBorrado '{digimon.nombre}'.")


def cambiar_echo():
    """Activa o desactiva que se muestre el SQL real generado."""
    engine.echo = not engine.echo
    print(f"echo {'ACTIVADO' if engine.echo else 'DESACTIVADO'}")


# ----------------------------------------------------------------------
# Menú principal
# ----------------------------------------------------------------------

OPCIONES = {
    "1": ("Listar todos", listar),
    "2": ("Buscar por nombre", buscar),
    "3": ("Filtrar por nivel (JOIN)", filtrar_por_nivel),
    "4": ("Crear digimon", crear),
    "5": ("Actualizar digimon", actualizar),
    "6": ("Borrar digimon", borrar),
    "7": ("Activar/desactivar echo (ver el SQL real)", cambiar_echo),
}


def main():
    """Muestra el menú en bucle hasta que se elige salir."""
    while True:
        print(f"\n===== CRUD de digimones (echo: {'sí' if engine.echo else 'no'}) =====")
        for clave, (texto, _) in OPCIONES.items():
            print(f"  {clave}. {texto}")
        print("  0. Salir")

        try:
            opcion = input("Opción: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if opcion == "0":
            break
        if opcion in OPCIONES:
            OPCIONES[opcion][1]()
            input("\nPulsa Enter para volver al menú...")
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()