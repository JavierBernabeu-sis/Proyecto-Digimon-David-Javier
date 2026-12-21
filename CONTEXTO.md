# CONTEXTO DEL PROYECTO
(Pega este archivo al inicio de cada conversación con la IA)
 
## 1. Proyecto
- Nombre: Panel de administración de Digimon
- Objetivo: CRUD de digimones con búsqueda y login, con base de datos y ORM
- Repositorio: https://github.com/JavierBernabeu-sis/Proyecto-Digimon-David-Javier
- Fase actual: Fase 5 - Catálogos, relaciones e inicializar datos terminada (5.1, 5.2 y 5.3)
- Última actualización: 21/12/2026
 
## 2. Versiones (OBLIGATORIO RESPETAR)
- Python: 3.10.12
- Flet: 1.0 (compatible con 1.0). Versión instalada (pip show flet): 1.0.4
- SQLAlchemy: 2.x, estilo 2.0 (DeclarativeBase, Mapped, mapped_column, select())
- python-dotenv: para leer el .env desde config.py
- Base de datos actual: SQLite (digimones.db)  |  Futuro: MariaDB/MySQL
- Sistema operativo: Linux  |  Editor: Visual Studio Code  |  Entorno virtual: env/
 
## 3. PROHIBIDO (sintaxis antigua)
- Flet: ft.app(target=main), ElevatedButton, ft.colors, error_text en TextField (se usa error), page.go, page.open, Dropdown on_change (se usa on_select)
- Excepción: el Dropdown de Flet 1.0.4 no tiene error, ahí sí se usa error_text
- SQLAlchemy: declarative_base(), session.query(), sintaxis 1.x
- Si no estás seguro de que algo exista en mi versión, dímelo. No lo inventes.
 
## 4. Estructura de carpetas (aprobada en la fase 1)
Partimos de la estructura que propuso el profesor y añadimos docs/, datos/, los __init__.py y PROMPT_ARRANQUE.md.
```
Proyecto-Digimon-David-Javier/
├── env/                    # entorno virtual (NO se sube a Git)
├── main.py                 # punto de entrada (configura la página)
├── config.py               # lee la configuración desde .env
├── .env                    # NO se sube a Git (credenciales)
├── .env.example            # plantilla sin datos reales (sí se sube)
├── .gitignore
├── requirements.txt        # versiones fijadas
├── CONTEXTO.md             # contexto para la IA
├── PROMPT_ARRANQUE.md      # reglas para la IA
├── BITACORA.md             # registro del trabajo con IA
├── README.md
├── digimones.db            # base de datos SQLite (NO se sube a Git, se genera sola)
├── app/
│   ├── __init__.py
│   ├── sesion.py           # ES_ADMIN y USUARIO_ACTUAL_ID (temporal hasta el login)
│   ├── database.py         # engine, SessionLocal y crear_tablas()
│   ├── models.py           # modelos SQLAlchemy
│   ├── repositories/       # acceso a datos (CRUD, búsquedas)
│   ├── services/           # lógica de negocio (login, importación API)
│   ├── views/              # pantallas de Flet
│   └── components/         # componentes de interfaz reutilizables
├── docs/                   # requisitos.md, modelo_datos.md
├── datos/                  # JSON de prueba + LEEME.md
├── scripts/                # probar_orm.py, menu_orm.py, probar_repositorio_digimones.py, contar_consultas.py, seed.py (luego crear_admin.py)
└── tests/
```
- Cada subcarpeta de app/ lleva su propio __init__.py. tests/ lleva un .gitkeep mientras esté vacía
- Capas: views -> services -> repositories -> models/database -> config (.env). Las vistas nunca importan SQLAlchemy
- Cambiar de SQLite a MariaDB solo afecta a DATABASE_URL en el .env
- Los scripts se ejecutan desde la raíz con python -m scripts.nombre (sin .py)
 
## 5. Modelo de datos (Alternativa A + equipos)
| Tabla | Campos principales | Relaciones |
|-------|--------------------|------------|
| usuarios | id (PK), nombre_usuario (VARCHAR(50), único), hash_contrasena (VARCHAR(255)), rol (VARCHAR(20): 'admin' o 'usuario'), activo (bool, por defecto True), fecha_alta (automática) | 1:N con digimones (un usuario crea muchos) y 1:N con equipos |
| niveles | id (PK), nombre (VARCHAR(30), único), orden (int, para ordenar el desplegable) | 1:N con digimones (un nivel tiene muchos) |
| digimones | id (PK), nombre (VARCHAR(100), único, obligatorio), imagen_url (VARCHAR(500), opcional), tipo (VARCHAR(50), opcional), nivel_id (FK niveles.id, obligatorio), creado_por_id (FK usuarios.id, obligatorio), fecha_alta (automática), fecha_modificacion (se actualiza en cada edición) | N:1 con niveles, N:1 con usuarios y N:M con equipos |
| equipos | id (PK), nombre (VARCHAR(50), único por usuario), usuario_id (FK usuarios.id, obligatorio), fecha_alta (automática) | N:1 con usuarios (dueño) y N:M con digimones |
| equipo_digimon | equipo_id (PK, FK equipos.id, ON DELETE CASCADE), digimon_id (PK, FK digimones.id, ON DELETE CASCADE) | tabla intermedia de la N:M equipos-digimones |
 
