"""Vista de la sección Digimones: listado en una tabla, crear, editar, borrar e importar.

Solo usa los repositorios, el servicio de importación y el componente
del formulario, nunca SQLAlchemy directamente.
"""

import flet as ft

from app import sesion
from app.components.formulario_digimon import FormularioDigimon
from app.repositories import digimones_repository
from app.repositories.digimones_repository import DigimonError
from app.services import importacion_service
from app.services.importacion_service import ImportacionError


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

        botones = [
            ft.Button(
                "Nuevo digimon",
                icon=ft.Icons.ADD,
                on_click=lambda e: self._abrir_formulario(),
            ),
        ]
        # El botón de importar solo lo ve el admin
        if sesion.ES_ADMIN:
            botones.append(
                ft.Button(
                    "Importar datos",
                    icon=ft.Icons.DOWNLOAD,
                    on_click=lambda e: self._importar(),
                )
            )

        self.controls = [
            ft.Text("Digimones", size=30, weight=ft.FontWeight.BOLD),
            ft.Row(botones),
            self.zona_tabla,
        ]

    # ------------------------------------------------------------------
    # Tabla
    # ------------------------------------------------------------------

    def _recargar_tabla(self):
        """Vuelve a leer los digimones del repositorio y rehace la tabla.

        Solo cambia los controles. Para que se vea en pantalla después de
        guardar o borrar hay que usar _refrescar_tabla().
        """
        digimones = digimones_repository.listar_digimones()
        if digimones:
            self.zona_tabla.content = self._crear_tabla(digimones)
        else:
            self.zona_tabla.content = ft.Text("Todavía no hay digimones.", italic=True)

    def _refrescar_tabla(self):
        """Recarga la tabla y envía el cambio a la pantalla.

        Hace falta update() porque show_dialog() y pop_dialog() ya llaman a
        update() por dentro, y en Flet 1.0.4, si en un evento ya se ha llamado
        a update(), la actualización automática del final no se hace.
        """
        self._recargar_tabla()
        self.zona_tabla.update()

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
                    content=ft.Row(
                        [
                            ft.IconButton(
                                icon=ft.Icons.EDIT,
                                tooltip="Editar",
                                # d=digimon guarda el digimon de ESTA fila
                                on_click=lambda e, d=digimon: self._abrir_formulario(d),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE,
                                icon_color=ft.Colors.ERROR,
                                tooltip="Borrar",
                                on_click=lambda e, d=digimon: self._confirmar_borrado(d),
                            ),
                        ],
                        spacing=0,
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
            creado_por_id=sesion.USUARIO_ACTUAL_ID,
            al_guardar=self._refrescar_tabla,
        )
        self.page.show_dialog(formulario)

    # ------------------------------------------------------------------
    # Borrar
    # ------------------------------------------------------------------

    def _confirmar_borrado(self, digimon):
        """Paso 1: abre el diálogo que pregunta si de verdad se quiere borrar."""
        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Borrar digimon"),
            content=ft.Text(f"¿Seguro que quieres borrar {digimon.nombre}?"),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
                ft.Button(
                    "Borrar",
                    icon=ft.Icons.DELETE,
                    # Solo se guarda el id: es lo único que necesita el repositorio
                    on_click=lambda e, id_=digimon.id: self._borrar(id_),
                ),
            ],
        )
        self.page.show_dialog(dialogo)

    def _borrar(self, digimon_id):
        """Paso 2: cierra el diálogo, borra con el repositorio, recarga y avisa."""
        self.page.pop_dialog()
        try:
            digimones_repository.borrar_digimon(digimon_id)
            mensaje = "Digimon borrado"
        except DigimonError as error:
            # Por ejemplo, si otro usuario ya lo había borrado
            mensaje = str(error)

        self._refrescar_tabla()
        self.page.show_dialog(ft.SnackBar(content=ft.Text(mensaje)))

    # ------------------------------------------------------------------
    # Importar (solo admin)
    # ------------------------------------------------------------------

    def _importar(self):
        """Importa datos/muestra_api_digimon.json, recarga la tabla y enseña el resumen."""
        try:
            resumen = importacion_service.importar_digimones(sesion.USUARIO_ACTUAL_ID)
            mensaje = importacion_service.describir_resumen(resumen)
        except ImportacionError as error:
            mensaje = str(error)

        self._refrescar_tabla()
        self.page.show_dialog(ft.SnackBar(content=ft.Text(mensaje)))
