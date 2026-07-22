"""Modèles SQLAlchemy — schéma BDD Acerox.

Le schéma contient :
- la table existante `produits` ;
- la nouvelle table `mesures_iot`.
"""

from __future__ import annotations

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import declarative_base


Base = declarative_base()


class Produit(Base):
    """Référentiel produits Acerox — table existante."""

    __tablename__ = "produits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    produit_ref = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
    )
    nom = Column(String(100), nullable=False)
    categorie = Column(String(20), nullable=False)
    unite = Column(String(10), nullable=False, default="kg")

    def __repr__(self) -> str:
        return f"Produit(ref={self.produit_ref!r}, nom={self.nom!r})"


class MesureIoT(Base):
    """Mesure industrielle provenant d'un capteur IoT."""

    __tablename__ = "mesures_iot"

    __table_args__ = (
        UniqueConstraint(
            "timestamp",
            "sensor_id",
            name="uq_mesures_iot_timestamp_sensor_id",
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)

    timestamp = Column(
        DateTime,
        nullable=False,
        index=True,
    )

    site = Column(
        String(50),
        nullable=False,
    )

    line_id = Column(
        Integer,
        nullable=False,
    )

    sensor_id = Column(
        String(50),
        nullable=False,
    )

    temperature_c = Column(
        Float,
        nullable=False,
    )

    vibration_mms = Column(
        Float,
        nullable=True,
    )

    debit_uh = Column(
        Float,
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            "MesureIoT("
            f"sensor_id={self.sensor_id!r}, "
            f"timestamp={self.timestamp!r}"
            ")"
        )