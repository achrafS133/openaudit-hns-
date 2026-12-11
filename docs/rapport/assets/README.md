# Assets page de garde (rapport PDF)

| Fichier | Rôle |
| --- | --- |
| `cover_bg.jpg` | Fond de la page de garde : ligne de production bleue (bras robotisés et convoyeur), recadrée au format A4 portrait à partir de l'image fournie par le mainteneur (579×557 px, source et licence **non vérifiées**). Overlay marine à 62 % pour la lisibilité. Le script ne télécharge rien : si le fichier manque, la page garde un fond uni. |
| `photo_achraf.png` | Portrait ER-RAHOUTI Achraf (remplaçable) |
| `photo_zakaria.png` | Portrait SOUBAI Zakaria (remplaçable) |
| `qr_achraf.png` | QR LinkedIn (généré si absent) |
| `qr_zakaria.png` | QR LinkedIn (généré si absent) |
| `hs_group_logos.png` | Grille de logos H&S Group et filiales, fournie par le mainteneur (page de garde). Marques appartenant à leurs détenteurs ; utilisées pour identifier le challenge, sans endossement implicite. |
| `qr_github.png` | QR du dépôt `https://github.com/achrafS133/openaudit-hns-` avec logo GitHub, fourni par le mainteneur (décodage vérifié avec OpenCV : même URL) ; composé sur fond blanc pour être scannable |

Pour mettre vos **photos réelles** : remplacez les PNG par des carrés ~256×256 px (visage centré), gardez les mêmes noms, puis `python scripts/build_rapport.py --fpdf-only`.

Liens officiels : [Achraf](https://www.linkedin.com/in/achraf-errahouti/) · [Zakaria](https://www.linkedin.com/in/soubai-zakaria/)