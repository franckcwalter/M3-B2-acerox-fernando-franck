# M3-B2 — Squelette repo (pipeline + migration Acerox)

> **Repo template GitHub.** Le binôme désigné par la formatrice à 9h
> mercredi crée son repo perso depuis ce template (« Use this template »)
> et invite l'autre comme collaborateur.

---

## 🚀 Démarrage (5 commandes)

```bash
# 0. Clone votre repo binôme
git clone git@github.com:<owner>/M3-B2-acerox-<binome>.git
cd M3-B2-acerox-<binome>

# 1. Environnement virtuel
python -m venv .venv && source .venv/bin/activate

# 2. Dépendances
pip install -r requirements.txt

# 3. Init BDD (pipeline existante)
alembic upgrade head
python -m src.pipeline_existante

# 4. Vérification tests initiaux verts
pytest -v
```

Si ces 5 commandes marchent, votre poste est prêt. **La pipeline
existante doit tourner avant que vous y touchiez.**

> 📦 Les 2 sources `capteurs_iot.csv` et `erp_export.json` (issues de
> M3-B1) sont **versionnées dans ce template** — vous en avez besoin
> pour coder l'ingestion. La BDD produite (`data/acerox.db`) reste, elle,
> hors commit (`.gitignore`).

---

## 🏗️ Architecture de la pipeline

La pipeline existante charge le référentiel produits dans SQLite.
La nouvelle ingestion IoT charge le fichier `capteurs_iot.csv`, valide son contrat, convertit les types, supprime les doublons et écarte les mesures du capteur défaillant avant insertion.

```mermaid
flowchart LR
    subgraph SOURCES["Sources (CSV)"]
        direction TB
        IOT["capteurs_iot.csv<br/>~51 000 lignes"]
        PROD["produits.csv"]
    end

    subgraph INGEST["Ingestion IoT — src/ingest_iot.py"]
        direction TB
        LOAD["Chargement pandas"]
        COLS["Vérification des colonnes<br/>requises"]
        TYPES["Typage<br/>DateTime · Integer · Float"]
        REQUIRED["Contrôle des champs<br/>obligatoires non nuls"]
        DEDUP["Déduplication<br/>clé (timestamp, sensor_id)"]
        FILTER["Exclusion capteur défaillant<br/>SROU-L3-T01"]
        SKIP["Skip des clés déjà en base<br/>(idempotence)"]
        LOAD -->|DataFrame brut| COLS
        COLS -->|colonnes présentes| TYPES
        TYPES -->|types convertis| REQUIRED
        REQUIRED -->|données valides| DEDUP
        DEDUP -->|sans doublon| FILTER
        FILTER -->|mesures saines| SKIP
    end

    ORM["Modèles SQLAlchemy<br/>Produit · MesureIoT"]
    DB[("SQLite<br/>data/acerox.db")]
    MODEL["Prédicteur NC Acerox"]
    ALEMBIC["Migrations Alembic"]

    IOT -->|lecture CSV| LOAD
    PROD -->|pipeline existante| ORM
    SKIP -->|nouvelles mesures| ORM
    ORM -->|insertion| DB
    ALEMBIC -.->|versionne le schéma| DB
    DB -->|features conformes| MODEL
```

### Étapes de l’ingestion IoT

1. Le fichier `data/capteurs_iot.csv` est chargé dans un DataFrame pandas.
2. La présence des colonnes obligatoires est vérifiée avant toute écriture en base.
3. `timestamp`, `line_id`, `temperature_c`, `vibration_mms` et `debit_uh` sont convertis vers les types attendus.
4. Les doublons sont supprimés selon la clé métier `(timestamp, sensor_id)`.
5. Les mesures du capteur défaillant `SROU-L3-T01` sont écartées et comptabilisées dans les logs.
6. Les clés déjà présentes dans SQLite sont ignorées afin de garantir une ingestion idempotente.
7. Les nouvelles mesures sont insérées dans la table `mesures_iot` avec SQLAlchemy.
8. Alembic versionne le schéma et permet de créer ou retirer la nouvelle table de manière réversible.

---

## 🗄️ Migrations BDD (Alembic)

Le schéma est versionné par Alembic. La table `mesures_iot` est ajoutée par
la migration `caa488275612` (revises `0001`).

```bash
# Appliquer toutes les migrations jusqu'à la dernière
alembic upgrade head

# Voir la version courante de la BDD
alembic current

# Rollback : annuler la dernière migration
alembic downgrade -1

# Réappliquer après un rollback
alembic upgrade head
```

Le rollback (`downgrade -1`) supprime la table `mesures_iot` et ramène la BDD
à la révision `0001`. Il est réversible : `upgrade head` la recrée.

---

## 🧪 Tests

Les tests s'appuient sur une BDD SQLite éphémère par test (`tests/conftest.py`) :
ils n'accèdent jamais à la base de production `data/acerox.db`.

```bash
# Lancer toute la suite
pytest -v

# Un seul fichier
pytest tests/test_ingest.py -v

# Un seul test
pytest tests/test_ingest.py::test_ingestion_valide_et_idempotente -v
```

