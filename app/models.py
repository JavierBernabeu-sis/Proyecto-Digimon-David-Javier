"""Modelos SQLAlchemy (estilo 2.0) del panel de Digimon.

Tablas: usuarios, niveles, digimones, equipos y la tabla intermedia
equipo_digimon (relación N:M entre equipos y digimones).
"""
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    String,
    Table,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Clase base de la que heredan todos los modelos."""


# Tabla intermedia de la relación N:M equipos <-> digimones.
# No tiene clase propia porque solo guarda las dos claves.
equipo_digimon = Table(
    "equipo_digimon",
    Base.metadata,
    Column(
        "equipo_id",
        ForeignKey("equipos.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "digimon_id",
        ForeignKey("digimones.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Usuario(Base):
    """Usuario del panel. El rol puede ser 'admin' o 'usuario'."""

    __tablename__ = "usuarios"
    __table_args__ = (
        CheckConstraint("rol IN ('admin', 'usuario')", name="ck_usuarios_rol"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre_usuario: Mapped[str] = mapped_column(String(50), unique=True)
    hash_contrasena: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(20), default="usuario")
    activo: Mapped[bool] = mapped_column(default=True)
    fecha_alta: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # 1:N -> digimones que ha creado este usuario
    digimones_creados: Mapped[list["Digimon"]] = relationship(
        back_populates="creado_por"
    )
    # 1:N -> equipos de este usuario
    equipos: Mapped[list["Equipo"]] = relationship(back_populates="usuario")

    def __repr__(self) -> str:
        return f"<Usuario id={self.id} nombre_usuario={self.nombre_usuario!r} rol={self.rol!r}>"


class Nivel(Base):
    """Nivel de evolución (Rookie, Champion...). 'orden' sirve para ordenar el desplegable."""

    __tablename__ = "niveles"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(30), unique=True)
    orden: Mapped[int]

    # 1:N -> digimones de este nivel
    digimones: Mapped[list["Digimon"]] = relationship(back_populates="nivel")

    def __repr__(self) -> str:
        return f"<Nivel id={self.id} nombre={self.nombre!r} orden={self.orden}>"


class Digimon(Base):
    """Digimon del catálogo."""

    __tablename__ = "digimones"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True)
    imagen_url: Mapped[str | None] = mapped_column(String(500))
    tipo: Mapped[str | None] = mapped_column(String(50))
    nivel_id: Mapped[int] = mapped_column(ForeignKey("niveles.id"))
    creado_por_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    fecha_alta: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    # onupdate: SQLAlchemy la actualiza en cada UPDATE que haga el ORM
    fecha_modificacion: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # N:1 -> nivel y usuario creador
    nivel: Mapped["Nivel"] = relationship(back_populates="digimones")
    creado_por: Mapped["Usuario"] = relationship(back_populates="digimones_creados")
    # N:M -> equipos en los que está este digimon
    equipos: Mapped[list["Equipo"]] = relationship(
        secondary=equipo_digimon, back_populates="digimones"
    )

    def __repr__(self) -> str:
        return f"<Digimon id={self.id} nombre={self.nombre!r}>"


class Equipo(Base):
    """Equipo de un usuario. El nombre es único para cada usuario.

    El límite de 6 digimones por equipo NO está en la base de datos:
    se comprobará en la capa de servicios.
    """

    __tablename__ = "equipos"
    __table_args__ = (
        UniqueConstraint("usuario_id", "nombre", name="uq_equipos_usuario_nombre"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    fecha_alta: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # N:1 -> dueño del equipo
    usuario: Mapped["Usuario"] = relationship(back_populates="equipos")
    # N:M -> digimones del equipo
    digimones: Mapped[list["Digimon"]] = relationship(
        secondary=equipo_digimon, back_populates="equipos"
    )

    def __repr__(self) -> str:
        return f"<Equipo id={self.id} nombre={self.nombre!r}>"