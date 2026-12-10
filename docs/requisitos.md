# Requisitos funcionales

Panel de administración de Digimon. Definidos en la fase 1 (03/12/2026). Equipos añadidos el 10/12/2026.

## Acceso y usuarios
1. Para usar la aplicación hay que iniciar sesión con nombre de usuario y contraseña. No hay registro libre.
2. Hay dos roles: administrador y usuario normal.
3. Solo el administrador gestiona las cuentas, desde una pantalla del panel: crear, editar, desactivar y cambiar el rol.
4. Las contraseñas se guardan cifradas con un hash, nunca en texto plano.
5. El primer administrador se crea con un script (`scripts/crear_admin.py`).
6. Desde cualquier pantalla se puede cerrar sesión.

## Digimon
7. El administrador puede crear, ver, editar y borrar digimones.
8. El usuario normal puede ver el listado, buscar y consultar el detalle de cada Digimon, pero no puede crear, editar ni borrar digimones. Además gestiona sus propios equipos (requisitos 24 a 30).
9. Al borrar, sale un diálogo de confirmación y el registro se elimina definitivamente.
10. El nombre de cada Digimon es único.

## Datos de un Digimon
11. nombre: obligatorio y único.
12. imagen: URL, opcional.
13. nivel: relación con la tabla `niveles`, que contiene Fresh, In Training, Rookie, Champion...
14. tipo: texto libre, opcional (por ejemplo "Dragón").
15. fecha de alta: se rellena sola al crearlo.
16. fecha de modificación: se actualiza sola en cada edición.
17. creado por: relación con el usuario que lo dio de alta.

## Búsqueda
18. Búsqueda por nombre con coincidencia parcial y sin distinguir mayúsculas.
19. Filtro por nivel, que se puede combinar con la búsqueda por nombre.
20. Los resultados salen ordenados por nombre, sin paginación.

## Carga de datos
21. El administrador tiene un botón de importar en el panel que carga los digimones desde la Digimon API o desde los JSON de prueba.
22. Si al importar un Digimon ya existe con ese nombre, se salta y no se duplica.
23. Además de importarlos, los digimones se pueden crear a mano.

## Equipos
24. Cada usuario, sea administrador o normal, puede tener varios equipos de digimones.
25. Cada equipo tiene un nombre, que no se puede repetir entre los equipos del mismo usuario.
26. Un usuario puede crear, renombrar y borrar sus propios equipos, y añadir o quitar digimones de ellos. No puede ver ni tocar los equipos de otros usuarios.
27. Un equipo tiene como máximo 6 digimones, elegidos entre los que hay en la base de datos.
28. Un Digimon no puede estar repetido dentro del mismo equipo, pero sí puede estar en equipos distintos.
29. El orden de los digimones dentro del equipo no importa.
30. Borrar un equipo no borra sus digimones. Si el administrador borra un Digimon, desaparece de todos los equipos en los que estaba.
