"""Vista de la sección Usuarios (de momento solo el título)."""

import flet as ft


@ft.control
class UsuariosView(ft.Column):
    """Pantalla de Usuarios. Hereda de ft.Column para colocar sus controles en vertical."""

    def init(self):
        """Crea los controles de la vista (se llama una vez al crear el objeto)."""
        self.expand = True
        self.controls = [
            ft.Text("Usuarios", size=30, weight=ft.FontWeight.BOLD),
        ]