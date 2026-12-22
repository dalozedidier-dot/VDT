# Temporalisation — diagnostic modal et transfert interventionnel

Résultats synthétiques, étape exploratoire du 22 décembre 2026. Aucune validation indépendante de la physique du modèle. Voir protocole.md (fixé avant exécution). Les archives contiennent le code effectivement utilisé, les CSV, les réponses simulées et les dépendances locales historiques.

## Reproduction
Depuis ce dossier, avec Python 3, numpy, pandas, scipy et scikit-learn :

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python test_interventions.py ../../TOH5/alignement
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python test_interventions.py sources D
```

Sur GitHub, exécuter d'abord alignement.py dans ../../TOH5/alignement afin de régénérer alignement_donnees.npz et utiliser ce dossier comme dépendance. Le NPZ historique et les journaux ne sont pas déposés ; le diagnostic CCA réutilise ce jeu d'alignement. Les autres 128 états sont nouveaux. Les résultats d'horloge comparent la même trajectoire sous deux horloges discrètes; l'invariance découle algébriquement du rapport et n'est pas une simulation indépendante. Les deux modèles reçoivent l'état exact et la carte nominale du saut. La référence et le prédicteur physique utilisent les mêmes équations, des tirages indépendants entre eux et des pas différents : la faible erreur du second n'est qu'un contrôle numérique positif. Les réponses sont des différences finies symétriques (±0,25), pas des dérivées infinitésimales. Le bootstrap par état ne couvre pas l'incertitude du mécanisme, de l'apprentissage ni l'erreur Monte-Carlo de référence. Les modèles ne sont pas comparés à budget égal et le transfert ne concerne que le mélange gaussien appris. La persistance est un contrôle simple, pas un modèle causal concurrent ajusté.

Le contrôle D nominal est sur un nouvel échantillon de 96 trajectoires avec prior discret uniforme (.05,.2,.35), valeur génératrice .05, bruit de lecture .05, fenêtre courte et 3072 particules. Sa moyenne postérieure .1362 est déjà biaisée vers le haut, même sans mauvaise spécification. Le bootstrap quantifie la moyenne sur trajectoires conditionnellement à l'algorithme et à la graine, pas la couverture de D. Les scénarios historiques n'utilisent pas les mêmes trajectoires ni les mêmes graines ; aucune attribution causale du biais à la seule erreur fonctionnelle n'est possible. Un test apparié, des observations plus longues, une estimation continue et une calibration sont nécessaires.

Les résultats soutiennent la distinction entre prévision observationnelle et transfert après intervention, pas une identification causale indépendante ni une preuve de l'hypothèse cosmologique. Aucun test de reconfiguration endogène par l'histoire d'activité n'est réalisé ici. Voir [l'étape suivante](../endogene/README.md) et [les intitulés CCA corrigés](../endogene/cca_intitules_corriges.csv). Les colonnes r_sum et r_diff concernent le score canonique côté vérité, et non le score latent estimé.
