"""Ingestion idempotente des mesures IoT Acerox.

Usage:
    python -m src.ingest_iot
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.db import get_session
from src.models import MesureIoT


LOGGER = logging.getLogger(__name__)

IOT_CSV: Path = (
    Path(__file__).parent.parent / "data" / "capteurs_iot.csv"
)

REQUIRED_COLUMNS: tuple[str, ...] = (
    "timestamp",
    "site",
    "line_id",
    "sensor_id",
    "temperature_c",
    "vibration_mms",
    "debit_uh",
)

REQUIRED_NON_NULL_COLUMNS: tuple[str, ...] = (
    "timestamp",
    "site",
    "line_id",
    "sensor_id",
    "temperature_c",
    "debit_uh",
)

NUMERIC_COLUMNS: tuple[str, ...] = (
    "line_id",
    "temperature_c",
    "vibration_mms",
    "debit_uh",
)

UNIQUE_COLUMNS: tuple[str, str] = (
    "timestamp",
    "sensor_id",
)

DEFECTIVE_SENSOR_ID = "SROU-L3-T01"


class IoTDataError(ValueError):
    """Erreur levée lorsque le fichier IoT ne respecte pas le contrat."""


def load_iot_csv(csv_path: Path) -> pd.DataFrame:
    """Charge le CSV IoT et vérifie la présence des colonnes requises."""
    if not csv_path.is_file():
        raise FileNotFoundError(
            f"Fichier IoT introuvable : {csv_path}"
        )

    try:
        dataframe = pd.read_csv(csv_path)
    except (OSError, UnicodeDecodeError, pd.errors.ParserError) as exc:
        raise IoTDataError(
            f"Impossible de lire le fichier IoT : {csv_path}"
        ) from exc

    missing_columns = sorted(
        set(REQUIRED_COLUMNS) - set(dataframe.columns)
    )

    if missing_columns:
        raise IoTDataError(
            "Colonnes obligatoires absentes : "
            + ", ".join(missing_columns)
        )

    return dataframe.loc[:, REQUIRED_COLUMNS].copy()


def normalize_iot_data(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Nettoie, type et déduplique les mesures IoT."""
    normalized = dataframe.copy()

    # Nettoyage minimal des chaînes.
    for column in ("site", "sensor_id"):
        normalized[column] = (
            normalized[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    # Conversion du timestamp en vrai type datetime.
    normalized["timestamp"] = pd.to_datetime(
        normalized["timestamp"],
        errors="coerce",
    )

    # Conversion explicite des colonnes numériques.
    for column in NUMERIC_COLUMNS:
        normalized[column] = pd.to_numeric(
            normalized[column],
            errors="coerce",
        )

    # Les champs obligatoires ne peuvent pas être manquants.
    missing_counts = (
        normalized.loc[:, REQUIRED_NON_NULL_COLUMNS]
        .isna()
        .sum()
    )
    missing_counts = missing_counts[missing_counts > 0]

    if not missing_counts.empty:
        details = ", ".join(
            f"{column}={count}"
            for column, count in missing_counts.items()
        )
        raise IoTDataError(
            f"Valeurs obligatoires manquantes ou invalides : {details}"
        )

    # line_id doit être un entier.
    invalid_line_ids = normalized["line_id"].mod(1).ne(0)

    if invalid_line_ids.any():
        invalid_rows = normalized.index[
            invalid_line_ids
        ].tolist()[:5]

        raise IoTDataError(
            "La colonne 'line_id' doit contenir des entiers. "
            f"Lignes invalides : {invalid_rows}"
        )

    normalized["line_id"] = normalized["line_id"].astype("int64")

    # Déduplication native du fichier source.
    rows_before_deduplication = len(normalized)

    normalized = normalized.drop_duplicates(
        subset=list(UNIQUE_COLUMNS),
        keep="first",
    )

    removed_duplicates = (
        rows_before_deduplication - len(normalized)
    )

    LOGGER.info(
        "%d doublon(s) supprimé(s) du fichier source.",
        removed_duplicates,
    )

    # Décision documentée : exclusion du capteur défaillant Roubaix L3.
    defective_mask = (
        normalized["sensor_id"] == DEFECTIVE_SENSOR_ID
    )
    removed_defective_rows = int(defective_mask.sum())

    normalized = normalized.loc[~defective_mask].copy()

    LOGGER.warning(
        "%d mesure(s) du capteur défaillant %s écartée(s).",
        removed_defective_rows,
        DEFECTIVE_SENSOR_ID,
    )

    return normalized.reset_index(drop=True)


def ingest_iot(
    csv_path: Path = IOT_CSV,
    session: Session | None = None,
) -> int:
    """Insère uniquement les nouvelles mesures IoT.

    Retourne le nombre de lignes réellement insérées.
    """
    dataframe = load_iot_csv(csv_path)
    normalized = normalize_iot_data(dataframe)

    owns_session = session is None
    database_session = session or get_session()

    try:
        existing_keys = {
            (timestamp, sensor_id)
            for timestamp, sensor_id in database_session.execute(
                select(
                    MesureIoT.timestamp,
                    MesureIoT.sensor_id,
                )
            ).all()
        }

        measurements: list[MesureIoT] = []

        for row in normalized.itertuples(index=False):
            timestamp = row.timestamp.to_pydatetime()
            sensor_id = str(row.sensor_id)
            unique_key = (timestamp, sensor_id)

            if unique_key in existing_keys:
                continue

            vibration_mms = (
                None
                if pd.isna(row.vibration_mms)
                else float(row.vibration_mms)
            )

            measurements.append(
                MesureIoT(
                    timestamp=timestamp,
                    site=str(row.site),
                    line_id=int(row.line_id),
                    sensor_id=sensor_id,
                    temperature_c=float(row.temperature_c),
                    vibration_mms=vibration_mms,
                    debit_uh=float(row.debit_uh),
                )
            )

            # Évite également les doublons au sein du même traitement.
            existing_keys.add(unique_key)

        database_session.add_all(measurements)
        database_session.commit()

        return len(measurements)

    except Exception:
        database_session.rollback()
        raise

    finally:
        if owns_session:
            database_session.close()


def main() -> None:
    """Lance l'ingestion avec le CSV et la BDD par défaut."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s — %(message)s",
    )

    inserted = ingest_iot()

    LOGGER.info(
        "Ingestion IoT terminée : %d mesure(s) insérée(s).",
        inserted,
    )


if __name__ == "__main__":
    main()
