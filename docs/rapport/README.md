# Rapport OpenAudit-HNS (challenge binôme)

Rapport professionnel du prototype **OpenAudit-HNS** - Dislog / DMD Mission Control, détection et **classement** des dérives énergétiques. Public : jury H&S, encadrants, partenaires process.

| Fichier | Rôle |
| --- | --- |
| [RAPPORT_OPENAUDIT.md](RAPPORT_OPENAUDIT.md) | Source Markdown (FR), chiffres alignés sur `docs/_internal/_facts.json` |
| [RAPPORT_OPENAUDIT.pdf](RAPPORT_OPENAUDIT.pdf) | Export PDF (généré localement, optionnel dans git) |

## Page de garde (PDF)

Portrait, nom, rôle et QR LinkedIn pour ER-RAHOUTI Achraf et SOUBAI Zakaria. Par défaut : avatars AR / ZS + QR sous [assets/](assets/). Photos réelles : voir [assets/README.md](assets/README.md).

## Générer le PDF

```powershell
.\.venv\Scripts\python.exe scripts\build_rapport.py
```

1. **Pandoc** + **XeLaTeX** si installés (meilleure mise en page).
2. Sinon **fpdf2** (déjà dans `requirements.txt`) - mise en page Mission Control ; couverture sans `**` ni astérisques Markdown.

Le dépôt versionne le **Markdown** et les images sous `docs/img/`. Le PDF n’est requis que pour diffusion papier ; les tests CI vérifient les liens du `.md`, pas la présence du PDF.

## Auteurs

- [ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/) - pipeline données, modèle, agent, application Streamlit, tests.
- [SOUBAI Zakaria](https://www.linkedin.com/in/soubai-zakaria/) - cadrage process, priorités d’audit, playbook terrain, page gains illustrative.

Dépôt : [github.com/achrafS133/openaudit-hns-](https://github.com/achrafS133/openaudit-hns-)