| Fichier | Ce qu'il vérifie |
|---|---|
| `tests/test_migration.py` | Après création du schéma, la table `mesures_iot` existe et sa contrainte d'unicité `(timestamp, sensor_id)` est bien présente en base. |
| `tests/test_ingest.py` | L'ingestion insère le bon nombre de lignes, ne crée aucun doublon si on la relance (idempotence), conserve une vibration manquante en `NULL`, et rejette par une exception un fichier malformé ou absent sans modifier la base. |
| `tests/test_pipeline_initial.py` | Test de non-régression fourni avec le squelette (à ne pas modifier) : s'il échoue, c'est que votre code a cassé la pipeline `produits` existante. |

---

## 📁 Structure du repo

```
M3-B2-acerox-<binome>/
├── data/
│   ├── produits.csv                  # référentiel initial (committé)
│   ├── capteurs_iot.csv              # fourni mercredi (gitignored)
│   ├── erp_export.json               # fourni mercredi (gitignored)
│   └── acerox.db                     # BDD locale (gitignored)
├── src/
│   ├── __init__.py
│   ├── db.py                         # engine + session SQLAlchemy
│   ├── models.py                     # Produit + TODO votre table
│   ├── pipeline_existante.py         # ne pas modifier
│   └── ingest_<source>.py            # à créer (votre code)
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── 0001_initial_schema.py    # table produits — fourni
│       # 0002_add_<table>.py         # votre migration à créer
├── tests/
│   ├── __init__.py
│   ├── conftest.py                   # fixtures BDD éphémère
│   ├── test_pipeline_initial.py      # DOIT rester vert
│   ├── test_ingest.py                # à créer
│   └── test_migration.py             # à créer
├── ressources/                       # 📚 5 mini-cours d'appui
│   ├── README.md
│   ├── 01_SQLAlchemy_ORM_essentiel.md
│   ├── 02_Alembic_migration_essentiel.md
│   ├── 03_Ingestion_idempotente_essentiel.md
│   ├── 04_Tests_pipeline_essentiel.md
│   ├── 05_Pair_coding_git_essentiel.md
│   └── liens_officiels.md
├── decisions.md                      # template binôme — vos choix tracés
├── alembic.ini
├── requirements.txt
├── .gitignore
└── README.md (ce fichier — à compléter avec schéma Mermaid + démarrage)
```

---

## ✅ Conventions de code

- Python 3.11+
- Type hints sur signatures publiques
- Pas de `print` (utiliser `logging` si besoin)
- `pathlib.Path` pour les chemins
- Tous les commits binôme : `Co-authored-by: <prénom> <email>`

---

## 🔭 Extension (optionnelle) — impact de ta prépa sur la métrique

> À l'échelle Oreus. **Optionnelle** : à faire si ton binôme a bouclé les
> tâches 1 à 6 et veut aller au bout de la chaîne « données → modèle ».
> Durée : ~45 min. Tu **ne réentraînes rien** — c'est le sujet de M6.

Jusqu'ici tu as préparé et versionné des données. **Et alors ?** Cette
extension le rend visible : on te fournit un modèle déjà entraîné et tu
montres que **sans ta prépa, il prédit mal**.

### Le principe

Le fichier `models/baseline_anomalie.joblib` est un modèle de détection
d'anomalie machine (température / vibration / débit → panne probable),
entraîné une fois pour toutes sur des données **propres**. Tu ne le
modifies pas.

`data/capteurs_test_brut.csv` est un jeu de test **labellisé** mais
volontairement sale : doublons rejoués, valeurs hors-plage (capteur
déréglé, unité oubliée), trous. C'est ce que crache une ingestion brute
avant préparation.

Tu vas comparer le **F1 du même modèle** sur ces données :
1. traitées **naïvement** (`fillna(0)`, rien d'autre) ;
2. passées dans **ta** fonction `nettoyer()`.

### Ta tâche

1. Les deux dépendances sont déjà dans le `requirements.txt`
   (`scikit-learn==1.8.0`, `joblib==1.5.3`) — réinstalle si besoin.
2. Ouvre `src/score.py` et implémente la fonction `nettoyer()` (typage,
   dédup, valeurs hors-plage, trous). **Réutilise la logique de ton
   pipeline BDD** — ce sont les mêmes gestes.
3. Lance :
   ```bash
   python -m src.score
   ```
4. Tu dois voir le F1 **remonter** entre brut et nettoyé. Note le gain
   dans une ligne du README de ton repo :
   > *« Ma prépa a fait passer le F1 de X à Y (+Z). »*

### Ce que tu dois en retenir

- Un modèle n'est bon que si on le **nourrit** avec des données au bon
  format et dans les bonnes plages. **Garbage in, garbage out** vaut
  aussi à l'inférence, pas seulement à l'entraînement.
- La prépa de données (ce module) n'est pas de la plomberie gratuite :
  elle a un **impact chiffrable** sur la performance métier.
- En M6, on ira plus loin : on **réentraînera** vraiment le modèle sur des
  données fraîches. Ici tu as juste montré le maillon d'avant.
