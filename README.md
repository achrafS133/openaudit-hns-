# Dérives énergétiques — prototype Dislog / DMD

Challenge Mission Control : **Détecter les dérives énergétiques**. Données **fictives** ; remplacez les CSV par l’export du Data Lab (mêmes colonnes).

## Installation

```bash
cd "c:\Users\MSI\Desktop\H&S_project"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Données officielles

Dans Mission Control → Data Explorer → export **CSV complet** :

- `data/energy_shifts_train.csv`
- `data/energy_shifts_evaluation.csv`

Sans export, le premier lancement génère des données **compatibles** (démo locale).

Génération manuelle :

```bash
python -m src.data_gen
```

## Démo (pitch)

```bash
streamlit run app.py
```

- Évaluation sur **`energy_shifts_evaluation` uniquement**
- Liste **top N** shifts à auditer
- Formulaire **shift manuel** + garde-fou **validation humaine**

## CLI rapide

```bash
python run_cli.py
```

## Red team (à documenter)

| Cas | Attendu |
|-----|---------|
| Colonne manquante | message d’erreur clair |
| `segment` inconnu | modèle ML tolère (`handle_unknown`) |
| Toutes valeurs à 0 | pas de crash, score bas |

## Binôme

Pas de clé API dans le code. Partagez ce dossier + **Enregistrer sur le serveur** Mission Control.