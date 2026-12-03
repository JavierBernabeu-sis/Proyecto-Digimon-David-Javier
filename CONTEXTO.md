# CONTEXTO DEL PROYECTO
(Pega este archivo al inicio de cada conversación con la IA)
 
## 1. Proyecto
- Nombre: Panel de administración de Digimon
- Objetivo: CRUD de digimones con búsqueda y login, con base de datos y ORM
- Repositorio: https://github.com/JavierBernabeu-sis/Proyecto-Digimon-David-Javier
- Fase actual: Fase 0 - Creación del entorno (casi terminada)
- Última actualización: 03/12/2026
 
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
 
## 4. Estructura de carpetas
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
├── LEEME.md                # descripción de los datos de prueba
├── app/
│   ├── __init__.py
│   ├── database.py         # engine y sesiones
│   ├── models.py           # modelos SQLAlchemy
│   ├── repositories/       # acceso a datos (CRUD, búsquedas)
│   ├── services/           # lógica de negocio (login, importación API)
│   ├── views/              # pantallas de Flet
│   └── components/         # componentes de interfaz reutilizables
├── scripts/                # seed.py, crear_admin.py...
└── tests/
```
(Cada subcarpeta de app/ lleva su propio __init__.py. scripts/ y tests/ llevan un .gitkeep mientras estén vacías)
 
## 5. Modelo de datos
| Tabla | Campos principales | Relaciones |
|-------|--------------------|------------|
| [..]  | [..]               | [..]       |
 
Los datos de la Digimon API tienen los campos name, img y level (ver LEEME.md).
 
## 6. Decisiones tomadas
- 30/11/2026 Fijar Flet 1.0.4 en requirements.txt - ya existe la 1.1.x y no queremos cambios de API
- 30/11/2026 SQLite para desarrollo - más sencillo, el cambio a MariaDB será solo cambiar la URL en .env
 
## 7. Convenciones de código
- Nombres en español (dominio) y docstrings en español
- La interfaz (views) NO importa SQLAlchemy: solo usa repositorios
- Una clase por pantalla; componentes reutilizables en app/components
- Credenciales siempre en .env (nunca en el código ni en el chat)
 
## 8. Estado actual
- Hecho: entorno virtual (.venv), Flet 1.0.4 y SQLAlchemy 2.x instalados, main.py con el Hola mundo, .gitignore, repositorio en GitHub enlazado
- Funciona: el Hola mundo (python main.py abre la ventana)
- Pendiente de la fase 0: requirements.txt, .env.example, estructura de carpetas de app/, scripts/ y tests/, subir los JSON de datos de prueba que describe LEEME.md
- Errores abiertos: ninguno
 
## 9. Siguiente tarea
- Terminar la fase 0 (lo pendiente del punto 8)
- Fase 1: definir el modelo de datos (sección 5), config.py y app/database.py con SQLite
 
## 10. Código de referencia
(Pega solo los archivos necesarios para la tarea, completos)

