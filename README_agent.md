# Agent d'audit énergétique

Assistant local pour le sujet Dislog / DMD « Détecter les dérives énergétiques ». Python calcule les chiffres à partir de `submission.csv`. Le modèle local (Ollama, `llama3.2`) choisit un outil et reformule le résultat. Il ne classe pas et n'invente pas de nombre.

Les fichiers sont synthétiques. Le score ne déclenche aucun arrêt : le responsable d'audit décide.

## Lancer

Ollama est optionnel. Sans lui, l'agent répond avec des modèles de phrase et affiche `[mode règles: Ollama indisponible]`.

```bash
ollama serve
ollama pull llama3.2
python -m agent.explain
python -m agent.cli
streamlit run agent/dashboard.py
```

`OLLAMA_MODEL` et `OLLAMA_HOST` changent le modèle et l'adresse (défauts : `llama3.2`, `http://localhost:11434`).

La note HTML est écrite dans `reports/` par l'outil `audit_dashboard`, ou par le bouton du tableau de bord.

## Vérifier

```bash
pytest -q
python -m agent.eval_agent
```

`pytest` ne contacte pas Ollama. Le script d'évaluation pose 10 questions et affiche le taux de réponses ancrées et le taux de bon routage.
