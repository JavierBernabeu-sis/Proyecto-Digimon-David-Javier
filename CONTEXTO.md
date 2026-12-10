# CONTEXTO DEL PROYECTO
(Pega este archivo al inicio de cada conversación con la IA)
 
## 1. Proyecto
- Nombre: Panel de administración de Digimon
- Objetivo: CRUD de digimones con búsqueda y login, con base de datos y ORM
- Repositorio: https://github.com/JavierBernabeu-sis/Proyecto-Digimon-David-Javier
- Fase actual: Fase 1 - Diseño (requisitos, modelo de datos y estructura) terminada
- Última actualización: 10/12/2026
 
## 2. Versiones (OBLIGATORIO RESPETAR)
- Python: 3.10.12
- Flet: 1.0 (compatible con 1.0). Versión instalada (pip show flet): 1.0.4
- SQLAlchemy: 2.x, estilo 2.0 (DeclarativeBase, Mapped, mapped_column, select())
- Base de datos actual: SQLite (digimones.db)  |  Futuro: MariaDB/MySQL
- Sistema operativo: Linux  |  Editor: Visual Studio Code
 
## 3. PROHIBIDO (sintaxis antigua)
- Flet: ft.app(target=main), ElevatedButton, ft.colors, error_text, page.go, page.open, Dropdown on_change
- SQLAlchemy: declarative_base(), session.query(), sintaxis 1.x
- Si no estás seguro de que algo exista en mi versión, dímelo. No lo inventes.
 
## 4. Estructura de carpetas (aprobada en la fase 1)
Partimos de la estructura que propuso el profesor y añadimos docs/, datos/, los __init__.py y PROMPT_ARRANQUE.md.
```
Proyecto-Digimon-David-Javier/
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
├── app/
│   ├── __init__.py
│   ├── database.py         # engine y sesiones
│   ├── models.py           # modelos SQLAlchemy
│   ├── repositories/       # acceso a datos (CRUD, búsquedas)
│   ├── services/           # lógica de negocio (login, importación API)
│   ├── views/              # pantallas de Flet
│   └── components/         # componentes de interfaz reutilizables
├── docs/                   # requisitos.md, modelo_datos.md
├── datos/                  # JSON de prueba + LEEME.md
├── scripts/                # seed.py, crear_admin.py...
└── tests/
```
- Cada subcarpeta de app/ lleva su propio __init__.py. scripts/, tests/ y datos/ llevan un .gitkeep mientras estén vacías
- Capas: views -> services -> repositories -> models/database -> config (.env). Las vistas nunca importan SQLAlchemy
- Cambiar de SQLite a MariaDB solo afecta a DATABASE_URL en el .env
 
## 5. Modelo de datos (Alternativa A + equipos)
| Tabla | Campos principales | Relaciones |
|-------|--------------------|------------|
| usuarios | id (PK), nombre_usuario (VARCHAR(50), único), hash_contrasena (VARCHAR(255)), rol (VARCHAR(20): 'admin' o 'usuario'), activo (bool, por defecto True), fecha_alta (automática) | 1:N con digimones (un usuario crea muchos) y 1:N con equipos |
| niveles | id (PK), nombre (VARCHAR(30), único), orden (int, para ordenar el desplegable) | 1:N con digimones (un nivel tiene muchos) |
| digimones | id (PK), nombre (VARCHAR(100), único, obligatorio), imagen_url (VARCHAR(500), opcional), tipo (VARCHAR(50), opcional), nivel_id (FK niveles.id, obligatorio), creado_por_id (FK usuarios.id, obligatorio), fecha_alta (automática), fecha_modificacion (se actualiza en cada edición) | N:1 con niveles, N:1 con usuarios y N:M con equipos |
| equipos | id (PK), nombre (VARCHAR(50), único por usuario), usuario_id (FK usuarios.id, obligatorio), fecha_alta (automática) | N:1 con usuarios (dueño) y N:M con digimones |
| equipo_digimon | equipo_id (PK, FK equipos.id, ON DELETE CASCADE), digimon_id (PK, FK digimones.id, ON DELETE CASCADE) | tabla intermedia de la N:M equipos-digimones |
 
Diagrama completo en docs/modelo_datos.md y requisitos en docs/requisitos.md. Los datos de la Digimon API tienen los campos name, img y level (ver datos/LEEME.md).
 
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
 
## 7. Convenciones de código
- Nombres en español (dominio) y docstrings en español
- La interfaz (views) NO importa SQLAlchemy: solo usa repositorios
- Una clase por pantalla; componentes reutilizables en app/components
- Credenciales siempre en .env (nunca en el código ni en el chat)
 
## 8. Estado actual
- Hecho (fase 0): entorno virtual (.venv), Flet 1.0.4 y SQLAlchemy 2.x instalados, main.py con el Hola mundo, .gitignore, repositorio en GitHub enlazado
- Hecho (fase 1): requisitos funcionales (30 puntos, incluidos los equipos), modelo de datos (Alternativa A + equipos, 5 tablas) y estructura de carpetas creada
- Funciona: el Hola mundo (python main.py abre la ventana)
- Pendiente (más adelante): requirements.txt, .env.example, subir los JSON de datos de prueba a datos/
- Errores abiertos: ninguno
 
## 9. Siguiente tarea
- Fase 2: crear config.py (lee DATABASE_URL del .env), app/database.py (engine y sesiones) y app/models.py (Usuario, Nivel, Digimon, Equipo y la tabla equipo_digimon) y comprobar que se crean las tablas en digimones.db (con PRAGMA foreign_keys=ON en SQLite)
 
## 10. Código de referencia
(Pega solo los archivos necesarios para la tarea, completos)
 