# Decisions — Binôme Fernando × Franck (M3-B2 Acerox)

> Document à compléter à 2 pendant la phase sync (15 min avant de coder).
> Servira de référence pendant la phase async + RDV vendredi.

## 1. Source choisie pour l'ingestion

> Quelle source intégrez-vous en M3-B2 ? Argumentez en 3 lignes max.

**Choix** : ☐ `capteurs_iot.csv` (CSV ~51k lignes)

**Argument** :
- on a vu dans la phase de recherche que ce sont les données les plus importantes 
- pas besoin des données de l'ERP pour le moment, peut-être dans un second temps

## 2. Modèle de stockage choisi

> Item du brief : *choix du modèle de stockage* (cf. grille « Stockage &
> échelle » → `grille_decision_stockage.md`). Vous ingérez dans une **base
> SQLite** plutôt que de garder un simple fichier : pourquoi ? Situez-vous vs
> **CSV** (échange avec un humain) et **Parquet** (donnée qui circule entre
> traitements). 3 lignes max.

**Choix** : ☒ BDD relationnelle (SQLite)

**Argument** :
- Pourquoi une base plutôt qu'un simple fichier (CSV / Parquet) : parce qu'on a des données structurées qu'on veut interroger la base de données et réingérer sans doublon,  il nous faut requêtes + contraintes d'intégrité (unicité, typage).
- Pourquoi SQLite suffit ici (et pas PostgreSQL tout de suite) : volume < 1 Go qui tient en RAM, aucun besoin réseau ni intégrité concurrente 
- Quand on aurait choisi autre chose (document/NoSQL, fichier append-only) : 
  - si les mesures n'étaient qu'un flux d'événements jamais réécrit (append-only) → Parquet/time-series ;
  - si le schéma était fortement imbriqué et variable (JSON) → document/NoSQL.

## 3. Stratégie de gestion des doublons

> Comment gérez-vous les doublons à l'ingestion ? `INSERT OR IGNORE` SQL,
> upsert applicatif, dédup pandas avant insertion ?

**Choix** : dédup pandas (`drop_duplicates` sur horodatage + capteur) avant insertion, puis skip applicatif des clés déjà en base, avec un `UniqueConstraint` en filet de sécurité.

**Argument** : La dédup pandas écarte les doublons internes au fichier et le skip applicatif (comme `pipeline_existante.py`) garantit l'idempotence à chaque relance (relancer l'ingestion produit le même résultat, sans créer de doublon). On évite `INSERT OR IGNORE`, spécifique à SQLite, pour rester portable vers PostgreSQL.

## 4. Stratégie RGPD (si vous prenez ERP) -> on a pris IOT 

> Si vous prenez ERP : que faites-vous de `ouvrier_id` ?

- ☐ Suppression pure
- ☐ Hash salé (avec quel sel ?)
- ☐ Conservation pseudonymisée (justifier)

**Argument** : ...

## 5. Stratégie de tests

> Quels 3 tests minimum allez-vous écrire ?

1. Migration appliquée → la table existe : sur BDD éphémère (fixture `tmp_engine`), vérifier que la table des mesures est présente via l'inspecteur SQLAlchemy.
2. Ingestion d'un fichier valide → N lignes insérées sans doublon : ingérer un fichier connu, vérifier le nombre de lignes, puis relancer et confirmer que le total ne bouge pas (idempotence).
3. Ingestion fichier malformé → exception claire, BDD inchangée : ingérer un fichier invalide, vérifier qu'une exception est levée et que la table reste vide (transaction annulée).

## 6. Convention binôme

- Driver / Navigator switch toutes les **30 min** : oui
- Tous les commits significatifs ont `Co-authored-by:` : ☒ oui — `Co-authored-by: Fernando <forozco@dev-id.fr>`
- Branche perso ou main partagée : main partagé 

## 7. Conformité au contrat de données

> Confrontez votre livraison à `ressources/contrat_donnees_modele.md`. Pour
> chaque clause de qualité **honorée** : laquelle, comment, et **où** dans le
> code. (Documenté ici — c'est ce que vous montrez au RDV vendredi.)

| Clause du contrat | Honorée ? | Comment / où dans le code |
|---|---|---|
| Unicité respectée (ingestion idempotente) | À valider | `src/models.py` : `UniqueConstraint` sur `timestamp` + `sensor_id`. `src/ingest_iot.py` : `drop_duplicates()` puis filtrage des clés déjà présentes. `tests/test_ingest.py` : deuxième ingestion = zéro insertion. |
| Manquants traités explicitement | À valider | `src/ingest_iot.py` : validation stricte des champs obligatoires ; `vibration_mms` manquante conservée en `NULL` ; erreur explicite avant insertion pour les champs obligatoires invalides. |
| Capteur défaillant Roubaix L3 : repéré + décision tracée (écarter / marquer / aval) *(option A)* | À valider | `src/ingest_iot.py` : exclusion du capteur `SROU-L3-T01` pendant la normalisation + journalisation du nombre de mesures écartées. |
| `ouvrier_id` hashé ou retiré, jamais en clair *(option B)* | s.o. | Source ERP non intégrée : aucun champ `ouvrier_id` n'est lu ni stocké. |
| Types conformes (DateTime, numériques typés) | À valider | `src/ingest_iot.py` : conversion via `pd.to_datetime()` et `pd.to_numeric()`. `src/models.py` : colonnes `DateTime`, `Integer`, `Float`, `String`. |
| Table créée par une migration réversible | À valider | `alembic/versions/0002_add_mesures_iot.py` : création dans `upgrade()`, suppression dans `downgrade()`. Vérification dans `tests/test_migration.py`. |
| BDD inchangée en cas d'erreur | À valider | Validation avant insertion + `session.rollback()` en cas d'exception. Vérification dans `tests/test_ingest.py`. |

---

*Décisions tracées par le binôme Franck × Fernando — 2026-07-22.*
