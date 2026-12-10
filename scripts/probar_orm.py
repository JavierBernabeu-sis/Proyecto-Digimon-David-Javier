"""Script de prueba del ORM.

BORRA todas las tablas y las vuelve a crear vacías, inserta datos de prueba
(2 usuarios, 5 niveles, 11 digimones y 2 equipos) y después prueba las
operaciones básicas: listar, buscar por nombre, filtrar por nivel,
actualizar y borrar.

Antes de cada operación se imprime el SQL que escribiríamos a mano, para
compararlo con el que genera SQLAlchemy (echo=True).

¡Cuidado! Borra todo lo que haya en la base de datos. Úsalo solo en desarrollo.

Ejecutar desde la raíz del proyecto:
    python -m scripts.probar_orm
"""
from sqlalchemy import func, select

from app.database import SessionLocal, engine
from app.models import Base, Digimon, Equipo, Nivel, Usuario

# (nombre, orden) de los niveles de prueba
NIVELES = [
    ("In Training", 2),
    ("Rookie", 3),
    ("Champion", 4),
    ("Ultimate", 5),
    ("Mega", 6),
]

# (nombre, nivel, tipo) de los digimones de prueba. tipo es opcional (None = NULL)
DIGIMONES = [
    ("Agumon", "Rookie", "Vaccine"),
    ("Koromon", "In Training", None),
    ("Gabumon", "Rookie", "Data"),
    ("Patamon", "Rookie", None),
    ("Greymon", "Champion", "Vaccine"),
    ("Garurumon", "Champion", None),
    ("Angemon", "Champion", None),
    ("MetalGreymon", "Ultimate", None),
    ("WereGarurumon", "Ultimate", None),
    ("WarGreymon", "Mega", "Vaccine"),
    ("MetalGarurumon", "Mega", "Data"),
]


def titulo(texto, sql_a_mano):
    """Imprime el nombre de la operación y el SQL que escribiríamos a mano."""
    print(f"\n{'=' * 70}\n{texto}\n{'=' * 70}")
    print(f"SQL a mano:\n{sql_a_mano}\n--- SQL generado por SQLAlchemy (echo) ---")


# ----------------------------------------------------------------------
# Preparación: tablas y datos de prueba
# ----------------------------------------------------------------------

