# OpenAudit-HNS - Mission Control

## Rapport binôme - H&S AI Talent Challenge

Titre : Détecter et classer les dérives énergétiques pour prioriser les audits terrain  
Contexte : Dislog / DMD - Mission Control (données synthétiques, cible simulée)  
Dépôt : github.com/achrafS133/openaudit-hns- (Licence MIT)  
Date du document : 28 novembre 2026 (H&S AI Talent Challenge · LA BASE, Casablanca)

---

## Résumé

Un responsable industriel ne peut pas auditer chaque shift : les fichiers officiels comportent **1800** shifts d’entraînement et **600** shifts d’évaluation, tous **synthétiques** ; la colonne `target` est **simulée** sur l’entraînement et **absente** de l’évaluation. OpenAudit-HNS entraîne une **régression logistique calibrée** (validation temporelle en **5 plis**), produit un classement par score de probabilité, et livre **`submission.csv`** (600 identifiants, score, rang, prédiction au seuil **0,5**). L’application Streamlit (**port 8501**) et l’agent conversationnel (**port 8502**) **lisent** ce fichier : ils ne recalculent pas le classement en production. Un **humain** décide en terrain ; le score ne stoppe pas une ligne.

Sur les métriques de rang (moyenne sur plis, voir `reports/cv_metrics.csv`), le modèle retenu `logistique_calibree` atteint **precision@10 = 0,98** (écart-type 0,0298) et **lift@10 = 2,1639**, contre **precision@10 = 0,4667** pour une baseline `dummy`. Ici **@10** désigne le **top 10 %** de chaque fenêtre de test, et non 10 lignes.

**Mots-clés :** audit énergétique, classement, régression logistique, calibration, TimeSeriesSplit, explainability, human-in-the-loop, Streamlit, agent outillé.

## Abstract

Industrial teams cannot audit every shift. OpenAudit-HNS fits a **calibrated logistic** model on 1800 synthetic training rows, ranks 600 evaluation shifts, and ships **`submission.csv`**. Metrics are **day-blocked cross-validation** only; the evaluation file has **no target** and is never used for tuning. At the top 10% of each fold, mean **precision@10 is 0.98** (retained model) vs **0.47** (dummy prior). Streamlit Mission Control surfaces ranks, capacity curves, and frozen explanations; a tool-using agent phrases grounded answers. **Human decision** is mandatory.

**Keywords:** energy drift, audit priority, calibrated logistic, rank metrics, HITL.

---

## Table des matières

