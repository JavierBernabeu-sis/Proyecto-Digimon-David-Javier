"""Vista de la sección Equipos (de momento solo el título)."""

import flet as ft


@ft.control
class EquiposView(ft.Column):
    """Pantalla de Equipos. Hereda de ft.Column para colocar sus controles en vertical."""

    def init(self):
        """Crea los controles de la vista (se llama una vez al crear el objeto)."""
        self.expand = True
        self.controls = [
            ft.Text("Equipos", size=30, weight=ft.FontWeight.BOLD),
        ]