"""Vista de la sección Digimones (de momento solo el título)."""

import flet as ft


@ft.control
class DigimonesView(ft.Column):
    """Pantalla de Digimones. Hereda de ft.Column para colocar sus controles en vertical."""

    def init(self):
        """Crea los controles de la vista (se llama una vez al crear el objeto)."""
        self.expand = True
        self.controls = [
            ft.Text("Digimones", size=30, weight=ft.FontWeight.BOLD),
        ]