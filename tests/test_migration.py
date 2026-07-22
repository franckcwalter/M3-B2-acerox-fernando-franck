"""Tests de migration — la table `mesures_iot` existe après création du schéma.

Les fixtures créent le schéma via `Base.metadata.create_all` (cf. `conftest.py`),
ce qui reflète l'état attendu après `alembic upgrade head`.
"""
from __future__ import annotations

from sqlalchemy import inspect


def test_mesures_iot_table_exists(tmp_engine):
    """La table `mesures_iot` est présente après création du schéma."""
    tables = inspect(tmp_engine).get_table_names()
    assert "mesures_iot" in tables
    assert "produits" in tables  # la pipeline existante ne doit pas régresser


def test_mesures_iot_unique_constraint(tmp_engine):
    """La contrainte d'unicité (timestamp, sensor_id) est bien en base."""
    unique_constraints = inspect(tmp_engine).get_unique_constraints("mesures_iot")
    colonnes_uniques = [
        set(constraint["column_names"]) for constraint in unique_constraints
    ]
    assert {"timestamp", "sensor_id"} in colonnes_uniques