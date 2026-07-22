"""Extension M3-B2 (Dev-id) — impact de ta prépa sur la métrique modèle.

Tu NE réentraînes PAS de modèle ici. On te fournit un modèle figé
(`models/baseline_anomalie.joblib`) entraîné sur des données capteurs
propres. Ton job : montrer que **la qualité de la donnée d'entrée
conditionne la qualité de l'inférence**.

Le même modèle est évalué deux fois sur le MÊME jeu de test :
  1. `data/capteurs_test_brut.csv` traité naïvement (fillna(0), rien d'autre)
  2. le même jeu passé dans TA fonction `nettoyer()` (miroir de ton pipeline
     BDD : dédup, typage, valeurs hors-plage, trous)

Objectif : F1(propre) > F1(brut). Tu documentes le gain dans le README.

Lancement :
    python -m src.score
"""
from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import f1_score

FEATURES = ["temperature_c", "vibration_mms", "debit_uh"]
LABEL = "anomalie"

# Plages physiques plausibles des capteurs (fonderie Acerox).
# Au-delà = capteur déréglé / mauvaise unité → à traiter dans nettoyer().
PLAGES = {
    "temperature_c": (55.0, 95.0),
    "vibration_mms": (0.5, 8.0),
    "debit_uh": (80.0, 130.0),
}

ROOT = Path(__file__).resolve().parent.parent
MODELE = ROOT / "models" / "baseline_anomalie.joblib"
TEST_BRUT = ROOT / "data" / "capteurs_test_brut.csv"


def preparer_naif(df: pd.DataFrame) -> pd.DataFrame:
    """Traitement paresseux : on bouche les trous à 0 et on ne touche à rien.

    C'est ce que fait un pipeline non préparé. Sert de point de comparaison —
    NE PAS modifier.
    """
    out = df.copy()
    for col in FEATURES:
        out[col] = pd.to_numeric(out[col], errors="coerce").fillna(0)
    return out


def nettoyer(df: pd.DataFrame) -> pd.DataFrame:
    """TODO — nettoie le jeu capteurs comme le fait ton pipeline BDD.

    Applique au minimum les gestes que ta pipeline d'ingestion réalise déjà :
      1. Typer les colonnes numériques (`pd.to_numeric`).
      2. Supprimer les doublons (lignes rejouées par l'ingestion).
      3. Ramener les valeurs hors-plage dans le domaine physique plausible
         (cf. PLAGES) — au choix : clipping (`Series.clip`) ou suppression.
      4. Gérer les trous (NaN) autrement que par 0 : médiane par colonne, p.ex.

    Contrainte : renvoyer un DataFrame contenant toujours les colonnes
    FEATURES + LABEL. Ne modifie PAS la colonne `anomalie` (vérité terrain).

    Astuce : ces gestes sont exactement ceux de ton pipeline M3-B2. Réutilise
    la même logique — c'est le but de l'exercice.
    """
    # TODO binôme : implémenter le nettoyage. Tant que rien n'est écrit, on
    # renvoie le traitement naïf → F1(propre) == F1(brut), gain nul.
    # >>> remplace cette ligne par ton nettoyage <<<
    return preparer_naif(df)


def _evaluer(df: pd.DataFrame, model) -> float:
    """Renvoie le F1 du modèle sur un DataFrame (features + label)."""
    df = df.dropna(subset=FEATURES)
    return f1_score(df[LABEL], model.predict(df[FEATURES]))


def main() -> None:
    if not MODELE.exists():
        raise SystemExit(f"Modèle introuvable : {MODELE} (fourni dans le repo).")
    model = joblib.load(MODELE)
    brut = pd.read_csv(TEST_BRUT)

    f1_brut = _evaluer(preparer_naif(brut), model)
    f1_propre = _evaluer(nettoyer(brut), model)

    print("=" * 52)
    print("  Impact de la prépa sur la métrique (F1 anomalie)")
    print("=" * 52)
    print(f"  F1 données BRUTES (fillna 0)   : {f1_brut:.3f}")
    print(f"  F1 données NETTOYÉES (nettoyer): {f1_propre:.3f}")
    delta = f1_propre - f1_brut
    print(f"  Gain apporté par ta prépa      : {delta:+.3f}")
    print("=" * 52)
    if delta < 0.01:
        print("  ⚠️  Aucun gain — as-tu implémenté nettoyer() ?")
    else:
        print("  ✅  Ta prépa améliore l'inférence du MÊME modèle.")


if __name__ == "__main__":
    main()