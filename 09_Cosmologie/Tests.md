# Contrôle géométrique et rôle de l’histoire

Les [mesures de DESI DR2 diffusées par Cobaya](https://github.com/CobayaSampler/bao_data/tree/bb0c1c9009dc76d1391300e169e8df38fd1096db/desi_bao_dr2) sont conservées dans `bao/`. Le calcul utilise les douze mesures anisotropes de la série ALL GCcomb. La distance isotrope à z = 0,295 ne fournit pas les deux composantes nécessaires. À z = 2,33, leur ordre change. Le programme réordonne les deux axes de la covariance selon les libellés.

Dans une géométrie FLRW plate, la variation de la distance transverse entre deux décalages vers le rouge est égale à l’intégrale de la distance de Hubble sur cet intervalle, dans les mêmes unités. Pour chaque méthode, la matrice A forme les cinq différences entre variation mesurée et intégrale estimée. La covariance des résidus vaut A C Aᵀ. Aucun paramètre n’est ajusté.

| Méthode | χ² à 5 degrés de liberté | p | p simulée | Faux positifs au seuil de 5 % |
|---|---:|---:|---:|---:|
| Trapèzes | 2,718 | 0,743 | 0,741 | 5,075 % |
| Spline cubique naturelle | 2,373 | 0,795 | 0,794 | 5,046 % |

Les deux méthodes utilisent les mêmes mesures et les mêmes 100 000 tirages gaussiens centrés sous l’hypothèse nulle. En retirant successivement chaque paire de distances et en recalculant les intégrales, on obtient des valeurs p comprises entre 0,423 et 0,949. Ces essais corrélés évaluent la sensibilité du calcul au choix des points.

La précision varie avec la forme du signal. Pour un décalage proportionnel identique sur les cinq intégrales, au seuil de 5 %, le calcul par loi du χ² non centrale donne une puissance de 80 % vers 6,59 % pour les trapèzes et 6,96 % pour la spline. Ces valeurs dépendent du profil choisi et de la covariance supposée fixe. Elles ne bornent pas une contribution cosmologique générale. Dans un modèle plat sans bruit avec Ωₘ = 0,30, le dernier intervalle présente déjà un biais d’intégration de 2,05 % et de 0,35 % respectivement. Les [résultats détaillés](controle.json) couvrent cinq valeurs de Ωₘ entre 0,20 et 0,40.

## Quand le passé renseigne sur une variable présente omise

Dans le [témoin synthétique](scripts/history_check.py), quatre variables normales indépendantes représentent un état X, un cisaillement S, une composante passée P et un bruit E. La trace H vaut 0,8 S + 0,6 P et la cible vaut X + S + β H + E. Pour chacune des cinq valeurs de β, 500 répétitions utilisent les mêmes graines, avec 800 unités pour ajuster les régressions et 400 autres pour les évaluer. Le gain mesure la baisse de l’erreur quadratique moyenne après ajout de H.

À β nul, le gain moyen atteint 0,651 quand S est omis et tombe à −0,0012 quand S est inclus. À β = 0,5, le modèle qui connaît S gagne encore 0,0896, contre −0,0014 après permutation de H. Les [quantiles](histoire.json) décrivent la dispersion entre répétitions. Cette expérience vérifie le comportement du diagnostic sur des données construites. Pour éprouver H2 en cosmologie, il faudra suivre les mêmes domaines dans le temps et réserver des simulations indépendantes pour l’évaluation.

Le contrôle géométrique ne détecte aucun écart significatif aux deux approximations intégrales. Il ne compare ni les trajets des supernovæ à travers les vides (H1), ni les histoires régionales réelles (H2). La contribution éventuelle à l’accélération globale (H3) reste à calculer.

## Reproduction depuis la racine de VDT

Avec NumPy et SciPy installés, les commandes fonctionnent hors ligne.

```bash
python 09_Cosmologie/scripts/bao_test.py
python 09_Cosmologie/scripts/history_check.py
python -m unittest discover -s 09_Cosmologie/scripts -v
```
