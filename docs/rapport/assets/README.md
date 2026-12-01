# Assets page de garde (rapport PDF)

| Fichier | Rôle |
| --- | --- |
| `cover_bg.jpg` | Fond industriel (usine / énergie), re-téléchargé par le script s'il manque. Overlay marine à 62 % pour la lisibilité. Source [Unsplash](https://unsplash.com/photos/QBpZGqEMsKg). |
| `photo_achraf.png` | Portrait ER-RAHOUTI Achraf (remplaçable) |
| `photo_zakaria.png` | Portrait SOUBAI Zakaria (remplaçable) |
| `qr_achraf.png` | QR LinkedIn (généré si absent) |
| `qr_zakaria.png` | QR LinkedIn (généré si absent) |

Pour mettre vos **photos réelles** : remplacez les PNG par des carrés ~256×256 px (visage centré), gardez les mêmes noms, puis `python scripts/build_rapport.py --fpdf-only`.

Liens officiels : [Achraf](https://www.linkedin.com/in/achraf-errahouti/) · [Zakaria](https://www.linkedin.com/in/soubai-zakaria/)