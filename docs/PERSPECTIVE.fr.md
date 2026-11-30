# Perspective : des scores batch classés vers l'automatisation temps réel (non livré)

**Perspective (non livré).** Ce document est une vision prospective. Il ne décrit pas le code de ce dépôt aujourd'hui.

## Chemin batch livré aujourd'hui

OpenAudit-HNS est **batch** : entraînement sur `energy_shifts_train.csv`, score du fichier d'évaluation, classement dans `submission.csv`, relecture dans l'application Streamlit (port **8501**), et agent qui interroge des lignes de ce fichier (port **8502**). Il n'y a pas de flux de tags en direct, pas de bus de messages, pas de connecteur OPC/SCADA dans ce dépôt. Le modèle de langue achemine les outils et reformule les réponses ; il ne calcule ni score ni rang.

## Vision prospective (non livré)

Le suivi industriel évolue souvent d'une **revue périodique des shifts** vers une **triage pilotée par les événements** : ingérer les signaux à l'arrivée, appliquer règles ou modèles, et remonter les exceptions tandis qu'une personne confirme ou écarte. Ce projet est la couche de **classement et d'explicabilité** sur des fichiers de shifts figés : probabilités calibrées, priorité d'audit, explications déterministes, et drapeaux humains sur les devis.

Une étape plausible — hors de ce dépôt — inclut l'**ingestion temps réel**, des **portes de règles** et des **points HITL sur signaux live**. Ces points réutiliseraient les mêmes outils de score et d'explication sur chaque nouvelle fenêtre, sans retirer la personne de la décision.

Les CSV de ce challenge sont **synthétiques** et la cible est **simulée**. Le comportement du modèle sur des données usine réelles est hors périmètre ici. Des alertes plus rapides n'aident que si les contrôles métier restent fiables. **SOUBAI Zakaria** cadre les dérives, les priorités d'audit et le vocabulaire du chemin humain ; `docs/AUDIT_PLAYBOOK.md` reste des **heuristiques à valider avec lui**, pas une sortie du modèle. Associer classement batch et automatisation temps réel est complémentaire : le ML cible où regarder ; l'ingénierie process décide quoi arrêter, corriger ou écarter en atelier.

## Travail antérieur smart campus distinct (hors de ce dépôt)

[ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/) a travaillé sur un projet **smart campus énergie** distinct, dans un cadre académique antérieur. Il **ne fait pas partie** de [openaudit-hns-](https://github.com/achrafS133/openaudit-hns-) et **n'est pas livré** ici. Cette documentation publique ne reproduit pas les détails d'architecture, figures ou texte de rapport de ce projet.

Un complément plausible — pas une fusion aujourd'hui — raccorderait une **ingestion événementielle** au **même contrat de classement et d'explication** qu'OpenAudit livre déjà : rafraîchir les scores à chaque fenêtre de shift, router les exceptions via un **humain dans la boucle** (confirmer/écarter), et garder **SOUBAI Zakaria** comme valideur du langage atelier.

English: [PERSPECTIVE.md](PERSPECTIVE.md).