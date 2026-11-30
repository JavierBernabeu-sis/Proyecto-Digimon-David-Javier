"""Punto de entrada del panel de administración de Digimon."""
import flet as ft


def main(page: ft.Page):
    """Configura la página principal y muestra un texto de prueba."""
    page.title = "Panel Digimon - Hola mundo"
    page.add(ft.Text("¡Hola, mundo desde Flet 1.0!", size=30))


if __name__ == "__main__":
    ft.run(main)