Diagrama completo en docs/modelo_datos.md y requisitos en docs/requisitos.md. Los datos de la Digimon API tienen los campos name, img y level (ver datos/LEEME.md).
 
Implementado en app/models.py: clases Usuario, Nivel, Digimon y Equipo, y la tabla equipo_digimon (Table, sin clase).
Relaciones (relationship con back_populates): Usuario.digimones_creados <-> Digimon.creado_por, Usuario.equipos <-> Equipo.usuario, Nivel.digimones <-> Digimon.nivel, Equipo.digimones <-> Digimon.equipos (secondary=equipo_digimon).
 
## 6. Decisiones tomadas
- 30/11/2026 Fijar Flet 1.0.4 en requirements.txt - ya existe la 1.1.x y no queremos cambios de API
- 30/11/2026 SQLite para desarrollo - más sencillo, el cambio a MariaDB será solo cambiar la URL en .env
- 03/12/2026 Requisitos: dos roles (admin hace CRUD y gestiona usuarios, usuario normal solo ve y busca), sin registro libre, primer admin con scripts/crear_admin.py - quitamos atributo y descripción de los datos de un Digimon
- 03/12/2026 Búsqueda por nombre parcial sin distinguir mayúsculas + filtro por nivel, ordenada por nombre y sin paginación
- 03/12/2026 Importación con un botón del panel (solo admin) desde la API o los JSON, saltando los nombres repetidos
- 03/12/2026 Modelo de datos: Alternativa A (3 tablas) en vez de la normalizada con roles y tipos N:M - cumple los requisitos con menos complejidad
- 03/12/2026 nivel_id obligatorio - qué hacer con niveles desconocidos al importar se decide al hacer la importación
- 10/12/2026 Añadimos equipos: cada usuario (admin o normal) gestiona sus propios equipos, varios por usuario, máximo 6 digimones por equipo sin repetir, sin orden. Relación N:M equipos-digimones con la tabla intermedia equipo_digimon y ON DELETE CASCADE - el usuario normal pasa a poder gestionar sus equipos (cambia el requisito 8)
- 10/12/2026 Estructura de carpetas: la del profesor con 5 cambios (__init__.py, comentario en español, docs/, datos/ con LEEME.md, PROMPT_ARRANQUE.md en el árbol) - el diagrama y los requisitos tienen que estar en el repositorio y los JSON juntos con su descripción
- 10/12/2026 config.py lee DATABASE_URL con python-dotenv (por defecto sqlite:///digimones.db) - las credenciales nunca van en el código
- 10/12/2026 PRAGMA foreign_keys=ON con un evento "connect" del engine en app/database.py - SQLite ignora las FK si no se activan en cada conexión
- 10/12/2026 echo=True en el engine durante el desarrollo - para ver el SQL que genera el ORM. Se pondrá a False más adelante
- 10/12/2026 El máximo de 6 digimones por equipo se comprueba en services/, no en la base de datos - no se puede hacer con una restricción sencilla
- 10/12/2026 rol y activo usan default (lo pone Python al insertar con el ORM), no server_default - siempre insertamos con el ORM
- 10/12/2026 Las fechas automáticas (CURRENT_TIMESTAMP) se guardan en UTC en SQLite - al mostrarlas habrá que convertirlas a hora local
- 10/12/2026 La carga lazy de las relaciones provoca el problema N+1 al listar - se resolverá en los repositorios con selectinload
- 10/12/2026 Navegación con NavigationRail a la izquierda y un Container a la derecha que cambia de vista en on_change - es el control de Flet para una barra lateral
- 10/12/2026 Las vistas son clases con @ft.control que heredan de ft.Column y crean sus controles en init() - es la forma de hacer controles propios en Flet 1.0.4
- 10/12/2026 ES_ADMIN como variable temporal para ocultar lo que es solo de admin: las secciones Niveles y Usuarios y el botón Importar datos (ahora está a True). Desde el 21/12/2026 está en app/sesion.py - se quitará cuando haya login y se usará el rol del usuario
- 18/12/2026 No llamamos a page.update() en los manejadores de eventos - en Flet 1.0.4 la página se actualiza sola al terminar el manejador (ver la excepción del 21/12/2026)
- 18/12/2026 El repositorio de digimones lanza errores propios (DigimonError y sus hijos NombreRepetidoError, DigimonNoEncontradoError y DatosNoValidosError) - la vista los captura y enseña el mensaje sin saber nada de SQLAlchemy
- 18/12/2026 El listado usa ft.DataTable con las columnas Imagen, Nombre, Nivel y Tipo - el nivel viene cargado con selectinload y se puede usar con la sesión cerrada
- 21/12/2026 Un solo formulario (FormularioDigimon, un ft.AlertDialog en app/components/) para crear y editar, que se abre con page.show_dialog() y se cierra con page.pop_dialog() - así no se repite el código
- 21/12/2026 Los datos que no son de Flet (el digimon, funciones) no se declaran como campos de la clase @ft.control, se guardan como atributos en un método (preparar()) - Flet intenta enviar los campos a la interfaz y da "Cannot serialize"
- 21/12/2026 USUARIO_ACTUAL_ID = 1 (el admin) como creador de los digimones nuevos, ahora en app/sesion.py - se quitará cuando haya login
- 21/12/2026 Niveles como catálogo con su propia sección (solo admin): listar, crear, renombrar (nombre y orden) y borrar - los niveles dejan de depender de los scripts de prueba
- 21/12/2026 Un nivel solo se borra si ningún digimon lo usa (NivelEnUsoError) - la FK nivel_id ya lo impide, pero así el mensaje es claro
- 21/12/2026 La columna Digimones de Niveles se calcula con una sola consulta GROUP BY (contar_digimones_por_nivel) - evita una consulta por cada nivel
- 21/12/2026 ES_ADMIN y USUARIO_ACTUAL_ID pasan a app/sesion.py - la vista necesitaba ES_ADMIN y no puede importar main.py (import circular). Con el login se rellenará ahí
- 21/12/2026 Importación en app/services/importacion_service.py, usada por scripts/seed.py y por el botón Importar datos - un solo código para los dos
- 21/12/2026 La importación es idempotente: lee una vez los niveles y nombres que hay y salta lo que ya existe (también los nombres repetidos dentro del JSON) - se puede ejecutar varias veces sin duplicar ni dar error
- 21/12/2026 Niveles desconocidos al importar: se crean con orden = el mayor que haya + 1. Se descartan los registros sin nombre, sin nivel o con textos más largos que la columna, y una img demasiado larga se guarda como None - decide lo que estaba pendiente del 03/12/2026
- 21/12/2026 Los repositorios que devuelven digimones cargan el nivel con selectinload - medido con scripts/contar_consultas.py: siempre 2 consultas en vez de 1 + niveles distintos, y sin él daría DetachedInstanceError con la sesión cerrada
- 21/12/2026 Borrar con un ft.AlertDialog de confirmación y un ft.SnackBar al terminar, los dos con page.show_dialog() - así no se borra nada por un clic sin querer y el usuario ve qué ha pasado
- 21/12/2026 Excepción a la decisión del 18/12: si en un evento se llama a show_dialog() o pop_dialog(), hay que llamar a update() del control que ha cambiado (_refrescar_tabla() hace self.zona_tabla.update()) - esos métodos llaman a update() por dentro y entonces Flet no hace la actualización automática
 
## 7. Convenciones de código
- Nombres en español (dominio) y docstrings en español
- La interfaz (views) NO importa SQLAlchemy: solo usa repositorios
- Una clase por pantalla; componentes reutilizables en app/components
- Vistas: archivo app/views/<seccion>_view.py con la clase <Seccion>View (@ft.control, hereda de ft.Column, controles en init())
- Repositorios: archivo app/repositories/<tabla>_repository.py con funciones (no clases) y errores propios en español
- Formularios: app/components/formulario_<tabla>.py con una clase que hereda de ft.AlertDialog y se usa en dos pasos (crear el objeto y llamar a preparar())
- En una clase @ft.control solo se declaran con tipo propiedades que Flet pueda enviar (texto, números, controles). Lo demás va como atributo normal
- Después de cerrar o abrir un diálogo en un evento, refrescar con update() lo que haya cambiado. En init() no se llama a update() porque la vista aún no está en la página
- Credenciales siempre en .env (nunca en el código ni en el chat)
- Una sesión por operación: with SessionLocal() as session: ... session.commit(), y rollback si salta IntegrityError
- Consultas con select() + session.scalars() / session.scalar() / session.get(). Nunca session.query()
 
## 8. Estado actual
- Hecho (fase 0): entorno virtual (env), Flet 1.0.4 y SQLAlchemy 2.x instalados, main.py con el Hola mundo, .gitignore, repositorio en GitHub enlazado
- Hecho (fase 1): requisitos funcionales (30 puntos, incluidos los equipos), modelo de datos (Alternativa A + equipos, 5 tablas) y estructura de carpetas creada
- Hecho (fase 2): .env con DATABASE_URL, config.py, app/database.py (engine con echo, SessionLocal, crear_tablas, PRAGMA foreign_keys=ON), app/models.py (5 tablas con sus relaciones), scripts/probar_orm.py y scripts/menu_orm.py
- Hecho (fase 3): main.py con NavigationRail (Digimones, Equipos y Usuarios) y las vistas app/views/digimones_view.py, equipos_view.py y usuarios_view.py, de momento solo con su título
- Hecho (fase 3 / prompt 3.2): entendida la navegación: on_change se dispara al pulsar, selected_index da la posición en la lista secciones y con ella se cambia contenido.content. En Flet 1.0.4 no hace falta page.update()
- Hecho (fase 4 / 4.1): app/repositories/digimones_repository.py (listar, buscar, filtrar por nivel, obtener, crear, actualizar y borrar, con selectinload y errores propios) y scripts/probar_repositorio_digimones.py
- Hecho (fase 4 / 4.2): digimones_view.py muestra el listado en un ft.DataTable (Imagen, Nombre, Nivel y Tipo)
- Hecho (fase 4 / 4.3): app/repositories/niveles_repository.py (listar_niveles), app/components/formulario_digimon.py (FormularioDigimon) y en la vista el botón Nuevo digimon y el lápiz de editar en cada fila
- Hecho (fase 4 / 4.4): papelera en cada fila con diálogo de confirmación y SnackBar, y _refrescar_tabla() para que la tabla se vea actualizada al crear, editar y borrar
- Hecho (fase 5 / 5.1): niveles_repository.py (listar, contar digimones por nivel, crear, renombrar y borrar con errores propios), app/components/formulario_nivel.py, app/views/niveles_view.py y la sección Niveles en main.py
- Hecho (fase 5 / 5.2): entendida la relación digimon-nivel (se guarda nivel_id, digimon.nivel es un relationship) y medido el N+1 con scripts/contar_consultas.py. El desplegable de nivel ya estaba desde el 4.3
- Hecho (fase 5 / 5.3): app/services/importacion_service.py, scripts/seed.py, botón Importar datos (solo admin), app/sesion.py, usuarios_repository.py (obtener_usuario) y los 3 JSON del profesor en datos/
- Funciona:
  - python main.py abre el panel con la barra lateral y al pulsar cada sección cambia el título de la derecha (con ES_ADMIN = True salen Niveles y Usuarios y con False no)
  - En Digimones sale la tabla. Con Nuevo digimon y con el lápiz se abre el formulario, se validan los campos obligatorios, sale el error de nombre repetido debajo del nombre y al guardar la tabla se recarga al momento
  - Con la papelera sale la confirmación. Cancelar no hace nada y Borrar quita la fila al momento y enseña "Digimon borrado"
  - En Niveles se crean, renombran y borran niveles. Un nivel con digimones no se deja borrar y los niveles nuevos salen en el desplegable del formulario de digimon
  - python -m scripts.contar_consultas enseña con echo=True el SQL del listado con y sin selectinload y cuenta las consultas (no modifica la base de datos)
  - python -m scripts.seed importa datos/muestra_api_digimon.json (16 leídos, 15 creados la primera vez). La segunda vez 0 creados y sin errores. Con una ruta importa otro JSON (python -m scripts.seed datos/muestra_api_casos_limite.json)
  - El botón Importar datos de Digimones hace lo mismo, recarga la tabla y enseña el resumen. Con ES_ADMIN = False no sale
  - python -m scripts.probar_repositorio_digimones prueba todas las funciones del repositorio y sus errores
  - python -m scripts.probar_orm borra y crea las tablas en digimones.db, inserta 2 usuarios, 5 niveles, 11 digimones y 2 equipos, y prueba listar, buscar, filtrar con JOIN, actualizar y borrar
  - python -m scripts.menu_orm es un menú interactivo para hacer el CRUD de digimones viendo el código SQLAlchemy, el SQL equivalente y el SQL real
  - Comprobado que las FK funcionan (insertar con nivel_id inexistente da IntegrityError) y que el UNIQUE del nombre hace ROLLBACK
- Pendiente (más adelante): requirements.txt (incluir python-dotenv), .env.example
- Errores abiertos: ninguno
 
## 9. Siguiente tarea
- Siguiente fase de la guía
- Queda por hacer: búsqueda y filtro por nivel en la vista (el repositorio ya tiene buscar_digimones), login con roles (rellenará app/sesion.py), equipos, gestión de usuarios e importación desde la API
 
## 10. Código de referencia
(Pega solo los archivos necesarios para la tarea, completos)
- En general: main.py, app/sesion.py, app/models.py y los archivos de app/ de la parte que se vaya a tocar (repositories, services, components y views)