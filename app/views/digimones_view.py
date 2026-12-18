"""Vista de la sección Digimones: listado en una tabla.

Solo usa el repositorio de digimones, nunca SQLAlchemy directamente.
"""

import flet as ft

from app.repositories import digimones_repository


@ft.control
class DigimonesView(ft.Column):
    """Pantalla de Digimones. Hereda de ft.Column para colocar sus controles en vertical."""

    def init(self):
        """Crea los controles de la vista (se llama una vez al crear el objeto)."""
        self.expand = True
        # Si hay muchos digimones, la columna hace scroll
        self.scroll = ft.ScrollMode.AUTO

        digimones = digimones_repository.listar_digimones()

        if digimones:
            contenido = self._crear_tabla(digimones)
        else:
            contenido = ft.Text("Todavía no hay digimones.", italic=True)

        self.controls = [
            ft.Text("Digimones", size=30, weight=ft.FontWeight.BOLD),
            contenido,
        ]

    def _crear_tabla(self, digimones):
        """Devuelve un DataTable con una fila por digimon."""
        return ft.DataTable(
            columns=[
                ft.DataColumn(label="Imagen"),
                ft.DataColumn(label="Nombre"),
                ft.DataColumn(label="Nivel"),
                ft.DataColumn(label="Tipo"),
            ],
            rows=[self._crear_fila(d) for d in digimones],
        )

    def _crear_fila(self, digimon):
        """Devuelve la fila (DataRow) de un digimon."""
        return ft.DataRow(
            cells=[
                ft.DataCell(content=self._crear_miniatura(digimon.imagen_url)),
                ft.DataCell(content=digimon.nombre),
                # El nivel viene cargado del repositorio (selectinload)
                ft.DataCell(content=digimon.nivel.nombre),
                ft.DataCell(content=digimon.tipo or "-"),
            ]
        )

    def _crear_miniatura(self, imagen_url):
        """Imagen pequeña del digimon, o un icono si no tiene o no carga."""
        icono = ft.Icon(ft.Icons.IMAGE_NOT_SUPPORTED_OUTLINED, size=30)
        if not imagen_url:
            return icono
        return ft.Image(
            src=imagen_url,
            width=40,
            height=40,
            fit=ft.BoxFit.CONTAIN,
            error_content=icono,  # si la URL falla, sale el icono
        )