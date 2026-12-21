"""Formulario de nivel en un diálogo: sirve para crear y para renombrar.

Se usa en dos pasos, igual que FormularioDigimon:
    formulario = FormularioNivel()
    formulario.preparar(nivel, al_guardar)
- Sin nivel (None): crea uno nuevo.
- Con nivel: rellena los campos y lo renombra.
Al guardar bien, cierra el diálogo y llama a al_guardar().
"""

import flet as ft

from app.repositories import niveles_repository
from app.repositories.niveles_repository import NivelError, NivelRepetidoError


@ft.control
class FormularioNivel(ft.AlertDialog):
    """Diálogo con los campos nombre y orden."""

    def init(self):
        """Crea los campos y los botones del diálogo."""
        self.modal = True  # no se cierra pulsando fuera
        self.title = ft.Text("Nuevo nivel")

        # Datos para guardar: los rellena preparar(). No son propiedades de Flet
        self.nivel = None       # None = crear, un Nivel = renombrar
        self.al_guardar = None  # función que se llama al guardar bien

        self.campo_nombre = ft.TextField(label="Nombre *", autofocus=True)
        self.campo_orden = ft.TextField(
            label="Orden *",
            hint_text="Posición en el desplegable (1, 2, 3...)",
            keyboard_type=ft.KeyboardType.NUMBER,
            input_filter=ft.NumbersOnlyInputFilter(),  # solo deja escribir cifras
        )
        # Para errores que no son de un campo concreto
        self.texto_error = ft.Text("", color=ft.Colors.ERROR)

        self.content = ft.Column(
            [self.campo_nombre, self.campo_orden, self.texto_error],
            tight=True,
            width=350,
        )
        self.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: self.page.pop_dialog()),
            ft.Button("Guardar", on_click=self._guardar),
        ]

    def preparar(self, nivel=None, al_guardar=None):
        """Deja el formulario listo para crear (nivel=None) o para renombrar."""
        self.nivel = nivel
        self.al_guardar = al_guardar
        if nivel:
            self.title.value = "Renombrar nivel"
            self.campo_nombre.value = nivel.nombre
            self.campo_orden.value = str(nivel.orden)

    def _limpiar_errores(self):
        """Quita los errores que se mostraron en el intento anterior."""
        self.campo_nombre.error = None
        self.campo_orden.error = None
        self.texto_error.value = ""

    def _validar(self):
        """Error de validación: campos obligatorios. Devuelve True si todo está bien."""
        valido = True
        if not (self.campo_nombre.value or "").strip():
            self.campo_nombre.error = "El nombre es obligatorio."
            valido = False
        if not (self.campo_orden.value or "").strip():
            self.campo_orden.error = "El orden es obligatorio."
            valido = False
        return valido

    def _guardar(self, e):
        """Valida, guarda con el repositorio y, si va bien, cierra y avisa."""
        self._limpiar_errores()
        if not self._validar():
            return

        nombre = self.campo_nombre.value.strip()
        orden = int(self.campo_orden.value)  # el filtro solo deja cifras

        try:
            if self.nivel:
                niveles_repository.renombrar_nivel(self.nivel.id, nombre, orden)
            else:
                niveles_repository.crear_nivel(nombre, orden)
        except NivelRepetidoError as error:
            self.campo_nombre.error = str(error)
            return
        except NivelError as error:
            self.texto_error.value = str(error)
            return

        self.page.pop_dialog()
        if self.al_guardar:
            self.al_guardar()