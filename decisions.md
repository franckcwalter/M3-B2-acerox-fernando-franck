# Decisions — Binôme `<prénom1>` × `<prénom2>` (M3-B2 Acerox)

> Document à compléter à 2 pendant la phase sync (15 min avant de coder).
> Servira de référence pendant la phase async + RDV vendredi.

## 1. Source choisie pour l'ingestion

> Quelle source intégrez-vous en M3-B2 ? Argumentez en 3 lignes max.

**Choix** : ☐ `capteurs_iot.csv` (CSV ~51k lignes) ☐ `erp_export.json` (JSON ~2k ordres)

**Argument** :
- ...
- ...
- ...

## 2. Modèle de stockage choisi

> Item du brief : *choix du modèle de stockage* (cf. grille « Stockage &
> échelle » → `grille_decision_stockage.md`). Vous ingérez dans une **base
> SQLite** plutôt que de garder un simple fichier : pourquoi ? Situez-vous vs
> **CSV** (échange avec un humain) et **Parquet** (donnée qui circule entre
> traitements). 3 lignes max.

**Choix** : ☐ BDD relationnelle (SQLite) ☐ autre : ...

**Argument** :
- Pourquoi une base plutôt qu'un simple fichier (CSV / Parquet) : ...
- Pourquoi SQLite suffit ici (et pas PostgreSQL tout de suite) : ...
- Quand on aurait choisi autre chose (document/NoSQL, fichier append-only) : ...

## 3. Stratégie de gestion des doublons

> Comment gérez-vous les doublons à l'ingestion ? `INSERT OR IGNORE` SQL,
> upsert applicatif, dédup pandas avant insertion ?

**Choix** : ...

**Argument** : ...

## 4. Stratégie RGPD (si vous prenez ERP)

> Si vous prenez ERP : que faites-vous de `ouvrier_id` ?

- ☐ Suppression pure
- ☐ Hash salé (avec quel sel ?)
- ☐ Conservation pseudonymisée (justifier)

**Argument** : ...

## 5. Stratégie de tests

> Quels 3 tests minimum allez-vous écrire ?

1. Migration appliquée → la table existe : ...
2. Ingestion d'un fichier valide → N lignes insérées sans doublon : ...
3. Ingestion fichier malformé → exception claire, BDD inchangée : ...

## 6. Convention binôme

- Driver / Navigator switch toutes les **30 min** : ☐ oui ☐ adapté à...
- Tous les commits significatifs ont `Co-authored-by:` : ☐ oui ☐ ...
- Branche perso ou main partagée : ...

## 7. Conformité au contrat de données

> Confrontez votre livraison à `ressources/contrat_donnees_modele.md`. Pour
> chaque clause de qualité **honorée** : laquelle, comment, et **où** dans le
> code. (Documenté ici — c'est ce que vous montrez au RDV vendredi.)

| Clause du contrat | Honorée ? | Comment / où dans le code |
|---|---|---|
| Unicité respectée (ingestion idempotente) | ☐ | ... |
| Manquants traités explicitement | ☐ | ... |
| Capteur défaillant Roubaix L3 : repéré + décision tracée (écarter / marquer / aval) *(option A)* | ☐ / s.o. | ... |
| `ouvrier_id` hashé ou retiré, jamais en clair *(option B)* | ☐ / s.o. | ... |
| Types conformes (DateTime, numériques typés) | ☐ | ... |

---

*Décisions tracées par le binôme `<prénom1>` × `<prénom2>` — `<date>`.*
