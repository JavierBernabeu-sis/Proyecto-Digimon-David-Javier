# CONTEXTO DEL PROYECTO
Ya hemos hecho la fase 0, que es creación del entorno, enlace con VS y primer archivo(hola mundo.py)

## 1. Proyecto
- Nombre: Panel de administración de Digimon
- Objetivo: CRUD de digimones con búsqueda y login, con base de datos y ORM
- Fase actual: [Fase 0 - Creación del entorno]
- Última actualización: [30/11/2026]

## 2. Versiones (OBLIGATORIO RESPETAR)
- Python: [3.10.12]
- Flet: 1.0 (compatible con 1.0). Versión instalada (pip show flet): [1.0.4]
- SQLAlchemy: 2.x, estilo 2.0 (DeclarativeBase, Mapped, mapped_column, select())
- Base de datos actual: [SQLite: digimones.db]  |  Futuro: MariaDB/MySQL
- Sistema operativo Linux / editor: [Visual studio Code]

## 3. PROHIBIDO (sintaxis antigua)
- Flet: ft.app(target=main), ElevatedButton, ft.colors, error_text, page.go, page.open, Dropdown on_change
- SQLAlchemy: declarative_base(), session.query(), sintaxis 1.x
- Si no estás seguro de que algo exista en mi versión, dímelo. No lo inventes.

## 4. Estructura de carpetas
## 4.1 Estructura de carpetas recomendada
digimon_admin/
├── main.py                 # punto de entrada (configura la página)
├── config.py               # lee la configuración desde .env
├── .env                    # NO se sube a Git (credenciales)
├── .env.example            # plantilla sin datos reales (sí se sube)
├── .gitignore
├── requirements.txt        # versiones fijadas
├── CONTEXTO.md             # contexto para la IA
├── BITACORA.md             # registro del trabajo con IA
├── README.md
├── app/
│   ├── database.py         # engine y sesiones
│   ├── models.py           # modelos SQLAlchemy
│   ├── repositories/       # acceso a datos (CRUD, búsquedas)
│   ├── services/           # lógica de negocio (login, importación API)
│   ├── views/              # pantallas de Flet
│   └── components/         # Reusable UI components
├── scripts/                # seed.py, crear_admin.py...
└── tests/


## 5. Modelo de datos
| Tabla | Campos principales | Relaciones |
|-------|--------------------|------------|
| [..]  | [..]               | [..]       |

## 6. Decisiones tomadas
- [fecha] [decisión] - [motivo]

## 7. Convenciones de código
- Nombres en español (dominio) y docstrings en español
- La interfaz (views) NO importa SQLAlchemy: solo usa repositorios
- Una clase por pantalla; componentes reutilizables en app/components
- Credenciales siempre en .env (nunca en el código ni en el chat)

## 8. Estado actual
- Hecho: [..]
- Funciona: [..]
- Errores abiertos: [..]

## 9. Siguiente tarea
- [objetivo concreto de la próxima iteración]

## 10. Código de referencia
(Pega solo los archivos necesarios para la tarea, completos)



