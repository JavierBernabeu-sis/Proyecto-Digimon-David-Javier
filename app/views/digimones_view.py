"""Vista de la sección Digimones: listado en una tabla, crear y editar.

Solo usa los repositorios y el componente del formulario,
nunca SQLAlchemy directamente.
"""

import flet as ft

from app.components.formulario_digimon import FormularioDigimon
from app.repositories import digimones_repository

# Temporal hasta que haya login: los digimones nuevos los crea el admin (id 1)
USUARIO_ACTUAL_ID = 1


@ft.control
class DigimonesView(ft.Column):
    """Pantalla de Digimones. Hereda de ft.Column para colocar sus controles en vertical."""

    def init(self):
        """Crea los controles de la vista (se llama una vez al crear el objeto)."""
        self.expand = True
        # Si hay muchos digimones, la columna hace scroll
        self.scroll = ft.ScrollMode.AUTO

        # Contenedor de la tabla: al recargar solo se cambia su content
        self.zona_tabla = ft.Container()
        self._recargar_tabla()

        self.controls = [
            ft.Text("Digimones", size=30, weight=ft.FontWeight.BOLD),
            ft.Button(
                "Nuevo digimon",
                icon=ft.Icons.ADD,
                on_click=lambda e: self._abrir_formulario(),
            ),
            self.zona_tabla,
        ]

    # ------------------------------------------------------------------
    # Tabla
    # ------------------------------------------------------------------

    def _recargar_tabla(self):
        """Vuelve a leer los digimones del repositorio y rehace la tabla."""
        digimones = digimones_repository.listar_digimones()
        if digimones:
            self.zona_tabla.content = self._crear_tabla(digimones)
        else:
            self.zona_tabla.content = ft.Text("Todavía no hay digimones.", italic=True)

    def _crear_tabla(self, digimones):
        """Devuelve un DataTable con una fila por digimon."""
        return ft.DataTable(
            columns=[
                ft.DataColumn(label="Imagen"),
                ft.DataColumn(label="Nombre"),
                ft.DataColumn(label="Nivel"),
                ft.DataColumn(label="Tipo"),
                ft.DataColumn(label="Acciones"),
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
                ft.DataCell(
                    content=ft.IconButton(
                        icon=ft.Icons.EDIT,
                        tooltip="Editar",
                        # d=digimon guarda el digimon de ESTA fila
                        on_click=lambda e, d=digimon: self._abrir_formulario(d),
                    )
                ),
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

    # ------------------------------------------------------------------
    # Formulario (crear y editar)
    # ------------------------------------------------------------------

    def _abrir_formulario(self, digimon=None):
        """Abre el formulario: vacío para crear o con los datos para editar."""
        formulario = FormularioDigimon()
        formulario.preparar(
            digimon=digimon,
            creado_por_id=USUARIO_ACTUAL_ID,
            al_guardar=self._recargar_tabla,
        )
        self.page.show_dialog(formulario)