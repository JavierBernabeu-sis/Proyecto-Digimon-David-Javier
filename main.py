"""Punto de entrada: configura la página y monta el panel con la barra lateral."""

import flet as ft

from app.views.digimones_view import DigimonesView
from app.views.equipos_view import EquiposView
from app.views.niveles_view import NivelesView
from app.views.usuarios_view import UsuariosView

# Temporal hasta que haya login: con False desaparecen las secciones Niveles y Usuarios
ES_ADMIN = True


def main(page: ft.Page):
    page.title = "Panel de administración de Digimon"
    page.window.width = 900
    page.window.height = 600

    # Cada sección: (texto, icono, icono seleccionado, clase de la vista)
    secciones = [
        ("Digimones", ft.Icons.CATCHING_POKEMON_OUTLINED, ft.Icons.CATCHING_POKEMON, DigimonesView),
        ("Equipos", ft.Icons.GROUPS_OUTLINED, ft.Icons.GROUPS, EquiposView),
    ]
    if ES_ADMIN:
        secciones.append(("Niveles", ft.Icons.LAYERS_OUTLINED, ft.Icons.LAYERS, NivelesView))
        secciones.append(("Usuarios", ft.Icons.PERSON_OUTLINE, ft.Icons.PERSON, UsuariosView))

    # Zona de la derecha: al empezar muestra la primera sección
    contenido = ft.Container(content=secciones[0][3](), expand=True, padding=20)

    def cambiar_seccion(e):
        """Se ejecuta al pulsar un destino: pone la vista que corresponde al índice."""
        indice = e.control.selected_index
        contenido.content = secciones[indice][3]()

    barra = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=100,
        destinations=[
            ft.NavigationRailDestination(icon=icono, selected_icon=icono_sel, label=texto)
            for texto, icono, icono_sel, _ in secciones
        ],
        on_change=cambiar_seccion,
    )

    page.add(
        ft.Row(
            [barra, ft.VerticalDivider(width=1), contenido],
            expand=True,
        )
    )


if __name__ == "__main__":
    ft.run(main)