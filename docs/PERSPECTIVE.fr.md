# Perspective : des scores batch classés vers l'automatisation temps réel (non livré)

**Perspective (non livré).** Ce document est une vision prospective. Il ne décrit pas le code de ce dépôt aujourd'hui.

## Chemin batch livré aujourd'hui

OpenAudit-HNS est **batch** : entraînement sur `energy_shifts_train.csv`, score du fichier d'évaluation, classement dans `submission.csv`, relecture dans l'application Streamlit (port **8501**), et agent qui interroge des lignes de ce fichier (port **8502**). Il n'y a pas de flux de tags en direct, pas de bus de messages, pas de connecteur OPC/SCADA dans ce dépôt. Le modèle de langue achemine les outils et reformule les réponses ; il ne calcule ni score ni rang.

## Vision prospective (non livré)

Le suivi industriel évolue souvent d'une **revue périodique des shifts** vers une **triage pilotée par les événements** : ingérer les signaux à l'arrivée, appliquer règles ou modèles, et remonter les exceptions tandis qu'une personne confirme ou écarte. Ce projet est la couche de **classement et d'explicabilité** sur des fichiers de shifts figés : probabilités calibrées, priorité d'audit, explications déterministes, et drapeaux humains sur les devis.

Une étape plausible — hors de ce dépôt — inclut l'**ingestion temps réel**, des **portes de règles** et des **points HITL sur signaux live**. Ces points réutiliseraient les mêmes outils de score et d'explication sur chaque nouvelle fenêtre, sans retirer la personne de la décision.

Les CSV de ce challenge sont **synthétiques** et la cible est **simulée**. Le comportement du modèle sur des données usine réelles est hors périmètre ici. Des alertes plus rapides n'aident que si les contrôles métier restent fiables. **SOUBAI Zakaria** cadre les dérives, les priorités d'audit et le vocabulaire du chemin humain ; `docs/AUDIT_PLAYBOOK.md` reste des **heuristiques à valider avec lui**, pas une sortie du modèle. Associer classement batch et automatisation temps réel est complémentaire : le ML cible où regarder ; l'ingénierie process décide quoi arrêter, corriger ou écarter en atelier.

## Automatisation locale (non livré)

Rien de ce qui suit n'est implémenté aujourd'hui. C'est une **perspective** sur la façon dont le chemin batch de ce dépôt pourrait être plus simple à relancer en local, sans changer ce que fait le modèle ni retirer la personne de la boucle.

- **Re-scoring planifié.** Un petit travail planifié — une cible `Makefile`, une entrée `cron` sous Linux/macOS, ou une tâche du Planificateur de tâches Windows — pourrait relancer le scoring puis `scripts/validate_submission.py` à chaque arrivée d'un nouveau fichier de shifts. La sortie reste le même contrat `submission.csv` (`sample_id`, `score`, `rank`, `prediction`) ; la planification décide seulement *quand* le batch existant s'exécute, jamais *ce qu'*il calcule.
- **Lancement local en une commande.** L'application (port **8501**) et le tableau de bord agent (port **8502**) pourraient être empaquetés avec **Docker** pour qu'un relecteur démarre tout avec une seule commande sur sa machine. C'est une simple commodité d'empaquetage autour du code actuel.
- **Toujours un humain dans la boucle.** Toute exécution planifiée ou conteneurisée ne ferait toujours que *classer et expliquer*. Une personne lit le classement, confirme ou écarte chaque shift signalé, et **SOUBAI Zakaria** valide le vocabulaire atelier. Le modèle de langue continue d'acheminer les outils et de reformuler ; les outils Python déterministes calculent chaque score, rang et nombre.

## Déploiement cloud (non livré, illustratif)

Également une **perspective seulement**, et **non livré**. Si ce projet quittait un jour un poste local, le *même pipeline batch et les mêmes surfaces Streamlit* pourraient tourner sur un **runtime de conteneurs managé** plutôt que des processus locaux, avec les CSV d'entrée et `submission.csv` conservés en **stockage objet** et un re-scoring déclenché selon une planification.

À titre d'**illustration générique** — ni conception engagée, ni dérivée d'un autre projet — un cloud de ce type (par exemple GCP) pourrait utiliser un hôte de conteneurs managé comme **Cloud Run** pour les surfaces app et agent, et **Cloud Storage** pour les fichiers d'entrée et `submission.csv`. Ces noms ne sont que des exemples courants des deux briques génériques (un runtime de conteneurs et un stockage objet) ; tout cloud équivalent conviendrait, et rien ici n'est construit ni configuré.

