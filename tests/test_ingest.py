"""Tests de l'ingestion IoT — idempotence, nullable, rejet des fichiers KO.

Chaque test s'appuie sur la BDD éphémère (`tmp_session`) et une mini-fixture
CSV écrite dans `tmp_path` : aucun test n'attaque `data/acerox.db`.
"""
from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy import func, select

from src.ingest_iot import IoTDataError, ingest_iot
from src.models import MesureIoT


EN_TETE = "timestamp,site,line_id,sensor_id,temperature_c,vibration_mms,debit_uh"

# 4 lignes : A et B partagent la clé (timestamp, sensor_id) → 1 doublon ;
# C a une vibration manquante (nullable) ; D est le capteur défaillant écarté.
LIGNES_VALIDES = [
    "2026-01-01T00:00:00,Lyon,1,SLYO-L1-T01,75.0,5.0,100.0",
    "2026-01-01T00:00:00,Lyon,1,SLYO-L1-T01,75.0,5.0,100.0",
    "2026-01-01T01:00:00,Lyon,1,SLYO-L1-T01,76.0,,101.0",
    "2026-01-01T02:00:00,Roubaix,3,SROU-L3-T01,150.0,12.0,90.0",
]


def _ecrire_csv(dossier: Path, lignes: list[str], nom: str = "iot.csv") -> Path:
    chemin = dossier / nom
    chemin.write_text("\n".join([EN_TETE, *lignes]) + "\n", encoding="utf-8")
    return chemin


def _compter_mesures(session) -> int:
    return session.execute(select(func.count()).select_from(MesureIoT)).scalar_one()


def test_ingestion_valide_et_idempotente(tmp_session, tmp_path):
    """N lignes au 1er run (dédup + capteur écarté), 0 au 2e run."""
    csv_path = _ecrire_csv(tmp_path, LIGNES_VALIDES)

    # A/B dédupliqués → 1, C → 1, D (capteur défaillant) écarté → 2 insertions.
    assert ingest_iot(csv_path=csv_path, session=tmp_session) == 2
    assert _compter_mesures(tmp_session) == 2

    # Relance : rien de neuf → idempotence.
    assert ingest_iot(csv_path=csv_path, session=tmp_session) == 0
    assert _compter_mesures(tmp_session) == 2


def test_vibration_manquante_conservee_en_null(tmp_session, tmp_path):
    """Une vibration absente est acceptée et stockée en NULL."""
    csv_path = _ecrire_csv(tmp_path, LIGNES_VALIDES)
    ingest_iot(csv_path=csv_path, session=tmp_session)

    mesure = tmp_session.execute(
        select(MesureIoT).where(MesureIoT.temperature_c == 76.0)
    ).scalar_one()
    assert mesure.vibration_mms is None


def test_champ_obligatoire_manquant_leve_erreur(tmp_session, tmp_path):
    """Une température manquante lève une erreur claire, BDD inchangée."""
    lignes = ["2026-01-01T00:00:00,Lyon,1,SLYO-L1-T01,,5.0,100.0"]
    csv_path = _ecrire_csv(tmp_path, lignes)

    with pytest.raises(IoTDataError):
        ingest_iot(csv_path=csv_path, session=tmp_session)
    assert _compter_mesures(tmp_session) == 0


def test_colonne_absente_leve_erreur(tmp_session, tmp_path):
    """Un fichier sans colonne obligatoire est rejeté, BDD inchangée."""
    en_tete_ko = "timestamp,site,line_id,sensor_id,temperature_c,debit_uh"
    csv_path = tmp_path / "iot_ko.csv"
    csv_path.write_text(
        en_tete_ko + "\n2026-01-01T00:00:00,Lyon,1,SLYO-L1-T01,75.0,100.0\n",
        encoding="utf-8",
    )

    with pytest.raises(IoTDataError):
        ingest_iot(csv_path=csv_path, session=tmp_session)
    assert _compter_mesures(tmp_session) == 0


def test_fichier_inexistant_leve_erreur(tmp_session, tmp_path):
    """Un fichier source absent lève FileNotFoundError, BDD inchangée."""
    with pytest.raises(FileNotFoundError):
        ingest_iot(csv_path=tmp_path / "absent.csv", session=tmp_session)
    assert _compter_mesures(tmp_session) == 0