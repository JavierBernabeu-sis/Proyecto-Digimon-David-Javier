"""Vista de la sección Niveles (solo admin): listar, crear, renombrar y borrar.

Sigue el mismo patrón que DigimonesView.
Solo usa el repositorio de niveles, nunca SQLAlchemy directamente.
"""

import flet as ft

from app.components.formulario_nivel import FormularioNivel
from app.repositories import niveles_repository
from app.repositories.niveles_repository import NivelError


@ft.control
class NivelesView(ft.Column):
    """Pantalla de Niveles. Hereda de ft.Column para colocar sus controles en vertical."""

    def init(self):
        """Crea los controles de la vista (se llama una vez al crear el objeto)."""
        self.expand = True
        self.scroll = ft.ScrollMode.AUTO

        # Contenedor de la tabla: al recargar solo se cambia su content
        self.zona_tabla = ft.Container()
        self._recargar_tabla()

        self.controls = [
            ft.Text("Niveles", size=30, weight=ft.FontWeight.BOLD),
            ft.Button(
                "Nuevo nivel",
                icon=ft.Icons.ADD,
                on_click=lambda e: self._abrir_formulario(),
            ),
            self.zona_tabla,
        ]

    # ------------------------------------------------------------------
    # Tabla
    # ------------------------------------------------------------------

    def _recargar_tabla(self):
        """Vuelve a leer los niveles y rehace la tabla (sin enviarla a la pantalla)."""
        niveles = niveles_repository.listar_niveles()
        totales = niveles_repository.contar_digimones_por_nivel()
        if niveles:
            self.zona_tabla.content = self._crear_tabla(niveles, totales)
        else:
            self.zona_tabla.content = ft.Text("Todavía no hay niveles.", italic=True)

    def _refrescar_tabla(self):
        """Recarga la tabla y envía el cambio a la pantalla.

        Hace falta update() porque show_dialog() y pop_dialog() ya llaman a
        update() por dentro y Flet no hace la actualización automática.
        """
        self._recargar_tabla()
        self.zona_tabla.update()

    def _crear_tabla(self, niveles, totales):
        """Devuelve un DataTable con una fila por nivel."""
        return ft.DataTable(
            columns=[
                ft.DataColumn(label="Orden", numeric=True),
                ft.DataColumn(label="Nombre"),
                ft.DataColumn(label="Digimones", numeric=True),
                ft.DataColumn(label="Acciones"),
            ],
            rows=[self._crear_fila(n, totales.get(n.id, 0)) for n in niveles],
        )

    def _crear_fila(self, nivel, total):
        """Devuelve la fila (DataRow) de un nivel. total = digimones que lo usan."""
        return ft.DataRow(
            cells=[
                ft.DataCell(content=str(nivel.orden)),
                ft.DataCell(content=nivel.nombre),
                ft.DataCell(content=str(total)),
                ft.DataCell(
                    content=ft.Row(
                        [
                            ft.IconButton(
                                icon=ft.Icons.EDIT,
                                tooltip="Renombrar",
                                on_click=lambda e, n=nivel: self._abrir_formulario(n),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE,
                                icon_color=ft.Colors.ERROR,
                                tooltip="Borrar",
                                on_click=lambda e, n=nivel: self._confirmar_borrado(n),
                            ),
                        ],
                        spacing=0,
                    )
                ),
            ]
        )

    # ------------------------------------------------------------------
    # Formulario (crear y renombrar)
    # ------------------------------------------------------------------

    def _abrir_formulario(self, nivel=None):
        """Abre el formulario: vacío para crear o con los datos para renombrar."""
        formulario = FormularioNivel()
        formulario.preparar(nivel=nivel, al_guardar=self._refrescar_tabla)
        self.page.show_dialog(formulario)

    # ------------------------------------------------------------------
    # Borrar
    # ------------------------------------------------------------------

    def _confirmar_borrado(self, nivel):
        """Paso 1: pregunta si de verdad se quiere borrar."""
        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Borrar nivel"),
            content=ft.Text(f"¿Seguro que quieres borrar el nivel {nivel.nombre}?"),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
                ft.Button(
                    "Borrar",
                    icon=ft.Icons.DELETE,
                    on_click=lambda e, id_=nivel.id: self._borrar(id_),
                ),
            ],
        )
        self.page.show_dialog(dialogo)

    def _borrar(self, nivel_id):
        """Paso 2: cierra el diálogo, intenta borrar, recarga y avisa."""
        self.page.pop_dialog()
        try:
            niveles_repository.borrar_nivel(nivel_id)
            mensaje = "Nivel borrado"
        except NivelError as error:
            # Por ejemplo NivelEnUsoError: lo usa algún digimon
            mensaje = str(error)

        self._refrescar_tabla()
        self.page.show_dialog(ft.SnackBar(content=ft.Text(mensaje)))