Ce qui ne changerait **pas** :

- Les données sont **synthétiques** et la cible est **simulée**. Il n'y a **aucune intégration usine réelle**, pas de flux de tags live, et aucune connexion aux systèmes de contrôle.
- Il n'y a **aucun arrêt de ligne automatique**. Le système classe et explique ; une **personne décide** quoi auditer, arrêter, corriger ou écarter.
- Le modèle de langue n'achemine et ne reformule toujours que ; les outils Python déterministes calculent toujours chaque nombre ; **SOUBAI Zakaria** valide toujours le vocabulaire d'audit.

## Données temps réel (perspective, non livré)

Également une **perspective seulement**, et **non livré** — rien ici n'est implémenté aujourd'hui. C'est le chemin **batch** actuel étendu conceptuellement aux données événementielles, avec uniquement des briques **génériques et neutres**. Aucun produit, aucune pile ni aucune topologie spécifique n'est sous-entendu.

Le flux générique, dessiné dans [`docs/img/realtime_perspective_dark.svg`](img/realtime_perspective_dark.svg) (source Mermaid [`docs/diagrams/realtime-perspective.mmd`](diagrams/realtime-perspective.mmd) ; DSL Eraser [`docs/diagrams/realtime_perspective.eraser`](diagrams/realtime_perspective.eraser)) :

![Perspective temps réel OpenAudit — flux générique, non livré (rendu Eraser)](img/realtime_perspective_eraser.png)

*Rendu Eraser (générique, perspective / non livré) du même flux — [`docs/img/realtime_perspective_eraser.png`](img/realtime_perspective_eraser.png), généré depuis le DSL Eraser [`docs/diagrams/realtime_perspective.eraser`](diagrams/realtime_perspective.eraser) ([workspace](https://app.eraser.io/workspace/NZV89msO10kMmA21q9g1)).*

- **De nouveaux signaux de shift arrivent dans le temps** via une *source d'événements / flux de shifts* générique.
- Une *ingestion de flux / file de messages* générique met ces événements en tampon.
- Un *processeur de flux* générique construit le **même schéma de ligne de features** que le modèle batch utilise déjà : `consumption_gap_pct`, `idle_time_pct`, `load_variability_pct`, `segment`.
- Le **même contrat de score + classement calibré** qu'OpenAudit livre déjà (`src/model.py`) score chaque nouvelle fenêtre vers un classement rafraîchi au format `submission.csv` (`sample_id`, `score`, `rank`, `prediction`).
- Un *service de modèle/score* générique plus les **outils d'explication déterministes** (les outils de l'agent) restituent le résultat ; comme partout ailleurs, le **modèle de langue ne fait qu'acheminer et reformuler**, et Python calcule chaque nombre.
- Les résultats s'affichent dans l'**application Streamlit existante (8501)** / l'**agent (8502)** ou tout tableau de bord générique.
- L'**humain reste dans la boucle** : une personne confirme ou écarte chaque fenêtre signalée. Il n'y a **aucun arrêt de ligne automatique** — une personne décide.
- Optionnellement, le même pipeline pourrait tourner sur un **runtime cloud** générique (un service de conteneurs managé plus un stockage objet ; GCP cité uniquement comme illustration courante, cohérent avec la section *Déploiement cloud* ci-dessus).

Comme dans le reste de ce document, les données sont **synthétiques**, la cible est **simulée**, il n'y a **aucune intégration usine réelle**, et **rien de tout cela n'est implémenté aujourd'hui**.

## Travail antérieur smart campus distinct (hors de ce dépôt)

[ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/) a travaillé sur un projet **smart campus énergie** distinct, dans un cadre académique antérieur. Il **ne fait pas partie** de [openaudit-hns-](https://github.com/achrafS133/openaudit-hns-) et **n'est pas livré** ici. Cette documentation publique ne reproduit pas les détails d'architecture, figures ou texte de rapport de ce projet.

Un complément plausible — pas une fusion aujourd'hui — raccorderait une **ingestion événementielle** au **même contrat de classement et d'explication** qu'OpenAudit livre déjà : rafraîchir les scores à chaque fenêtre de shift, router les exceptions via un **humain dans la boucle** (confirmer/écarter), et garder **SOUBAI Zakaria** comme valideur du langage atelier.

English: [PERSPECTIVE.md](PERSPECTIVE.md).