def reiniciar_base_de_datos():
    """Borra todas las tablas (DROP TABLE) y las crea de nuevo (CREATE TABLE)."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def insertar_datos_prueba(session):
    """Inserta usuarios, niveles, digimones y equipos, y confirma la transacción."""
    admin = Usuario(
        nombre_usuario="admin_prueba",
        hash_contrasena="hash-falso-solo-para-pruebas",  # el hash real llegará con el login
        rol="admin",
    )
    usuario = Usuario(
        nombre_usuario="usuario_prueba",
        hash_contrasena="hash-falso-solo-para-pruebas",
        # rol no se indica: se usa el valor por defecto "usuario"
    )

    # Diccionario nombre -> objeto Nivel, para enlazar cada digimon con su nivel
    niveles = {nombre: Nivel(nombre=nombre, orden=orden) for nombre, orden in NIVELES}

    # Diccionario nombre -> objeto Digimon (todos creados por el admin)
    digimones = {
        nombre: Digimon(nombre=nombre, nivel=niveles[nivel], tipo=tipo, creado_por=admin)
        for nombre, nivel, tipo in DIGIMONES
    }

    # Un equipo para cada usuario (máximo 6 digimones por equipo)
    equipo_admin = Equipo(nombre="Equipo Mega", usuario=admin)
    equipo_admin.digimones.extend([digimones["WarGreymon"], digimones["MetalGarurumon"]])

    equipo_usuario = Equipo(nombre="Mis rookies", usuario=usuario)
    equipo_usuario.digimones.extend(
        [digimones["Agumon"], digimones["Gabumon"], digimones["Patamon"]]
    )

    # Los objetos enlazados (niveles, digimones, equipos) se guardan con los usuarios
    session.add_all([admin, usuario])
    session.commit()


# ----------------------------------------------------------------------
# Operaciones
# ----------------------------------------------------------------------

def listar_todos(session):
    """LISTAR: todos los digimones ordenados por nombre, con su nivel."""
    titulo(
        "4. LISTAR todos los digimones",
        "SELECT * FROM digimones ORDER BY nombre;",
    )
    consulta = select(Digimon).order_by(Digimon.nombre)
    for digimon in session.scalars(consulta):
        # Acceder a digimon.nivel lanza un SELECT a niveles (carga lazy)
        print(f"  {digimon.id:>2}  {digimon.nombre:<15} {digimon.nivel.nombre}")


def buscar_por_nombre(session, texto):
    """BUSCAR: digimones cuyo nombre contiene el texto, sin distinguir mayúsculas."""
    titulo(
        f"5. BUSCAR por nombre que contenga '{texto}'",
        f"SELECT * FROM digimones\n"
        f"WHERE LOWER(nombre) LIKE LOWER('%{texto}%')\n"
        f"ORDER BY nombre;",
    )
    consulta = (
        select(Digimon)
        .where(Digimon.nombre.ilike(f"%{texto}%"))
        .order_by(Digimon.nombre)
    )
    resultados = session.scalars(consulta).all()
    print(f"  Encontrados: {[d.nombre for d in resultados]}")


def filtrar_por_nivel(session, nombre_nivel):
    """FILTRAR: digimones de un nivel, uniendo con la tabla niveles (JOIN)."""
    titulo(
        f"6. FILTRAR por nivel '{nombre_nivel}' (con JOIN)",
        f"SELECT d.* FROM digimones d\n"
        f"JOIN niveles n ON n.id = d.nivel_id\n"
        f"WHERE n.nombre = '{nombre_nivel}'\n"
        f"ORDER BY d.nombre;",
    )
    consulta = (
        select(Digimon)
        .join(Digimon.nivel)
        .where(Nivel.nombre == nombre_nivel)
        .order_by(Digimon.nombre)
    )
    resultados = session.scalars(consulta).all()
    print(f"  Encontrados: {[d.nombre for d in resultados]}")


def actualizar(session, nombre, nuevo_tipo, nueva_imagen):
    """ACTUALIZAR: cambia el tipo y la imagen de un digimon."""
    titulo(
        f"7. ACTUALIZAR '{nombre}'",
        f"UPDATE digimones\n"
        f"SET tipo = '{nuevo_tipo}', imagen_url = '{nueva_imagen}',\n"
        f"    fecha_modificacion = CURRENT_TIMESTAMP\n"
        f"WHERE nombre = '{nombre}';\n"
        f"COMMIT;",
    )
    digimon = session.scalar(select(Digimon).where(Digimon.nombre == nombre))
    print(f"  Antes:   tipo={digimon.tipo!r}, imagen_url={digimon.imagen_url!r}")

    # Solo se cambian atributos: la sesión detecta el cambio y genera el UPDATE
    digimon.tipo = nuevo_tipo
    digimon.imagen_url = nueva_imagen
    session.commit()

    print(f"  Después: tipo={digimon.tipo!r}, imagen_url={digimon.imagen_url!r}")


def borrar(session, nombre):
    """BORRAR: elimina un digimon y sus filas en equipo_digimon."""
    titulo(
        f"8. BORRAR '{nombre}'",
        f"DELETE FROM digimones WHERE nombre = '{nombre}';\n"
        f"COMMIT;\n"
        f"(con ON DELETE CASCADE, la BD borraría sola sus filas de equipo_digimon)",
    )
    digimon = session.scalar(select(Digimon).where(Digimon.nombre == nombre))
    session.delete(digimon)
    session.commit()

    quedan = session.scalar(select(func.count()).select_from(Digimon))
    print(f"  Borrado. Quedan {quedan} digimones")


# ----------------------------------------------------------------------
# Programa principal
# ----------------------------------------------------------------------

def main():
    """Reinicia la BD, inserta los datos de prueba y ejecuta las operaciones."""
    print("\n=== 1-3. Reiniciando la base de datos e insertando datos ===")
    reiniciar_base_de_datos()

    with SessionLocal() as session:
        insertar_datos_prueba(session)

        listar_todos(session)
        buscar_por_nombre(session, "garu")
        filtrar_por_nivel(session, "Rookie")
        actualizar(
            session,
            "Agumon",
            nuevo_tipo="Vaccine (editado)",
            nueva_imagen="https://ejemplo.com/agumon.png",  # URL ficticia de prueba
        )
        borrar(session, "Patamon")


if __name__ == "__main__":
    main()