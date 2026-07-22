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

## 📚 Mini-cours d'appui

Cf. [`./ressources/`](./ressources/) — 5 mini-cours, lecture juste-à-temps.

| Tâche | Mini-cours |
|---|---|
| Modèles SQLAlchemy | [`01_SQLAlchemy_ORM_essentiel.md`](./ressources/01_SQLAlchemy_ORM_essentiel.md) |
| Migration Alembic | [`02_Alembic_migration_essentiel.md`](./ressources/02_Alembic_migration_essentiel.md) |
| Ingestion idempotente | [`03_Ingestion_idempotente_essentiel.md`](./ressources/03_Ingestion_idempotente_essentiel.md) |
| Tests pipeline | [`04_Tests_pipeline_essentiel.md`](./ressources/04_Tests_pipeline_essentiel.md) |
| Pair-coding Git binôme | [`05_Pair_coding_git_essentiel.md`](./ressources/05_Pair_coding_git_essentiel.md) |

### 📄 Documents fournis par Acerox (lecture seule, avant de coder)

| Document | Rôle |
|---|---|
| [`fiche_modele_acerox.md`](./ressources/fiche_modele_acerox.md) | À *qui* vous livrez : le modèle de prédiction NC déjà en production |
| [`contrat_donnees_modele.md`](./ressources/contrat_donnees_modele.md) | La **table cible** + clauses de qualité que votre pipeline doit honorer |

---

## 🧭 Démarche attendue

### Mercredi sync (2 h)

1. **Setup binôme + appropriation squelette** (30 min)
2. **Choix de la source** dans `decisions.md` — *et pourquoi pas l'autre* ;
   réflexe stockage appuyé sur la **grille « Stockage & échelle »**
   (cf. [`ressources/liens_officiels.md`](./ressources/liens_officiels.md)) (15 min)
3. **Normalisation + ingestion** premier jet (45 min)
4. **Tour de table** 11h30 — démo + discussion versionning (30 min)

### Async jeudi/vendredi matin (3 h binôme)

5. **Migration Alembic** (1 h)
6. **Tests pytest** (45 min)
7. **README + Mermaid + tag v0.1.0-pipeline-m3** (1 h)
8. **Finition + RDV vendredi** (15 min)

→ Compétences visées : **C1 — imiter** renforcé + **C3 — transposer** (palier final).

---

## ✅ Conventions de code

- Python 3.11+
- Type hints sur signatures publiques
- Pas de `print` (utiliser `logging` si besoin)
- `pathlib.Path` pour les chemins
- Tous les commits binôme : `Co-authored-by: <prénom> <email>`

---

## 🆘 Bloqué·e·s ?

1. Relisez le mini-cours de votre tâche actuelle.
2. **Si Alembic bug** : `alembic upgrade head` doit toujours marcher. Si
   non, supprime `data/acerox.db` et relance — la BDD se reconstruit.
3. **Si pytest casse** : commencez par vérifier que `test_pipeline_initial.py`
   reste vert. Si oui, votre régression est localisée — relisez vos diff.
4. Demandez sur Discord (`fil-M3-B2`). 30 min sur un bloquant = MP voix.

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