1. [Contexte et problématique](#1-contexte-et-problématique)
2. [Données et signaux](#2-données-et-signaux)
3. [Méthodologie et choix de modélisation](#3-méthodologie-et-choix-de-modélisation)
4. [Pipeline, architecture et livrables](#4-pipeline-architecture-et-livrables)
5. [Résultats et lecture métier](#5-résultats-et-lecture-métier)
6. [Interfaces Mission Control](#6-interfaces-mission-control)
7. [Processus terrain, agent et playbook](#7-processus-terrain-agent-et-playbook)
8. [Robustesse, limites et honnêteté](#8-robustesse-limites-et-honnêteté)
9. [Perspectives et pilote proposé](#9-perspectives-et-pilote-proposé)
10. [Conclusion](#10-conclusion)
11. [Annexes](#11-annexes)

---

## 1. Contexte et problématique

### 1.1 Situation opérationnelle

La surconsommation énergétique est souvent visible **tard** (facture, bilan mensuel), alors que l’action utile se joue **shift par shift**. Le binôme pose une question simple : **quels shifts auditer en premier** quand la capacité terrain est limitée ?

Le challenge **Dislog / DMD Mission Control** fournit des relevés journaliers par shift (trois signaux de consommation et une ligne) et attend un **classement** audit, pas un arrêt automatique de production.

### 1.2 Lecture Build & Run (H&S Group)

Dans la lecture du dépôt, OpenAudit-HNS s’inscrit dans une logique **construire puis exploiter** : le modèle classe les dérives pour concentrer le temps d’audit sur les scores les plus élevés. Référence narrative (sans reprise de chiffres) : [article Challenge.ma - H&S Group](https://www.challenge.ma/hs-group-anatomie-dune-machine-a-acquisitions-320559/).

### 1.3 Rôles du binôme

| Rôle | Contribution |
| --- | --- |
| ER-RAHOUTI Achraf | Pipeline données, modèle, validation temporelle, agent LLM outillé, UI Streamlit, tests |
| SOUBAI Zakaria | Définition des dérives et priorités, cas d’usage lundi matin, validation du playbook terrain, page gains MAD |

Objectif commun : **là où le ML rencontre le terrain** - le modèle dit **où regarder** ; le process dit **quoi faire**.

---

## 2. Données et signaux

### 2.1 Fichiers officiels

| Fichier | Lignes | Période (dates) | `target` |
| --- | ---: | --- | --- |
| `data/raw/energy_shifts_train.csv` | 1800 | 2026-09-01 → 2026-10-30 | oui / non (811 oui, 989 non) |
| `data/raw/energy_shifts_evaluation.csv` | 600 | 2026-10-31 → 2026-11-19 | **colonne absente** |
| `submission.csv` | 600 | aligné sur l’évaluation | score, rang, prédiction |

Empreintes SHA-256 documentées : voir [DATA_CARD.md](../cards/DATA_CARD.md). Chevauchement d’identifiants train/éval : **0**.

### 2.2 Variables explicatives

| Colonne | Signification (playbook, à valider terrain) |
| --- | --- |
| `consumption_gap_pct` | Écart de consommation vs référence ligne (%) |
| `idle_time_pct` | Part du shift à l’arrêt / veille (%) |
| `load_variability_pct` | Variabilité de charge pendant le shift (%) |
| `segment` | Ligne (`ligne_A`, `ligne_B`, `ligne_C`) |

Les définitions opérationnelles détaillées sont dans [AUDIT_PLAYBOOK.md](../product/AUDIT_PLAYBOOK.md) (validé par SOUBAI Zakaria) - **heuristiques humaines, pas sortie du modèle**.

### 2.3 Nature synthétique

Le notebook et le README précisent : données **fictives**, cible **simulée**. Aucune métrique de ce rapport ne constitue une preuve sur une usine réelle tant qu’un pilote compteur n’a pas été mené.

---

## 3. Méthodologie et choix de modélisation

### 3.1 Protocole de validation

- **TimeSeriesSplit**, **5 plis**, blocage par **jour calendaire** (pas de fuite temporelle entre train et test d’un même jour).
- Comparaison de trois estimateurs : `dummy` (prior), `logistique_calibree`, `hist_gradient_boosting`.
- Rétention : conserver la logistique calibrée si le **PR-AUC** moyen reste à **≤ 0,01** du meilleur (`PR_AUC_TOLERANCE`).
- **Calibration** : `CalibratedClassifierCV`, sigmoïde, **3** plis internes, `random_state=42`.

### 3.2 Livrable et seuil

- Score = probabilité calibrée de `yes` dans **[0, 1]**.
- `prediction = yes` si et seulement si `score >= 0.5` (**pas** de recherche de seuil sur l’évaluation).
- `rank` = ordre décroissant des scores (1 = priorité maximale).

### 3.3 Ce que nous avons refusé (intentionnel)

- Pas de SMOTE, pas de `class_weight`.
- Pas d’entraînement ni de métrique « officielle » sur le fichier d’évaluation (sans `target`).
- Pas d’arrêt automatique de ligne : **décision humaine** (HITL).
- Interaction `gap_x_idle` testée puis **écartée** (gain PR-AUC affiché `-0.000` à 3 décimales dans le notebook).

Détails : [SPEC.md](../product/SPEC.md), section README « What we deliberately did NOT do ».

---

## 4. Pipeline, architecture et livrables

### 4.1 Flux bout-en-bout

![Architecture OpenAudit - fichiers officiels, scoring, submission, surfaces 8501/8502, auditeur humain](../img/openaudit_architecture.png)

Figure - flux batch : train et éval, TimeSeriesSplit, logistique calibrée, submission.csv, applications 8501 et 8502, décision humaine.

### 4.2 Arborescence logicielle (extrait)

- `src/` : features, modèle, ranking, capacité, explications, gains (`savings.py`).
- `agent/` : outils déterministes, providers Ollama / NVIDIA / règles, dashboard 8502.
- `app.py` + `pages/` : Mission Control 8501.
- `scripts/` : `validate_submission.py`, `export_cv.py`, génération file d’audit.
- `tests/` : 105 tests sans réseau (mocks HTTP).

Schéma Mermaid source : [repo-structure.mmd](../architecture/diagrams/repo-structure.mmd).

### 4.3 Contrat `submission.csv`

| Propriété | Valeur vérifiée |
| --- | --- |
| Lignes | 600 |
| Colonnes | `sample_id`, `score`, `rank`, `prediction` |
| Unicité `sample_id` | oui |
| SHA-256 (pin) | `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` |

Le validateur `python scripts/validate_submission.py` impose la cohérence rang / score / règle 0,5.

---

## 5. Résultats et lecture métier

### 5.1 Métriques de rang (CV, fichier d’entraînement uniquement)

**Modèle retenu - `logistique_calibree`** (moyenne / écart-type sur 5 plis) :

| Métrique | Moyenne | Écart-type |
| --- | ---: | ---: |
| ROC-AUC | 0,884 | 0,0105 |
| PR-AUC | 0,8683 | 0,0104 |
| Brier | 0,1393 | 0,0069 |
| precision@10 | **0,98** | 0,0298 |
| recall@10 | 0,2164 | 0,0097 |
| lift@10 | **2,1639** | 0,0965 |

**Baseline `dummy` (prior)** - pour comparaison :

| Métrique | Moyenne | Écart-type |
| --- | ---: | ---: |
| precision@10 | 0,4667 | 0,0471 |
| recall@10 | 0,1031 | 0,0119 |
| lift@10 | 1,0313 | 0,1195 |

**Challenger non retenu** : `hist_gradient_boosting` - precision@10 moyenne **0,96** ; PR-AUC en dessous de la logistique au-delà de la tolérance.

Source : `reports/cv_metrics.csv`, [MODEL_CARD.md](../cards/MODEL_CARD.md).

### 5.2 Deux lectures d’un « budget d’audit »

1. **precision@10** (tableau ci-dessus) = **10 % des shifts de chaque pli de CV** - indicateur challenge / science des données.
2. **60 audits / jour** (exemple README) = calcul `metrics_for_audit_count` sur **1500** lignes OOF (`reports/oof_predictions.csv`), étiquette **données passées OOF**, pas usine. Pour 60 audits : precision **1,0**, recall **0,0882**, lift **2,206** (valeurs README, 2026-11-30).

L’hypothèse « 60 audits = équipe réaliste le lundi » reste à valider avec SOUBAI Zakaria.

### 5.3 Indicateurs plateforme challenge

D’anciennes fiches orales (ex. F1 macro 74,6 %, rappel 88 %) **ne sont pas reproduites** dans ce dépôt comme vérité vérifiable. Tant qu’aucun export plateforme n’est archivé dans le repo, seules les métriques ci-dessus et `submission.csv` font foi.

---

## 6. Interfaces Mission Control

Thème partagé (`ui/theme.py`, `.streamlit/config.toml`) : UI sombre type **salle de contrôle**, onglets pour isoler les vues audit.

### 6.1 Application principale (port 8501)

| Vue | Capture |
| --- | --- |
| Classement `submission.csv` | ![Classement](../img/app-ranking.png) |
| Contributions (coefficients gelés) | ![Drivers](../img/app-drivers.png) |
| Capacité OOF + courbe | ![Capacité](../img/app-capacity.png) |
| Part par ligne | ![Lignes](../img/app-lines.png) |

### 6.2 Validation croisée, test manuel, gains MAD

| Vue | Capture |
| --- | --- |
| Table `cv_metrics_flat` | ![CV](../img/app-cv.png) |
| Shift fictif (HITL) | ![Manuel](../img/app-manual.png) |
| Gains estimés (hypothèses usine) | ![Gains MAD](../img/app-savings.png) |

Les totaux **MAD** sur la page Gains dépendent des **saisies utilisateur** et des rappels OOF - **illustration**, pas ROI mesuré.

---

## 7. Processus terrain, agent et playbook

### 7.1 Séquence agent (port 8502)

![Séquence question → outil Python → JSON ancré → réponse](../img/openaudit_agent_sequence.png)

L’agent **ne calcule pas** scores ni rangs : il appelle `agent/tools.py`, lit `submission.csv`, et le LLM **formule** la réponse. Chaîne : Ollama par défaut, NVIDIA optionnel, **mode règles** si échec.

![Agent chat - exemple](../img/agent-chat.png)

### 7.2 Playbook terrain

[AUDIT_PLAYBOOK.md](../product/AUDIT_PLAYBOOK.md) liste les contrôles sur les trois signaux (bureau + terrain). Ce document est validé par l’ingénieur process du binôme et **n’est pas** une sortie du modèle.

---

## 8. Robustesse, limites et honnêteté

### 8.1 Mode dégradé (tests automatisés)

- Valeur **manquante** ou segment **inconnu** → avertissements explicites ; scores restent **finis** dans [0, 1] (`tests/test_degraded.py`).
- Pas d’imputation silencieuse présentée comme « normale ».

### 8.2 Limites assumées

- Données et cible **synthétiques** : généralisation usine **non prouvée**.
- Le score priorise ; il **n’explique pas seul** la cause physique (fuite vs veille vs planning).
- Capteurs en panne et trous de données réels : à traiter en pilote.
- Le nombre de « fausses alertes » sur 600 lignes n’est **pas** une métrique officielle du repo sans étiquettes terrain.

### 8.3 Sécurité métier

Aucune action d’arrêt ligne n’est déclenchée par le logiciel livré.

### 8.4 Cadre de référence (non certifié)

Le projet s'inspire de bonnes pratiques décrites dans quelques normes internationales. **Ce n'est pas une certification, ni un audit, ni une déclaration de conformité.** Le texte des normes n'est pas reproduit ici et leur conformité n'a pas été vérifiée.

| Référence | Thème | Ce que le dépôt montre (vérifiable) | Hors périmètre à ce stade |
| --- | --- | --- | --- |
| ISO/IEC 42001 (système de management de l'IA) | Gouvernance des systèmes d'IA | Choix de modélisation et limites écrits (`SPEC.md`, section 3.3 et 8.2), décision humaine avant toute action (HITL) | Politique IA formelle, revue de risques organisationnelle, audit externe |
| ISO 8000 (qualité des données) | Qualité et traçabilité des données | Données synthétiques signalées comme telles (section 2.3), valeurs manquantes ou segments inconnus traités avec avertissement (`tests/test_degraded.py`) | Gouvernance des données usine, cycle de vie des capteurs |
| ISO/IEC 25010 (qualité logicielle) | Fiabilité, maintenabilité, testabilité | Suite de tests automatisés sans réseau (pytest), contrat de sortie `submission.csv` vérifié par script | Mesures de performance en production, tests de sécurité formels |

Lecture : ces références servent à orienter la suite du projet. Un passage vers une démarche certifiable demanderait un périmètre, des procédures et un audit qui ne font pas partie de ce dépôt.

---

## 9. Perspectives et pilote proposé

### 9.1 Non livré dans ce dépôt

Ingestion temps réel, règles automatiques sur signaux live, déploiement cloud : **perspective seulement** - voir [PERSPECTIVE.md](../product/PERSPECTIVE.md) / [PERSPECTIVE.fr.md](../product/PERSPECTIVE.fr.md). Les schémas ci-dessous sont des **illustrations non implémentées** ; Kafka, Medallion (bronze, silver, gold), Power BI, Cloud Run ou Cloud Storage sont cités comme exemples de briques génériques, sans partenariat ni engagement. Aucune architecture d'un projet académique antérieur (campus) n'est reprise ici.

![Figure - perspective temps réel (logos Eraser, illustration) : Kafka, Medallion Bronze / Silver / Gold, scoring calibré livré, Power BI et agent 8502, validation humaine. Non livré.](../img/perspective_realtime_pipeline_eraser.png)

![Figure - perspective cloud GCP (logos Eraser, illustration) : planificateur, job de scoring, Cloud Storage, Cloud Run pour les interfaces, décision humaine. Illustratif, non déployé.](../img/perspective_cloud_gcp_eraser.png)


### 9.2 Proposition de pilote (à valider Dislog / process)

Proposition de binôme, **non exécutée** dans le repo :

| Semaine | Action |
| ---: | --- |
| 1 | Cartographie postes + historique compteurs |
| 2 | Recalibrage sur données réelles, baseline kWh / unité produite |
| 3–4 | Liste quotidienne priorisée + mesure gains vs baseline |

Critères de succès **à négocier** : part d’alertes confirmées terrain, baisse kWh/unité (fourchette indicative 5–10 % - **hypothèse**, pas résultat).

### 9.3 Pistes groupe (ébauche)

Maintenance prédictive (même logique de classement), ruptures retail, indicateur consommation par unité - **hors périmètre** du livrable challenge.

---

## 10. Conclusion

OpenAudit-HNS livre un **classement audit fiable sur données challenge**, une **validation temporelle** documentée, des **interfaces** pour lire le livrable sans le réécrire, et un **agent ancré** sur des outils Python. Le binôme data + process vise un déploiement **humain d’abord** : le modèle réduit l’incertitude sur **où** envoyer le technicien ; le terrain confirme ou infirme.

Prochaine étape recommandée : **pilote mesuré** sur une ligne, avec métriques terrain distinctes des scores de challenge.

---

## 11. Annexes

### A. Commandes de vérification

```powershell
python -m pytest -q
python scripts/validate_submission.py
python scripts/build_rapport.py
```

Dernière exécution documentée (branche rapport) : **105 passed** ; validateur exit 0.

### B. Captures complémentaires

Toutes les PNG sont sous `docs/img/` : `app-ranking.png` … `app-savings.png`, `agent-chat.png` (voir [img/README.md](../img/README.md)).

### C. Références dépôt

| Document | Lien |
| --- | --- |
| Spécification | [SPEC.md](../product/SPEC.md) |
| Fiche données | [DATA_CARD.md](../cards/DATA_CARD.md) |
| Fiche modèle | [MODEL_CARD.md](../cards/MODEL_CARD.md) |
| Architecture | [ARCHITECTURE.md](../architecture/ARCHITECTURE.md) |
| Agent | [AGENT.md](../product/AGENT.md) |

---

Rapport généré à partir des fichiers versionnés OpenAudit-HNS. Les chiffres non présents dans docs/_internal/_facts.json, reports/cv_metrics.csv ou les cartes associées sont signalés comme hypothèses ou non vérifiés.