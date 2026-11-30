# OpenAudit-HNS

![OpenAudit : Drift Radar](docs/img/banner.svg)

<!-- Bannière par défaut banner.svg ; variante créative banner_tech_temple.svg — voir docs/img/README.md. Aperçu social : social_preview.svg ou social_preview_tech_temple.svg. -->

<p align="center">
  <a href="docs/img/banner_tech_temple.svg" title="Bannière créative tech temple (Agent Master)">
    <img src="docs/img/banner_tech_temple.svg" alt="OpenAudit Drift Radar — bannière tech temple" width="640" style="max-width:100%; opacity:0.95;" />
  </a>
</p>
<p align="center"><sub>Héros créatif : <code>banner_tech_temple.svg</code> · Par défaut : <code>banner.svg</code> ci-dessus</sub></p>

**Score calibré · Audit par rang · Agent explicable · Humain dans la boucle**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/) [![pandas 3.1.1](https://img.shields.io/badge/pandas-3.1.1-150458?style=flat-square&logo=pandas&logoColor=white)](https://pandas.pydata.org/) [![scikit-learn 1.9.1](https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/) [![Streamlit 1.67.0](https://img.shields.io/badge/Streamlit-1.67.0-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/) [![pytest 9.2.0](https://img.shields.io/badge/pytest-9.2.0-0A9EDC?style=flat-square&logo=pytest&logoColor=white)](https://docs.pytest.org/) [![Jupyter 1.1.1](https://img.shields.io/badge/Jupyter-1.1.1-F37626?style=flat-square&logo=jupyter&logoColor=white)](https://jupyter.org/) [![Licence MIT](https://img.shields.io/badge/licence-MIT-green?style=flat-square)](LICENSE) [![Ollama](https://img.shields.io/badge/LLM-Ollama-black?style=flat-square)](https://ollama.com/) [![NVIDIA NIM](https://img.shields.io/badge/LLM-NVIDIA%20NIM%20(optionnel)-76B900?style=flat-square&logo=nvidia&logoColor=white)](https://build.nvidia.com/)

Dislog / DMD, Mission Control : détecter les dérives énergétiques. Les fichiers de shifts sont synthétiques. La cible est simulée.

Sous-titre anglais de la page principale, repris tel quel : **Calibrated scoring · Rank-based audit · Explainable agent · Human-in-the-loop**.

Construit par [ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/) ([GitHub](https://github.com/achrafS133)) et [SOUBAI Zakaria](https://www.linkedin.com/in/soubai-zakaria/) ([GitHub](https://github.com/zsoubai-eng)).

[Vue d'ensemble](#vue-densemble) · [Pourquoi](#pourquoi-openaudit) · [Cas d'usage](#cas-dusage) · [Architecture](#architecture) · [Agent](#agent) · [Données](#schéma-des-données) · [Modèle](#modèle-et-évaluation) · [Démarrage](#démarrage-rapide) · [Auteurs](#auteurs-et-rôles)

English: [README.md](README.md). Guide agent : [README_agent.md](README_agent.md). Diagrammes : [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

L'intégration continue tourne sur `main` via [`.github/workflows/ci.yml`](.github/workflows/ci.yml) (pytest et `validate_submission`). Pas de badge shields.io CI dans ce README tant qu'une exécution n'est pas vérifiée sur GitHub depuis votre compte.

## Sommaire

- [Vue d'ensemble](#vue-densemble)
- [Pourquoi OpenAudit ?](#pourquoi-openaudit)
- [Cas d'usage](#cas-dusage)
- [Architecture](#architecture)
- [Agent](#agent)
- [Schéma des données](#schéma-des-données)
- [Modèle et évaluation](#modèle-et-évaluation)
- [Ce que nous avons délibérément laissé de côté](#ce-que-nous-avons-délibérément-laissé-de-côté)
- [Démarrage rapide](#démarrage-rapide)
- [Tableaux de bord](#tableaux-de-bord)
- [Configuration](#configuration)
- [CLI](#cli)
- [Tests](#tests)
- [Structure du projet](#structure-du-projet)
- [Pile technique](#pile-technique)
- [Contexte et vision](#contexte-et-vision)
- [Perspective : des scores batch classés vers l'automatisation temps réel (non livré)](#perspective--des-scores-batch-classés-vers-lautomatisation-temps-réel-non-livré)
- [Inspirations de conception](#inspirations-de-conception)
- [Feuille de route](#feuille-de-route)
- [Auteurs et rôles](#auteurs-et-rôles)
- [Contribution et licence](#contribution-et-licence)
- [Références](#références)

## Vue d'ensemble

Un responsable de process ne peut pas auditer chaque shift. OpenAudit-HNS ajuste une régression logistique calibrée sur le fichier d'entraînement, score chaque shift d'évaluation par la probabilité de `yes`, et écrit `submission.csv` dans l'ordre du rang. Des outils Python expliquent une ligne. Le modèle de langue choisit un outil et reformule le JSON. Une personne décide. Le score n'arrête pas une ligne.

| Capacité | Où | Ce qui est vérifié |
| --- | --- | --- |
| Livrable classé | `submission.csv` | 600 identifiants uniques, score dans `[0, 1]`, rang `1..600`, `yes` ssi score `>= 0.5` |
| Probabilité calibrée | `src/model.py` | Calibration sigmoïde, 3 plis internes, `random_state` 42 |
| Comparaison par jours | `cv_metrics.csv` | 5 plis, moyenne et écart-type. Fichier d'évaluation non utilisé |
| Qualité du classement | `reports/cv_metrics_flat.csv` | NDCG aux mêmes coupures 5 %, 10 % et 20 % |
| Budget d'audit | `src/capacity.py` et le curseur de l'app | Scores hors pli regroupés, 1500 lignes |
| Explication | `src/shift_explain.py`, `agent/tools.py` | Coefficients gelés. Le score et le rang affichés restent ceux du fichier |
| Drapeau humain sur un devis | `agent/tools.py` | Un choix utilisateur remplace la prédiction stockée pour ce PDF |
| Fournisseurs de langue | `agent/providers.py` | Ollama par défaut, NVIDIA optionnel, mode règles si les deux échouent |

Chaque nombre de cette page est copié de [docs/_facts.json](docs/_facts.json), reconstruit à partir de ces fichiers le 2026-11-30.

## Pourquoi OpenAudit ?

Le notebook pose la contrainte : le responsable industriel ne peut pas auditer chaque shift. La comparaison utilise la validation croisée par jours de `cv_metrics.csv`. `@10` signifie le top 10 % de chaque fenêtre de test, `k = max(1, round(n * 0.10))`, pas 10 lignes.

| Façon de dépenser le temps d'audit | Ce que ce dépôt mesure |
| --- | --- |
| Ouvrir chaque shift | 1800 shifts d'entraînement et 600 shifts d'évaluation. Le produit existe parce que cette liste est trop longue à parcourir à la main. |
| Un dummy a priori (`DummyClassifier`, stratégie `prior`) | precision@10 **0.4667** (écart-type 0.0471), recall@10 **0.1031** (écart-type 0.0119), lift@10 **1.0313** (écart-type 0.1195) |
| Classer par le score logistique calibré | precision@10 **0.98** (écart-type 0.0298), recall@10 **0.2164** (écart-type 0.0097), lift@10 **2.1639** (écart-type 0.0965) |
| Un arbre boosté peu profond, gardé comme challenger | precision@10 **0.96** (écart-type 0.0435). PR-AUC moyen 0.8444, contre 0.8683 pour la logistique |

Le modèle retenu est `logistique_calibree` parce que son PR-AUC moyen reste à au plus `0.01` du meilleur modèle (`PR_AUC_TOLERANCE`). Ces chiffres sont une validation croisée sur des jours d'entraînement passés. Ce n'est pas un essai en usine.

## Cas d'usage

### Lundi matin

Un ingénieur process a une capacité de **60 audits**. Deux lectures sont côte à côte. Elles ne répondent pas à la même question.

**Top 10 % de chaque fenêtre de validation croisée** (`cv_metrics.csv`, modèle `logistique_calibree`) :

| Métrique | Moyenne | Écart-type |
| --- | --- | --- |
| precision@10 | 0.98 | 0.0298 |
| recall@10 | 0.2164 | 0.0097 |

Cette coupure est 10 % d'un pli. Ce n'est pas un compte de 60 audits.

**Un budget de 60 audits**, calculé par `metrics_for_audit_count` dans `src/capacity.py` sur les 1500 lignes regroupées de `reports/oof_predictions.csv`. Étiquette : **validé de façon croisée sur des données OOF passées**. Le fichier d'évaluation n'est pas lu. 300 shifts d'entraînement n'ont pas de ligne OOF parce que `TimeSeriesSplit` ne score pas les premiers jours.

| Champ | Valeur |
| --- | --- |
| Audits / dénominateur | 60 / 1500 |
| Pourcent, k | 0.04, 60 |
| Précision, rappel, lift | 1.0, 0.08823529411764706, 2.2058823529411766 |
| Base aléatoire, précision, rappel, lift | 0.4533333333333333, 0.04, 1.0 |

La même fonction trace la courbe de capacité dans l'application. La valeur par défaut du curseur est 150 audits, soit `cutoff_k(1500, 0.10)`. À 150 audits, toujours sur des données OOF passées : précision 0.9933333333333333, rappel 0.21911764705882353, lift 2.1911764705882355. Ce point n'est pas la precision@10 moyenne des plis, qui vaut 0.98.

Savoir si 60 audits est une équipe réaliste le lundi est une hypothèse pour SOUBAI Zakaria. Le module peut calculer ce budget. Le dépôt ne contient pas d'essai chronométré de 60 audits en atelier.

Les contrôles qu'une personne lancerait sur les trois signaux sont rédigés dans [docs/AUDIT_PLAYBOOK.md](docs/AUDIT_PLAYBOOK.md). Cette note est un brouillon d'heuristiques à valider avec SOUBAI Zakaria. Ce n'est pas une sortie du modèle.

## Architecture

Palette : `#1f4e79` et `#c47b2b`. Rendus Eraser (PNG) et DSL dans `docs/img/` et `docs/diagrams/openaudit_*.eraser` ; pictogrammes d’outils pour clarifier la stack OpenAudit. Le Mermaid de [docs/diagrams/](docs/diagrams/) reste la source éditable.

![Classement batch, submission, surfaces, agent et validation humaine (pictogrammes stack)](docs/img/openaudit_architecture.png)

Sources : [docs/diagrams/architecture.mmd](docs/diagrams/architecture.mmd) · Eraser : [espace](https://app.eraser.io/workspace/h2NknFh4Wf4ofFw8TxvK?diagram=wjj3pfYit66H_RJy8x8P) · [docs/diagrams/openaudit_architecture.eraser](docs/diagrams/openaudit_architecture.eraser)

```mermaid
flowchart TD
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    subgraph sources [Official files]
        trainCsv["energy_shifts_train.csv"]
        evalCsv["energy_shifts_evaluation.csv"]
    end

    subgraph scoring [Scoring]
        folds["TimeSeriesSplit, 5 folds, by day"]
        retained["Calibrated logistic regression"]
        rankStep["Rank by descending score"]
    end

    subgraph deliverable [Deliverable]
        submission["submission.csv"]
    end

    subgraph surfaces [Surfaces]
        app["Streamlit app, port 8501"]
        dash["Agent dashboard, port 8502"]
        cli["run_cli.py"]
    end

    subgraph agentBox [Agent]
        llm["LLM routes and phrases"]
        tools["Python tools compute numbers"]
    end

    human["Human auditor"]

    trainCsv -->|"fit and cross-validation only"| folds
    folds -->|"keep if mean PR-AUC is within 0.01"| retained
    evalCsv -->|"score only, no metric"| retained
    retained -->|"probability of yes"| rankStep
    rankStep -->|"sample_id, score, rank, prediction"| submission
    submission -->|"read, do not rewrite"| app
    submission -->|"read, do not rewrite"| dash
    trainCsv -->|"train-only day split"| cli
    evalCsv -->|"top 10 scores, no metric"| cli
    dash -->|"question"| llm
    llm -->|"tool name"| tools
    tools -->|"JSON"| llm
    tools -->|"read scores"| submission
    app -->|"ranked list"| human
    dash -->|"explanation"| human
    human -->|"human decides"| app

    class trainCsv,evalCsv,submission,tools,folds navy
    class retained,rankStep,app,dash,cli,llm,human amber
```

Le chemin de score, la chaîne des fournisseurs, le schéma et les états humains sont plus bas et dans [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Agent

Outils, dans `agent/tools.py` : `top_k`, `explain_row`, `segment_summary`, `compare_segments`, `compare_days`, `daily_audit_plan`, `audit_dashboard`, `audit_devis_pdf`.

Chaque outil renvoie un JSON calculé en Python à partir de `submission.csv` joint aux variables d'évaluation. `explain_row` lit les coefficients gelés de `agent/logistic_params.json`. Il ne réajuste pas, et il ne remplace ni le score ni le rang stockés.

Fournisseurs (`agent/providers.py`) :

| `LLM_PROVIDER` | Chaîne |
| --- | --- |
| absent ou `ollama` | Ollama, puis mode règles |
| `nvidia` | NVIDIA, puis Ollama, puis mode règles |
| `none` | Mode règles seul (`NullProvider`) |

Le routage et la phrase partent à température 0, avec un seul message système, sans flux. Dans un fournisseur, le routage est tenté, puis le routeur par mots-clés prend le relais. Le mode règles utilise des phrases modèles. La réponse nomme le fournisseur qui a réellement parlé, par exemple `[provider: ollama]` ou `[provider: rules]`.

![Séquence question → réponse de l'agent (pictogrammes stack)](docs/img/openaudit_agent_sequence.png)

Mermaid : [docs/diagrams/agent-sequence.mmd](docs/diagrams/agent-sequence.mmd) · Eraser : [espace](https://app.eraser.io/workspace/DKdlhXlOXkj3hHQAjADt?diagram=DLA0ejHMTj1pCc1wW7u3) · [docs/diagrams/openaudit_agent_sequence.eraser](docs/diagrams/openaudit_agent_sequence.eraser)

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'actorBkg': '#1f4e79', 'actorTextColor': '#ffffff', 'actorBorder': '#1f4e79', 'signalColor': '#c47b2b', 'signalTextColor': '#1f4e79'}}}%%
sequenceDiagram
    autonumber
    actor Auditor
    participant Dash as Dashboard
    participant Agent as answer
    participant Provider as LLM provider
    participant Tool as Python tool

    Auditor->>Dash: question
    Dash->>Agent: answer question
    Agent->>Provider: route at temperature 0
    alt provider unavailable
        Agent->>Agent: next provider, or keyword router
    end
    Provider-->>Agent: tool name and arguments
    Agent->>Tool: execute
    Tool-->>Agent: JSON computed in Python
    Agent->>Provider: phrase from that JSON
    Provider-->>Agent: sentence
    Agent->>Agent: drop numbers absent from the JSON
    Agent-->>Dash: sentence and provider notice
    Dash-->>Auditor: text, table, optional PDF
```

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'lineColor': '#c47b2b'}}}%%
flowchart TD
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    question["Question"]
    selected{"LLM_PROVIDER"}
    nvidia["NvidiaProvider"]
    ollama["OllamaProvider"]
    rules["NullProvider, rules mode"]
    tool["Python tool"]
    phrase["Phrase from the tool JSON"]
    guard["Drop numbers absent from the JSON"]

    question --> selected
    selected -->|"nvidia"| nvidia
    selected -->|"ollama, or unset"| ollama
    selected -->|"none"| rules
    nvidia -->|"unavailable"| ollama
    ollama -->|"unavailable"| rules
    nvidia -->|"temperature 0"| tool
    ollama -->|"temperature 0"| tool
    rules -->|"keyword router"| tool
    tool -->|"JSON"| phrase
    phrase --> guard

    class question,selected,rules,tool,guard navy
    class nvidia,ollama,phrase amber
```

Vie privée : le client NVIDIA envoie la question, la consigne système et le JSON de l'outil. Une charge qui contient l'en-tête CSV brut est refusée (`Refusing to send raw CSV content to NVIDIA.`). La clé reste dans `.env`, ignoré par git. Les identifiants de modèle viennent de l'environnement. Ils ne sont pas écrits dans le Python.

La comparaison fixe de 10 questions, repli désactivé, est dans `reports/agent_eval_providers.md` :

| Fournisseur | Modèle | Réponses ancrées | Routage | Latence médiane (s) | HTTP 429 |
| --- | --- | --- | --- | --- | --- |
| none | rules | 10/10 = 100.0% | 10/10 = 100.0% | 0.003794 | 0 |
| ollama | llama3.2 | not run | not run | not run | not run |
| nvidia | routeur `nvidia/nemotron-3.5-bolt-e4b` ; phrase `nvidia/nemotron-3.5-lightning-30b-a3b` | 10/10 = 100.0% | 10/10 = 100.0% | 18.382405 | 0 |

Ollama n'a pas été exécuté : rien n'acceptait de connexion sur `localhost:11434`. Cette exécution NVIDIA a mis `NVIDIA_TIMEOUT` à 120 secondes. Le défaut du code est 60. Les limites de débit dépendent du compte et du modèle. Elles ne sont pas fixées dans ce dépôt.

Notes d'exploitation : [README_agent.md](README_agent.md).

## Schéma des données

Fiche complète : [docs/DATA_CARD.md](docs/DATA_CARD.md) (comptages et empreintes depuis [docs/_facts.json](docs/_facts.json)).

Le sens des trois signaux est le brouillon de [docs/AUDIT_PLAYBOOK.md](docs/AUDIT_PLAYBOOK.md), à valider avec SOUBAI Zakaria. Ce ne sont pas des coefficients.

| Colonne | Fichiers | Sens dans ce dépôt |
| --- | --- | --- |
| `sample_id` | train, évaluation, soumission | Identifiant. Unique dans chaque fichier. Aucun id n'est partagé entre train et évaluation. |
| `observation_date` | train, évaluation | Jour calendaire du shift. |
| `segment` | train, évaluation | `ligne_A`, `ligne_B` ou `ligne_C`. |
| `consumption_gap_pct` | train, évaluation | Brouillon : la consommation du shift comparée à la référence de la ligne, en pourcent. |
| `idle_time_pct` | train, évaluation | Brouillon : la part du shift passée à l'arrêt ou en veille, en pourcent. |
| `load_variability_pct` | train, évaluation | Brouillon : la variation de la charge pendant le shift, en pourcent. |
| `target` | train seulement | `yes` = surconsommation simulée au shift suivant (notebook). 811 `yes`, 989 `no`. Part exacte 811/1800 = 0.45055555555555554 (45,1 % à une décimale). |
| `split` | train, évaluation | `train` sur les 1800 lignes d'entraînement. `evaluation` sur les 600 lignes d'évaluation. |
| `score` | soumission | Probabilité de `yes`, dans `[0, 1]`. Plage brute `0.0018412489934901044` à `0.9964011418664943`. |
| `rank` | soumission | 1 à 600. Score décroissant, puis `sample_id` croissant en cas d'égalité. |
| `prediction` | soumission | `yes` si et seulement si `score >= 0.5`. 283 `yes`, 317 `no`. |
| `fold`, `y` | `reports/oof_predictions.csv` | Indice de pli et cible d'entraînement pour le score hors pli. `y` n'est pas une étiquette d'évaluation. |

Dates d'entraînement : 2026-09-01 à 2026-10-30 (60 jours) : ligne_A 609, ligne_B 598, ligne_C 593. Aucune cellule manquante.

Dates d'évaluation : 2026-10-31 à 2026-11-19 (20 jours) : ligne_A 204, ligne_B 206, ligne_C 190. Pas de colonne `target`. Aucune cellule manquante.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#1f4e79', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#1f4e79', 'lineColor': '#c47b2b'}}}%%
erDiagram
    TRAIN {
        string sample_id
        string observation_date
        string segment
        float consumption_gap_pct
        float idle_time_pct
        float load_variability_pct
        string target
        string split
    }
    EVALUATION {
        string sample_id
        string observation_date
        string segment
        float consumption_gap_pct
        float idle_time_pct
        float load_variability_pct
        string split
    }
    SUBMISSION {
        string sample_id
        float score
        int rank
        string prediction
    }
    OOF_PREDICTIONS {
        int fold
        string sample_id
        string segment
        float score
        int y
    }
    TRAIN ||--o{ OOF_PREDICTIONS : "day-blocked folds"
    EVALUATION ||--|| SUBMISSION : "same sample_id"
```

sha256 de `submission.csv` : `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` (26849 octets). `python scripts/validate_submission.py` vérifie les quatre colonnes, 600 lignes, des ids uniques égaux aux ids d'évaluation, un score fini dans `[0, 1]`, la règle 0,5, et l'ordre des rangs. Il ne modifie pas le fichier.

## Modèle et évaluation

Fiche complète : [docs/MODEL_CARD.md](docs/MODEL_CARD.md) (métriques issues de `cv_metrics.csv` uniquement).

La validation croisée est un `TimeSeriesSplit` sur les jours calendaires, 5 plis. Un jour reste d'un seul côté de la coupe. Chaque fenêtre de test est après sa fenêtre d'entraînement. La calibration est ajustée seulement dans la fenêtre passée. Le fichier d'évaluation ne sert ni à l'ajustement, ni au réglage, ni à une métrique.

```mermaid
flowchart TD
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    days["Train rows ordered by day"]
    split["TimeSeriesSplit, n_splits 5"]
    dummy["DummyClassifier, strategy prior"]
    logistic["Calibrated logistic, sigmoid, 3 inner folds"]
    boosting["HistGradientBoosting, max_depth 3"]
    compare["Mean PR-AUC across the 5 folds"]
    keep["Retain logistique_calibree"]
    full["Fit on the full train file"]
    scored["Score the evaluation file"]
    yesNode["prediction yes"]
    noNode["prediction no"]

    days -->|"a day is not split"| split
    split --> dummy
    split --> logistic
    split --> boosting
    dummy --> compare
    logistic --> compare
    boosting --> compare
    compare -->|"within 0.01 of the best PR-AUC"| keep
    keep -->|"all training rows"| full
    full -->|"no metric on evaluation"| scored
    scored -->|"score greater than or equal to 0.5"| yesNode
    scored -->|"score below 0.5"| noNode

    class days,split,dummy,boosting,compare,scored navy
    class logistic,keep,full,yesNode,noNode amber
```

Estimateurs, tous avec `random_state` 42 :

| Nom | Spécification |
| --- | --- |
| `dummy` | `DummyClassifier(strategy="prior")` et le même préprocesseur |
| `logistique_calibree` | Imputation médiane, `StandardScaler`, imputation du mode et `OneHotEncoder(handle_unknown="ignore")` sur `segment`, `LogisticRegression(max_iter=1000)` sans `class_weight`, puis `CalibratedClassifierCV(method="sigmoid", cv=3, ensemble=False)` |
| `hist_gradient_boosting` | Même préprocesseur, `HistGradientBoostingClassifier(max_depth=3, learning_rate=0.08, max_iter=150, l2_regularization=1.0)` |

Le tableau copie moyenne et écart-type depuis `cv_metrics.csv`, plus le NDCG depuis `reports/cv_metrics_flat.csv`. Le NDCG n'est pas dans `cv_metrics.csv`. Sur les métriques communes, le fichier plat correspond à `dummy` et `logistique_calibree` à 4 décimales. `hist_gradient_boosting` dans le fichier plat diffère ; l'écart est dans [docs/_progress.md](docs/_progress.md) et `cv_metrics.csv` n'a pas été réécrit. Les cellules sont `moyenne (écart-type)`.

| Métrique | dummy | logistique_calibree | hist_gradient_boosting |
| --- | --- | --- | --- |
| roc_auc | 0.5 (0.0) | 0.884 (0.0105) | 0.8687 (0.0176) |
| pr_auc | 0.4533 (0.0172) | 0.8683 (0.0104) | 0.8444 (0.0123) |
| brier | 0.248 (0.0018) | 0.1393 (0.0069) | 0.1507 (0.014) |
| precision@5 | 0.44 (0.0365) | 1.0 (0.0) | 0.9867 (0.0298) |
| recall@5 | 0.0486 (0.0039) | 0.1104 (0.0042) | 0.1089 (0.0051) |
| lift@5 | 0.971 (0.0785) | 2.2084 (0.0841) | 2.1788 (0.1022) |
| precision@10 | 0.4667 (0.0471) | 0.98 (0.0298) | 0.96 (0.0435) |
| recall@10 | 0.1031 (0.0119) | 0.2164 (0.0097) | 0.212 (0.012) |
| lift@10 | 1.0313 (0.1195) | 2.1639 (0.0965) | 2.1197 (0.1202) |
| precision@20 | 0.4467 (0.0477) | 0.93 (0.0247) | 0.9 (0.0204) |
| recall@20 | 0.1973 (0.0219) | 0.4106 (0.014) | 0.3975 (0.0171) |
| lift@20 | 0.9865 (0.1096) | 2.053 (0.0699) | 1.9875 (0.0855) |
| ndcg@5 | 0.5219152805786005 (0.044733266369725244) | 1.0 (0.0) | 0.9897283015522713 (0.022968215973500388) |
| ndcg@10 | 0.512433387868698 (0.05406158585482954) | 0.98621704225553 (0.02081795579896424) | 0.9699638344204915 (0.0316215576540653) |
| ndcg@20 | 0.47978623227340655 (0.03737050500568691) | 0.9480917603384065 (0.02002685568917855) | 0.9240299869714483 (0.02154789237417462) |

Le gain NDCG est `2^rel - 1` avec une pertinence binaire. La décote au rang 1-based `i` est `log2(i + 1)`. L'IDCG est l'ordre idéal de ce pli, coupé au même `k`. Si l'IDCG vaut 0, le NDCG vaut 0.

`src/pipeline.py` est l'ancienne base non calibrée. `app.py` et `run_cli.py` ne l'importent pas. `src/data_gen.py` n'est pas appelé par l'application et n'est pas la paire de CSV officiels.

## Ce que nous avons délibérément laissé de côté

Le notebook énonce ces choix. Le code les garde.

- Pas de SMOTE. Le notebook dit que la cible n'est pas rare sur cet historique.
- Pas de `class_weight`.
- Pas de recherche de seuil. `prediction` vaut `yes` ssi `score >= 0.5`.
- Le fichier d'évaluation ne sert ni à l'ajustement, ni au réglage, ni à une métrique.
- L'interaction `gap_x_idle` (`consumption_gap_pct * idle_time_pct`) a été testée. Elle n'est gardée que si le gain de PR-AUC moyen vaut au moins `0.01`. Le notebook affiche le gain `-0.000` après arrondi à 3 décimales, et écarte la variable. Le gain non arrondi est **not verified** en dehors de cet affichage.
- Pas d'arrêt automatique de ligne. Le score est une priorité d'audit. Une personne décide.

```mermaid
stateDiagram-v2
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    [*] --> Scored
    Scored --> Flagged: score at least 0.5, or the user asks for an audit
    Flagged --> UnderReview: a person opens the shift
    UnderReview --> Confirmed: the person confirms the drift
    UnderReview --> Dismissed: the person dismisses the flag
    Confirmed --> [*]
    Dismissed --> [*]

    class Scored,Flagged navy
    class UnderReview,Confirmed,Dismissed amber
```

`Scored` et `Flagged` correspondent à ce que le logiciel stocke : un score, un rang, une prédiction à 0,5, et, sur un devis, un drapeau d'audit dont la source est `submission` ou `demande`. `Under review`, `Confirmed` et `Dismissed` sont le chemin humain. Ce ne sont pas des colonnes. SOUBAI Zakaria valide ces mots.

## Démarrage rapide

L'étape 4 a lancé le validateur, `run_cli.py` et pytest dans le `.venv` déjà présent (Python 3.11.9). Elle n'a pas démarré Streamlit. `make` n'est pas installé dans cette session Windows, donc les cibles `make` n'ont pas été exécutées. Les commandes Linux et macOS n'ont pas été lancées sur cette machine : **not verified**.

Créer l'environnement une fois, depuis la racine du dépôt. Ne pas mettre de chemin de machine dans la commande.

Windows (PowerShell) :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\validate_submission.py
.\.venv\Scripts\python.exe run_cli.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501 --server.headless true
.\.venv\Scripts\python.exe -m streamlit run agent/dashboard.py --server.port 8502 --server.headless true
```

Le Makefile épingle les mêmes ports (`APP_PORT=8501`, `AGENT_PORT=8502`) et pointe `PY` vers `.venv/Scripts/python` :

```makefile
make app
make agent
make test
```

Linux et macOS, non exécutés ici :

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/validate_submission.py
.venv/bin/python run_cli.py
.venv/bin/python -m pytest -q
.venv/bin/python -m streamlit run app.py --server.port 8501 --server.headless true
.venv/bin/python -m streamlit run agent/dashboard.py --server.port 8502 --server.headless true
```

Le Makefile sur disque utilise le chemin Windows de l'environnement virtuel. `make app` sous Linux n'est pas la commande ci-dessus.

Si `data/energy_shifts_train.csv` ou `data/energy_shifts_evaluation.csv` manque, l'application et le CLI s'arrêtent et nomment les fichiers. Ils ne génèrent pas de lignes. Les fichiers officiels sont déjà dans ce dépôt.

`run_cli.py` est sorti avec le code 0 pendant cette étape. Il a imprimé un rapport de classification sur une coupe par jours du seul fichier d'entraînement (1440 lignes passées / 360 lignes futures) puis un top 10 de scores d'évaluation. Il n'a calculé aucune métrique sur le fichier d'évaluation. Les flottants de ce rapport sont cette coupe unique, pas le tableau à 5 plis.

## Tableaux de bord

Deux pages Streamlit. Les ports viennent du Makefile. Les captures n'ont **pas été faites** à cette étape. Les liens d'image sont les emplacements sous `docs/img/`. Les PNG ne sont pas encore dans le dépôt.

| Page | Port | Ce qu'elle montre |
| --- | --- | --- |
| `app.py` | 8501 | `submission.csv` dans l'ordre des rangs, sans réécrire le fichier |
| `app.py` | 8501 | Barres de contribution pour au plus les 10 premiers rangs, depuis les coefficients gelés |
| `app.py` | 8501 | Curseur et courbe de capacité depuis `reports/oof_predictions.csv`, légendés comme données passées |
| `app.py` | 8501 | Part moyenne, par pli, de chaque ligne dans le top 10 % |
| `app.py` | 8501 | `reports/cv_metrics_flat.csv` |
| `app.py` | 8501 | Formulaire de shift manuel. Probabilité dans `[0, 1]`, oui/non à 0,5, phrase de validation humaine |
| `agent/dashboard.py` | 8502 | Chat. Lignes d'outil, et un téléchargement PDF quand un devis a été écrit |

![Classement, port 8501. Non capturé.](docs/img/app-ranking.png)

![Barres de contribution. Non capturé.](docs/img/app-drivers.png)

![Courbe de capacité. Non capturé.](docs/img/app-capacity.png)

![Part par ligne. Non capturé.](docs/img/app-lines.png)

![Tableau de validation croisée. Non capturé.](docs/img/app-cv.png)

![Formulaire manuel. Non capturé.](docs/img/app-manual.png)

![Chat agent, port 8502. Non capturé.](docs/img/agent-chat.png)

## Configuration

Copier `.env.example` vers `.env`. `.env` est ignoré par git. Laisser `NVIDIA_API_KEY` vide sauf si NVIDIA est choisi. Ne pas committer la clé.

| Variable | Rôle |
| --- | --- |
| `OLLAMA_HOST` | Défaut `http://localhost:11434` |
| `OLLAMA_MODEL` | Défaut `llama3.2` |
| `OLLAMA_TIMEOUT` | Secondes. Défaut 60 |
| `LLM_PROVIDER` | `ollama` (défaut si absent), `nvidia`, ou `none` |
| `NVIDIA_API_KEY` | Jeton bearer. Vide dans `.env.example` |
| `NVIDIA_BASE_URL` | Défaut `https://integrate.api.nvidia.com/v1` |
| `NVIDIA_ROUTER_MODEL` | Requis pour NVIDIA. Pas codé en dur |
| `NVIDIA_PHRASE_MODEL` | Optionnel. Le modèle routeur est réutilisé si ce champ est vide |
| `NVIDIA_TIMEOUT` | Secondes. Défaut 60 |
| `NVIDIA_MAX_RETRIES` | Tentatives supplémentaires après un HTTP 429. Défaut 3 |

`scripts/list_nvidia_models.py` imprime les identifiants depuis `GET /v1/models` et n'imprime pas la clé. Cette étape ne l'a pas lancé.

## CLI

| Commande | Ce que cette étape a observé |
| --- | --- |
| `python scripts/validate_submission.py` | Code 0. `submission.csv: 600 rows, ranks and predictions match the score rule.` |
| `python run_cli.py` | Code 0. Rapport sur le train seul, 1440 / 360, puis un top 10 de scores d'évaluation. Pas de métrique d'évaluation. |
| `python -m pytest -q` | 68 réussites, 0 échec, 9,32 secondes, Python 3.11.9 |
| `python -m agent.cli` | Interactif. Une ligne vide ou `quit` arrête. Non lancé : il attend une saisie. |
| `python -m agent.explain` | Exporte `agent/logistic_params.json` depuis le fichier d'entraînement. Non lancé : ce fichier n'a pas été réécrit. |
| `python -m agent.eval_agent` | Dix questions. Peut appeler un fournisseur. Non lancé. La comparaison enregistrée est `reports/agent_eval_providers.md`. |
| `python scripts/export_cv.py` | Écrit le fichier de métriques plat et le fichier OOF. Non lancé. |
| `python scripts/list_nvidia_models.py` | Réseau. Non lancé. |

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

68 réussites, 0 échec. Les tests simulent `requests`. Ils n'ouvrent pas de socket vers Ollama ni NVIDIA.

Tableau élargi de red team. Les attentes sont les assertions de `tests/`.

| Cas | Attendu | Test |
| --- | --- | --- |
| Colonne de variable absente à l'appel de score | `ValueError` qui nomme `consumption_gap_pct` | `test_missing_column_raises` |
| Colonne absente dans le chargeur d'audit | `ValueError` qui nomme la colonne | `test_loader_names_missing_column` |
| Cellule non numérique | `ValueError` qui nomme `sample_id`, la colonne, la valeur et le fichier | `test_loader_names_non_numeric_cell` |
| Valeur numérique manquante, ou segment inconnu, passés à l'estimateur | Score fini dans `[0, 1]`. Un segment inconnu passe par `handle_unknown="ignore"` | `test_model_accepts_nan_and_unknown_segment` |
| Variables toutes à zéro | Score fini dans `[0, 1]` | `test_all_zeros_score_is_finite` |
| Le fichier d'évaluation contient `target` | `ValueError` : fichier inattendu | `load_shift_tables` |
| CSV officiel manquant | Le message nomme les fichiers et dit qu'aucune donnée n'est générée | `missing_official_message` |
| `submission.csv` officiel | Le validateur sort avec le code 0 | `test_validate_submission_accepts_official_file` |
| Soumission illégale (score hors de `[0, 1]`) | Le validateur sort avec un code non nul | `test_validate_submission_rejects_tiny_frame` |
| Échantillon inconnu, date invalide, segment inconnu, outil inconnu | L'outil renvoie une `error` | `test_unknown_inputs_return_error` |
| Un nombre dans la phrase du modèle absent du JSON d'outil | La phrase est remplacée par le modèle de phrase | `test_agent_discards_ungrounded_llm_answer` |
| Ollama est arrêté | Mode règles | `test_agent_falls_back_when_ollama_is_down` |
| Clé NVIDIA absente | Aucun appel HTTP | `test_missing_key_does_not_call_the_network` |
| `NVIDIA_ROUTER_MODEL` vide | L'erreur nomme cette variable | `test_missing_router_model_names_the_variable` |
| `NVIDIA_PHRASE_MODEL` vide | Le modèle routeur est réutilisé | `test_phrase_model_falls_back_to_the_router` |
| HTTP 429, puis succès | Le client attend et réessaie | `test_429_then_success_backs_off` |
| NVIDIA et Ollama échouent tous les deux | Mode règles | `test_nvidia_and_ollama_failure_uses_rules` |
| `LLM_PROVIDER=none` | Les deux clients de modèle sont sautés | `test_rules_mode_skips_both_models` |
| Réajustement de `src.model` sur le train, score sur l'évaluation | Correspond aux scores et à l'ordre de `submission.csv` | `test_refit_matches_submission` |

## Structure du projet

```text
app.py                         Liste d'audit Streamlit, capacité, formulaire manuel. Port 8501.
run_cli.py                     Rapport sur une coupe du train, puis top 10 d'évaluation. Pas de métrique d'évaluation.
solution.ipynb                 Comparaison de modèles. Écrit cv_metrics.csv et submission.csv.
cv_metrics.csv                 Moyenne et écart-type sur 5 plis bloqués par jour.
submission.csv                 600 scores d'évaluation classés. Ne pas modifier.
requirements.txt               Versions épinglées.
Makefile                       APP_PORT 8501, AGENT_PORT 8502. Chemin PY Windows.
.env.example                   NVIDIA_API_KEY vide. Copier vers .env. .env est ignoré.
LICENSE                        MIT, 2026, les deux auteurs.
CITATION.cff                   Les deux auteurs. website = LinkedIn.
CONTRIBUTING.md                Contrôles et règles de commit.
README.md                      Page anglaise.
README.fr.md                   Cette page.
README_agent.md                Guide d'exploitation de l'agent.
agent/agent.py                 Route, exécute, formule, retire les nombres non ancrés.
agent/providers.py             Ollama, NVIDIA, mode règles.
agent/tools.py                 Outils d'audit déterministes.
agent/dashboard.py             Chat Streamlit. Port 8502.
agent/cli.py                   python -m agent.cli
agent/explain.py               Contributions logistiques gelées.
agent/eval_agent.py            Dix questions fixes.
agent/logistic_params.json     Coefficients gelés. L'agent ne réajuste pas.
agent/llm.py                   Client Ollama local.
src/model.py                   Logistique calibrée utilisée par l'app, le CLI, l'export agent et l'export CV.
src/ranking.py                 Coupure k et NDCG.
src/capacity.py                Budget d'audit sur les scores OOF regroupés.
src/segments.py                Part moyenne par pli de chaque ligne dans le top 10 %.
src/shift_explain.py           Tête de submission.csv avec les contributions.
src/pipeline.py                Déprécié. Non importé par l'app ni le CLI.
src/data_gen.py                Générateur local. Non appelé par l'app. Pas les CSV officiels.
scripts/validate_submission.py Contrat de soumission. Ne réécrit pas le fichier.
scripts/export_cv.py           Métriques plates et fichier OOF.
scripts/list_nvidia_models.py  Imprime les ids de modèles NVIDIA. N'imprime pas la clé.
data/energy_shifts_train.csv   1800 lignes étiquetées. Ajustement et CV seulement.
data/energy_shifts_evaluation.csv  600 lignes. Pas de target.
reports/cv_metrics_flat.csv    Métriques plates, y compris le NDCG.
reports/oof_predictions.csv    1500 lignes hors pli pour le modèle retenu.
reports/agent_eval_providers.md  Comparaison des fournisseurs. Repli désactivé.
docs/AUDIT_PLAYBOOK.md         Brouillon de contrôles process pour SOUBAI Zakaria.
docs/ARCHITECTURE.md           Notes sur les diagrammes.
docs/diagrams/*.mmd            Source Mermaid.
docs/_facts.json               Nombres utilisés sur cette page.
docs/_progress.md              Journal des étapes.
tests/                         pytest. Pas de réseau.
.github/CODEOWNERS             @achrafS133 seulement.
.github/ISSUE_TEMPLATE/        Modèle de ticket minimal.
.github/PULL_REQUEST_TEMPLATE.md
```

## Pile technique

Épinglée dans `requirements.txt` : numpy 2.4.6, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, streamlit 1.67.0, requests 2.34.2, pytest 9.2.0, fpdf2 2.9.0, jupyter 1.1.1, ipykernel 7.4.0.

Le HTML du notebook mentionne scikit-learn 1.4. Cet environnement a installé 1.9.1. L'écart de boosting entre `cv_metrics.csv` et l'export plat n'a pas été revérifié sous 1.4. Le paquet `openai` n'est pas une dépendance. NVIDIA utilise `requests`.

## Contexte et vision

Le profil public de H&S Group est l'article [Anatomie d'une machine à acquisitions](https://www.challenge.ma/hs-group-anatomie-dune-machine-a-acquisitions-320559/). Ce dépôt lit cette page comme le contexte d'une logique Build & Run : construire l'actif industriel, puis le faire tourner. OpenAudit-HNS est la brique opérer-et-optimiser de cette lecture. Il classe les dérives d'énergie pour que le temps d'exploitation aille aux scores les plus hauts. Aucun chiffre de l'article n'est repris ici. Ces chiffres sont **not verified** dans `docs/_facts.json`.

Les CSV de ce dépôt sont synthétiques. La cible est simulée. Ils ne sont pas un export d'usine.

### Hypothèses à valider avec SOUBAI Zakaria

1. Les trois contrôles de `docs/AUDIT_PLAYBOOK.md` correspondent à la façon dont un ingénieur process ouvre un shift.
2. Un budget du lundi de 60 audits est une taille d'équipe réaliste. La précision à 60 audits de cette page est un calcul sur des lignes hors pli passées.
3. Les mots Scored, Flagged, Under review, Confirmed et Dismissed correspondent à l'atelier. Confirmed et Dismissed ne sont pas stockés.
4. Classer la tête de liste est le bon usage d'une équipe limitée. La règle 0,5 est le contrat de soumission. Elle n'a pas été recherchée.
5. `ligne_A`, `ligne_B` et `ligne_C` sont les bons noms pour un brief.
6. Placer OpenAudit dans la lecture Build & Run ci-dessus est le bon pitch pour ce challenge.
7. Les contrôles recommandés dans `agent/tools.py` (`ACTIONS`) sont un langage process acceptable. Ce sont des heuristiques, pas des coefficients.

## Perspective : des scores batch classés vers l'automatisation temps réel (non livré)

**Perspective (non livré).** Cette section est une vision prospective. Elle ne décrit pas le code du dépôt aujourd'hui.

OpenAudit-HNS est aujourd'hui **batch** : entraînement sur `energy_shifts_train.csv`, score du fichier d'évaluation, classement dans `submission.csv`, relecture dans l'application Streamlit (port 8501), et agent qui interroge des lignes de ce fichier (port 8502). Il n'y a pas de flux de tags en direct, pas de bus de messages, pas de connecteur OPC/SCADA dans ce dépôt. Le modèle de langue achemine les outils et reformule les réponses ; il ne calcule ni score ni rang.

Le suivi industriel évolue souvent d'une **revue périodique des shifts** vers une **triage pilotée par les événements** : ingérer les signaux à l'arrivée, appliquer règles ou modèles, et remonter les exceptions tandis qu'une personne confirme ou écarte. Ce projet est la couche de **classement et d'explicabilité** sur des fichiers de shifts figés : probabilités calibrées, priorité d'audit, explications déterministes, et drapeaux humains sur les devis. Une étape plausible — hors de ce dépôt — serait l'ingestion temps réel, des portes de règles et des points HITL qui réutilisent les mêmes outils de score et d'explication sur chaque nouvelle fenêtre, sans retirer la personne de la décision.

Cette trajectoire reprend les risques déjà nommés dans le challenge : CSV **synthétiques**, cible **simulée**, dérive du modèle sur données usine **not verified** ici. Des alertes plus rapides n'aident que si les contrôles métier restent fiables. **SOUBAI Zakaria** cadre les dérives, les priorités d'audit et le vocabulaire du chemin humain ; le playbook `docs/AUDIT_PLAYBOOK.md` reste des **heuristiques à valider avec lui**, pas une sortie du modèle. Associer classement batch et automatisation temps réel est complémentaire : le ML cible où regarder ; l'ingénierie process décide quoi arrêter, corriger ou écarter en atelier.

### Architecture de référence (travail antérieur — plateforme campus temps réel, ER-RAHOUTI Achraf)

**Non livré dans [openaudit-hns-](https://github.com/achrafS133/openaudit-hns-).** Une plateforme **smart campus** distincte issue du travail antérieur (Master SDIA, UM6P / UMI) : jumeau numérique, chaîne MLOps bout en bout et **ingestion IoT temps réel**. Le texte machine du seul PDF nommé (export image) est **not verified** ici ; les termes d'architecture ci-dessous sont détaillés dans `docs/REALTIME_ARCHITECTURE_BRIDGE.md` à partir d'un export texte lisible (`main.pdf`), **identité byte à byte avec le PDF nommé non vérifiée**, et intitulés de sections (*Introduction Générale*, *Chapitre 2 — État de l'Art*, *Chapitre 3 — Architecture*).

| Stack temps réel (rapport antérieur) | Dans ce dépôt aujourd'hui |
| --- | --- |
| MQTT, EMQX, Apache Kafka, Medallion (Bronze/Silver/Gold), PySpark, MinIO | Absent (pas de stack streaming dans `requirements.txt`) |
| LightGBM, Isolation Forest, MLflow, serving FastAPI | Absent (régression logistique **calibrée** sur CSV de shifts) |
| Prometheus, Grafana, Power BI, portail React, assistant RAG LangGraph | Absent (Streamlit 8501, agent 8502, Ollama/NVIDIA/règles) |
| Décideurs et équipes ops via BI / Command Center | Auditeur humain sur `submission.csv` classé |

Un complément plausible — pas une fusion aujourd'hui — raccorderait l'**ingestion événementielle** (Kafka/MQTT dans ce design antérieur) au **même contrat de classement et d'explication** qu'OpenAudit livre déjà : rafraîchir les scores à chaque fenêtre de shift, router les exceptions via un **humain dans la boucle** (confirmer/écarter), et garder **SOUBAI Zakaria** comme valideur du langage atelier. Schéma : `docs/diagrams/realtime-openaudit-bridge.mmd`.

## Inspirations de conception

Seules les techniques réellement implémentées :

- Évaluation d'abord par le rang. Précision, rappel et lift à 5 %, 10 % et 20 % de chaque fenêtre de test, plus le NDCG aux mêmes coupures (`src/ranking.py`).
- Scores calibrés. Calibration sigmoïde à 3 plis internes, et score de Brier dans le tableau de CV (`src/model.py`).

Pas de logos. Pas d'endossement de fournisseur. Le client NVIDIA est un adaptateur HTTP optionnel. Ce n'est pas un partenariat.

La forme d'écriture de cette page suit [SECOND_BRAIN](https://github.com/achrafS133/SECOND_BRAIN). Ce dépôt est une référence de style, pas une dépendance.

## Feuille de route

| Élément | État |
| --- | --- |
| Soumission logistique calibrée, CV par jours, règle 0,5 | Livré |
| NDCG, courbe de capacité, part par ligne, explications de shift | Livré |
| Application Streamlit (8501) et tableau de bord agent (8502) | Livré |
| Ollama, NVIDIA optionnel, repli règles | Livré |
| Tests sans réseau (68 réussites) | Livré |
| README bilingue, licence MIT, citation, code owners | Livré |
| Bannière, aperçu social, SVG d'architecture sous `docs/img/` | Livré (étape 5) |
| `docs/MODEL_CARD.md`, `docs/DATA_CARD.md` | Livré |
| GitHub Actions CI sur `main` | Livré. Pas de badge shields.io |
| Captures d'écran app/agent sous `docs/img/` | Non capturées |
| Compilation Mermaid avec `mmdc` | not verified |
| Export cloud Eraser | Bloqué : limite de fichiers. DSL + SVG commités |
| Ingestion temps réel, portes de règles, HITL sur signaux live (complément du batch) | Prévu. Perspective seulement. Absent du dépôt. |
| Dossier de pitch | Prévu. Étape 6 |
| QA finale, tag | Prévu. Étape 7. Non commencé |

## Auteurs et rôles

| Nom | Rôle | Possède | Liens |
| --- | --- | --- | --- |
| ER-RAHOUTI Achraf | AI / Data Engineer | pipeline de données, modèle de score, agent LLM, application Streamlit, tests | [LinkedIn](https://www.linkedin.com/in/achraf-errahouti/) · [GitHub](https://github.com/achrafS133) |
| SOUBAI Zakaria | Process Engineer \| Industrial Engineering | cadrage process et domaine, définition des dérives énergétiques et des priorités d'audit, cas d'usage opérationnels, validation de la logique d'audit et du flux humain dans la boucle | [LinkedIn](https://www.linkedin.com/in/soubai-zakaria/) · [GitHub](https://github.com/zsoubai-eng) |

## Contribution et licence

Voir [CONTRIBUTING.md](CONTRIBUTING.md). Licence : [MIT](LICENSE). Copyright 2026 ER-RAHOUTI Achraf et SOUBAI Zakaria.

Métadonnées de citation : [CITATION.cff](CITATION.cff). Propriétaires de code : `.github/CODEOWNERS` ne liste que `@achrafS133`.

## Références

- Dépôt : [https://github.com/achrafS133/openaudit-hns-](https://github.com/achrafS133/openaudit-hns-)
- Article H&S Group utilisé comme contexte Build & Run : [https://www.challenge.ma/hs-group-anatomie-dune-machine-a-acquisitions-320559/](https://www.challenge.ma/hs-group-anatomie-dune-machine-a-acquisitions-320559/)
- Référence de style du README : [https://github.com/achrafS133/SECOND_BRAIN](https://github.com/achrafS133/SECOND_BRAIN)
- ER-RAHOUTI Achraf : [https://www.linkedin.com/in/achraf-errahouti/](https://www.linkedin.com/in/achraf-errahouti/) · [https://github.com/achrafS133](https://github.com/achrafS133)
- SOUBAI Zakaria : [https://www.linkedin.com/in/soubai-zakaria/](https://www.linkedin.com/in/soubai-zakaria/) · [https://github.com/zsoubai-eng](https://github.com/zsoubai-eng)
- Énoncé de la cible et de la décision humaine : `solution.ipynb`
- Tables de métriques : `cv_metrics.csv`, `reports/cv_metrics_flat.csv`
- Comparaison des fournisseurs : `reports/agent_eval_providers.md`

Construit par un ingénieur data/IA et un ingénieur process : là où le ML rencontre l'atelier.

La ligne de clôture anglaise, inchangée : Built by a data/AI engineer and a process engineer: where ML meets the shop floor.
