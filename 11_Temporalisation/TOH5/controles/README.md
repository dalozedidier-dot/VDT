# Temporalisation organisationnelle — contrôles complémentaires TO-H5

## Reproduction

Python 3, numpy, pandas, scipy et scikit-learn. Versions utilisées : NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Depuis le dossier, avec OPENBLAS_NUM_THREADS=1 et OMP_NUM_THREADS=1 :

```sh
python controles.py resolution
python controles.py sbc
python confirmation_lots.py 0 1
python confirmation_lots.py 2 3
python confirmation_lots.py 4 5
python confirmation_lots.py 6 7
python confirmation_lots.py assemble
python controles.py alpha
```

Les lots NPZ de l'archive originale (non déposés sur GitHub) contiennent les observations et prévisions effectivement calculées et les durées ; l'assemblage peut être relancé sans nouvelle simulation si les huit lots sont disponibles. Sur un clone GitHub, les régénérer d'abord avec confirmation_lots.py. `pilote.py` et `base.py` sont copiés du pilote précédent. `protocole.md` est le plan rédigé avant calcul (pas un préenregistrement indépendant). `pilote_comparaisons.csv` est la référence historique archivée. Le lancement initial de la confirmation en une seule fois a été interrompu par la limite d'exécution de l'environnement ; tous les huit lots ont ensuite été recalculés séparément avec les graines prévues, puis assemblés sans exclusion. Le fichier `confirmation.csv` correspond à cet assemblage complet.

## Résultats et interprétation

- `resolution.csv` : mêmes données que le pilote pour les trois cellules choisies. 1536 particules, pas Euler inchangé ; gains relatifs moyens des RMSE des deux niveaux bruités, IC bootstrap 95% exploratoires. Les poids sont normalisés en log-espace dans la nouvelle implémentation ; le contrôle n'isole donc pas strictement le seul nombre de particules. Oracle D connu : diagnostic avec information supplémentaire, non concurrent équitable. Une seule graine du filtre par cellule ; pas de convergence numérique démontrée.
- `sbc.csv`, `rangs.csv` : même échantillon de 96 trajectoires depuis le prior que le pilote ; rangs/PIT au pas 16, randomisation pour D discret. Prior et modèle générateur identiques au modèle d'inférence discret. Le filtre auxiliaire sélectionne les ancêtres via une vraisemblance prédictive approchée, mélangée à 10% de poids uniformes, puis corrige les poids et la vraisemblance marginale par le facteur d'importance. Comparaison descriptive, pas de test indépendant de calibration. Un PIT non uniforme ne signifie pas automatiquement que toute information sur D est absente. La sous-couverture subsiste ; aucune calibration d'un D continu démontrée.
- `confirmation.csv`, `lot_*.npz` : 512 nouvelles trajectoires, D=.05, sigma=.05, J=.6, alpha=1, amplitude=.05 ; 1536 particules totales, AR gelée du pilote comme référence primaire. Gain 10.48% [9.83,11.17] au seuil fixé de 5%. ExtraTrees secondaire (128 arbres, historique 6, feuille min. 20), choisi sur validation nominale selon MSE : gain 7.64% [7.15,8.14]. Cibles d'entraînement bruitées, même jeu d'apprentissage et validation nominales ; pas de réglage spécifique au régime ni égalisation des budgets. Le gain est la moyenne des deux gains relatifs par canal ; il ne signifie pas un gain de 5% sur chacun. Les temps sont des mesures indicatives sans répétition chronométrique. L'horloge de référence reste exacte. La conclusion ne porte que sur les compétiteurs et le générateur testés ; elle ne prouve pas que le gain est causé spécifiquement par une représentation organisationnelle.
- `alpha.csv` : balayage de la valeur supposée par le filtre (vraie valeur 20, amplitude=.30) sur 64 trajectoires du pilote, 768 particules ; autres paramètres fixes. Gains non monotones, intervalles descriptifs chevauchants, une graine ; aucune sélection d'alpha sur les données de test ni démonstration de régularisation. 

Le contrôle à 1536 particules n'est pas une borne sur la prédiction optimale. Les désavantages résiduels ne démontrent pas une limite informationnelle fondamentale. Aucun résultat expérimental physique ni cosmologique ; la détection des transitions n'a pas été retestée. Le bilan actualisé figure dans le [README TO-H5](../README.md).
