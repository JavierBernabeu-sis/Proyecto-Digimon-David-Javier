"""Prueba del repositorio de digimones.

Ejecutar desde la raíz del proyecto:
    python -m scripts.probar_repositorio_digimones

OJO: borra y vuelve a crear las tablas de digimones.db (igual que probar_orm).
"""
from app.database import SessionLocal, engine
from app.models import Base, Nivel, Usuario
from app.repositories import digimones_repository as repo

# Sin el SQL en pantalla para que se lea mejor el resultado
engine.echo = False


def preparar_datos():
    """Deja la base de datos vacía con 2 niveles y 1 usuario."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        session.add_all([
            Nivel(nombre="Rookie", orden=1),
            Nivel(nombre="Champion", orden=2),
            Usuario(nombre_usuario="admin", hash_contrasena="hash-de-prueba", rol="admin"),
        ])
        session.commit()


def mostrar(titulo, digimones):
    """Imprime una lista de digimones con su nivel."""
    print(f"\n--- {titulo} ({len(digimones)}) ---")
    for d in digimones:
        # d.nivel.nombre funciona con la sesión cerrada gracias a selectinload
        print(f"  {d.id}: {d.nombre} ({d.nivel.nombre})")


def main():
    preparar_datos()

    print("1. Crear")
    for nombre, nivel in [("Agumon", 1), ("Gabumon", 1), ("Greymon", 2), ("Garurumon", 2)]:
        d = repo.crear_digimon(nombre, nivel_id=nivel, creado_por_id=1, tipo="Vacuna")
        print(f"  Creado {d.nombre} con id {d.id}")

    mostrar("2. Listar todos", repo.listar_digimones())
    mostrar("3. Buscar 'MON' (sin distinguir mayúsculas)", repo.buscar_digimones("MON"))
    mostrar("4. Filtrar por nivel 2", repo.filtrar_por_nivel(2))
    mostrar("5. Buscar 'gr' en nivel 2", repo.buscar_digimones("gr", nivel_id=2))

    print("\n6. Obtener por id")
    print(f"  id 1 -> {repo.obtener_digimon(1)}")
    print(f"  id 99 -> {repo.obtener_digimon(99)}")

    print("\n7. Actualizar")
    d = repo.actualizar_digimon(1, "Agumon X", nivel_id=2, tipo="Vacuna")
    print(f"  {d.nombre} ahora es {d.nivel.nombre}")

    print("\n8. Errores esperados")
    pruebas = [
        ("crear con nombre repetido", lambda: repo.crear_digimon("Gabumon", 1, 1)),
        ("actualizar con el nombre de otro", lambda: repo.actualizar_digimon(1, "Greymon", 2)),
        ("actualizar id que no existe", lambda: repo.actualizar_digimon(99, "Nadie", 1)),
        ("crear con nivel que no existe", lambda: repo.crear_digimon("Patamon", 7, 1)),
        ("borrar id que no existe", lambda: repo.borrar_digimon(99)),
    ]
    for descripcion, prueba in pruebas:
        try:
            prueba()
            print(f"  {descripcion}: NO ha dado error (mal)")
        except repo.DigimonError as e:
            print(f"  {descripcion}: {type(e).__name__} -> {e}")

    print("\n9. Borrar")
    repo.borrar_digimon(2)
    mostrar("Después de borrar el id 2", repo.listar_digimones())


if __name__ == "__main__":
    main()