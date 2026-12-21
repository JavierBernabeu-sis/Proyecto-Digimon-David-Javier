"""Formulario de digimon en un diálogo: sirve para crear y para editar.

Se usa en dos pasos:
    formulario = FormularioDigimon()
    formulario.preparar(digimon, creado_por_id, al_guardar)
- Sin digimon (None): crea uno nuevo.
- Con digimon: rellena los campos con sus datos y lo actualiza.
Al guardar bien, cierra el diálogo y llama a al_guardar() para que
la vista recargue la tabla.
"""

import flet as ft

from app.repositories import digimones_repository, niveles_repository
from app.repositories.digimones_repository import DigimonError, NombreRepetidoError


@ft.control
class FormularioDigimon(ft.AlertDialog):
    """Diálogo con los campos nombre, nivel, tipo e imagen_url."""

    def init(self):
        """Crea los campos y los botones del diálogo."""
        self.modal = True  # no se cierra pulsando fuera
        self.title = ft.Text("Nuevo digimon")

        # Datos para guardar: los rellena preparar(). No son propiedades de Flet,
        # así que Flet no intenta enviarlos a la interfaz
        self.digimon = None        # None = crear, un Digimon = editar
        self.creado_por_id = None  # quién crea el digimon (solo al crear)
        self.al_guardar = None     # función que se llama al guardar bien

        self.campo_nombre = ft.TextField(label="Nombre *", autofocus=True)
        self.campo_nivel = ft.Dropdown(
            label="Nivel *",
            options=[
                ft.DropdownOption(key=str(nivel.id), text=nivel.nombre)
                for nivel in niveles_repository.listar_niveles()
            ],
        )
        self.campo_tipo = ft.TextField(label="Tipo")
        self.campo_imagen = ft.TextField(label="URL de la imagen")
        # Para errores que no son de un campo concreto
        self.texto_error = ft.Text("", color=ft.Colors.ERROR)

        self.content = ft.Column(
            [
                self.campo_nombre,
                self.campo_nivel,
                self.campo_tipo,
                self.campo_imagen,
                self.texto_error,
            ],
            tight=True,  # el diálogo ocupa solo lo que necesitan los campos
            width=400,
        )
        self.actions = [
            ft.TextButton("Cancelar", on_click=self._cancelar),
            ft.Button("Guardar", on_click=self._guardar),
        ]

    def preparar(self, digimon=None, creado_por_id=None, al_guardar=None):
        """Deja el formulario listo para crear (digimon=None) o para editar."""
        self.digimon = digimon
        self.creado_por_id = creado_por_id
        self.al_guardar = al_guardar

        # Al editar, los campos empiezan con los datos del digimon
        if digimon:
            self.title.value = "Editar digimon"
            self.campo_nombre.value = digimon.nombre
            self.campo_nivel.value = str(digimon.nivel_id)
            self.campo_tipo.value = digimon.tipo or ""
            self.campo_imagen.value = digimon.imagen_url or ""

    def _cancelar(self, e):
        """Cierra el diálogo sin guardar."""
        self.page.pop_dialog()

    def _limpiar_errores(self):
        """Quita los errores que se mostraron en el intento anterior."""
        self.campo_nombre.error = None
        self.campo_nivel.error_text = None
        self.texto_error.value = ""

    def _validar(self):
        """Error de validación: comprueba los campos obligatorios antes de ir
        a la base de datos. Devuelve True si todo está bien."""
        valido = True
        if not (self.campo_nombre.value or "").strip():
            self.campo_nombre.error = "El nombre es obligatorio."
            valido = False
        if not self.campo_nivel.value:
            # En Flet 1.0.4 el Dropdown no tiene "error", usa error_text
            self.campo_nivel.error_text = "Elige un nivel."
            valido = False
        return valido

    def _guardar(self, e):
        """Valida, guarda con el repositorio y, si va bien, cierra y avisa."""
        self._limpiar_errores()
        if not self._validar():
            return  # la página se actualiza sola y salen los errores

        nombre = self.campo_nombre.value.strip()
        nivel_id = int(self.campo_nivel.value)
        # Los opcionales vacíos se guardan como None (NULL), no como ""
        tipo = (self.campo_tipo.value or "").strip() or None
        imagen_url = (self.campo_imagen.value or "").strip() or None

        try:
            if self.digimon:
                digimones_repository.actualizar_digimon(
                    self.digimon.id, nombre, nivel_id, tipo, imagen_url
                )
            else:
                digimones_repository.crear_digimon(
                    nombre, nivel_id, self.creado_por_id, tipo, imagen_url
                )
        except NombreRepetidoError as error:
            # Error de base de datos que sí es de un campo: debajo del nombre
            self.campo_nombre.error = str(error)
            return
        except DigimonError as error:
            # Cualquier otro error del repositorio, debajo de los campos
            self.texto_error.value = str(error)
            return

        self.page.pop_dialog()
        if self.al_guardar:
            self.al_guardar()