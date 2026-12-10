# Modelo de datos

Alternativa elegida: **A (3 tablas)**, decidida el 03/12/2026. Ampliada el 10/12/2026 con los **equipos** (2 tablas más y una relación N:M).

```mermaid
erDiagram
    USUARIOS  ||--o{ DIGIMONES      : "crea"
    NIVELES   ||--o{ DIGIMONES      : "clasifica"
    USUARIOS  ||--o{ EQUIPOS        : "tiene"
    EQUIPOS   ||--o{ EQUIPO_DIGIMON : "contiene"
    DIGIMONES ||--o{ EQUIPO_DIGIMON : "forma parte de"

    USUARIOS {
        int      id PK
        string   nombre_usuario UK "VARCHAR(50), obligatorio"
        string   hash_contrasena "VARCHAR(255), obligatorio"
        string   rol "VARCHAR(20): 'admin' o 'usuario'"
        boolean  activo "por defecto True"
        datetime fecha_alta "se rellena sola"
    }

    NIVELES {
        int    id PK
        string nombre UK "VARCHAR(30): Fresh, Rookie..."
        int    orden "1, 2, 3... para ordenar el desplegable"
    }

    DIGIMONES {
        int      id PK
        string   nombre UK "VARCHAR(100), obligatorio"
        string   imagen_url "VARCHAR(500), opcional"
        string   tipo "VARCHAR(50), opcional"
        int      nivel_id FK "-> niveles.id, obligatorio"
        int      creado_por_id FK "-> usuarios.id, obligatorio"
        datetime fecha_alta "se rellena sola"
        datetime fecha_modificacion "se actualiza en cada edición"
    }

    EQUIPOS {
        int      id PK
        string   nombre "VARCHAR(50), obligatorio, único por usuario"
        int      usuario_id FK "-> usuarios.id (dueño), obligatorio"
        datetime fecha_alta "se rellena sola"
    }

    EQUIPO_DIGIMON {
        int equipo_id  PK, FK "-> equipos.id, ON DELETE CASCADE"
        int digimon_id PK, FK "-> digimones.id, ON DELETE CASCADE"
    }
```

## Relaciones
| Relación | Cardinalidad | Motivo |
|---|---|---|
| niveles - digimones | 1:N | Un nivel tiene muchos digimones y cada Digimon tiene un solo nivel |
| usuarios - digimones | 1:N | Un usuario crea muchos digimones y cada Digimon tiene un solo creador |
| usuarios - equipos | 1:N | Un usuario tiene varios equipos y cada equipo tiene un solo dueño |
| equipos - digimones | N:M | Un equipo tiene varios digimones y un mismo Digimon puede estar en muchos equipos. Se guarda en la tabla intermedia `equipo_digimon` |

## Claves y restricciones
- `equipo_digimon` tiene una clave primaria compuesta (`equipo_id`, `digimon_id`): así un Digimon no puede estar dos veces en el mismo equipo.
- En `equipos`, la pareja (`usuario_id`, `nombre`) es única: un usuario no puede tener dos equipos con el mismo nombre, pero dos usuarios sí pueden usar el mismo nombre.
- `ON DELETE CASCADE` en `equipo_digimon`: si se borra un equipo o un Digimon, se borran sus filas de la tabla intermedia, nunca el otro lado.
- El máximo de 6 digimones por equipo no se puede expresar en la tabla: se comprueba en `app/services/`.
- En SQLAlchemy, la N:M se hace con una `Table` de asociación y `relationship(secondary=...)`. Como el orden no importa, no hace falta una clase para la tabla intermedia.

## Por qué la A y no la B
La alternativa B era más normalizada: una tabla `roles` y los tipos en una relación N:M con una tabla intermedia `digimon_tipo`. La descartamos porque:
- Cambiaba el requisito 14 (el tipo es texto libre y opcional).
- Con solo dos roles fijos, una tabla de roles no aporta nada.
- La API solo trae nombre, imagen y nivel, así que la tabla de tipos quedaría vacía al importar.
- Eran 6 tablas en vez de 3 para el mismo resultado.

## Por qué añadimos los equipos
Queríamos que los usuarios no solo consultaran el catálogo, sino que pudieran montar sus propios equipos. Además así el proyecto tiene una relación N:M real, que es uno de los conceptos de la fase 1.

## Pendiente
- `nivel_id` es obligatorio. Qué hacer cuando al importar llega un nivel que no existe (crearlo o saltar el registro) se decide al hacer la importación.
- En SQLite las claves foráneas (y por tanto el `ON DELETE CASCADE`) solo se aplican si se activan con `PRAGMA foreign_keys=ON`. Hay que tenerlo en cuenta al crear `app/database.py`.
