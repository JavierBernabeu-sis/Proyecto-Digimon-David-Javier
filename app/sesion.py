"""Datos de quien está usando la aplicación.

Temporal hasta que haya login: de momento son valores fijos.
Cuando haya login, se rellenarán con el usuario que inicie sesión.
Está en su propio archivo para que main.py y las vistas lo lean
sin importarse unos a otros.
"""

# True = admin: ve las secciones Niveles y Usuarios y el botón Importar datos
ES_ADMIN = True

# Usuario que crea los digimones nuevos (el admin de los scripts de prueba)
USUARIO_ACTUAL_ID = 1
