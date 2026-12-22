# TO-H5 : contrôle par état latent générique

Contrôle synthétique du régime D=0,05, sigma=0,05. Le protocole local a été écrit avant les nouveaux calculs, sans préenregistrement indépendant. Les 512 trajectoires réservées dans le contrôle précédent sont réutilisées pour une nouvelle comparaison ; elles ne servent ni à apprendre ni à sélectionner le concurrent. Le réglage du concurrent latent utilise 192 trajectoires d'apprentissage et 96 de validation, nouvelles et spécifiques au régime. Il n'utilise ni états u,v ni cibles débruitées. Les pentes sont estimées par Savitzky-Golay sur les trajectoires d'apprentissage uniquement ; le filtre de test ne regarde pas les observations futures. Le modèle appris est un mélange gaussien conjoint de couples successifs de log-taux, conditionné sur les taux courants (deux variables latentes), avec propagation des niveaux cumulés et vraisemblance gaussienne de mesure. Le meilleur réglage sur validation est quatre composantes et facteur de covariance 1, sélectionné parmi six candidats. Le filtre physique bénéficie des équations exactes du générateur nominal ; les ensembles d'information et les coûts d'apprentissage ne sont donc pas strictement identiques.

## Reproduction

Python 3 ; numpy, pandas, scipy, scikit-learn. Les fichiers base.py, pilote.py et controles.py sont les dépendances du calcul précédent. Les données originales de l'archive de conversation sont dans reference/lot_*.npz. Le dépôt GitHub conserve les scripts et les CSV, pas les NPZ originaux : exécuter d'abord confirmation_lots.py dans ../controles pour régénérer les huit lots. Les prédictions de ces lots servent pour la première graine du filtre physique. Les lots produits dans l'archive originale ou lors d'une nouvelle exécution contiennent observations et prédictions des deux filtres pour chaque graine. Les calculs peuvent être repris par lots en cas d'interruption. Depuis ce dossier :

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TOH5_REFERENCE="$(realpath ../controles)"
 # Pour un nouveau calcul local, partir de lots régénérés dans ../controles.
python latent.py test 0 1
python latent.py test 2 3
python latent.py test 4 5
python latent.py test 6 7
python latent.py stress 0 1
python latent.py summary
```

Les huit lots nominaux sont complets (64 trajectoires chacun, cinq réalisations par filtre) ; les deux lots de stress contiennent 64 trajectoires chacun et deux réalisations par filtre. Plusieurs exécutions ont été interrompues par les limites de temps de l'environnement puis reprises aux graines manquantes, sans exclusion de trajectoire. Les réglages sont déterministes ; les durées sont indicatives, mesurées pendant des exécutions parfois concurrentes, et la première graine physique reprend les mesures de temps de la précédente confirmation. Pas de benchmark à budget égal. Les trois tableaux de synthèse sont tune.csv, comparaison.csv, graines.csv. La RMSE porte sur les niveaux futurs bruités, après les cinq premières fenêtres, à un pas de prévision. Le score est la moyenne des deux gains relatifs de RMSE. Les erreurs quadratiques sont moyennées sur les graines et trajectoires avant calcul de la RMSE (pas un ensemble de prédictions). Les intervalles percentiles à 95 % proviennent de 3000 rééchantillonnages des trajectoires appariées et des indices de réalisations de chaque filtre ; cinq réalisations seulement au nominal, deux en stress ; ils sont descriptifs et non simultanés. La marge de 5 % porte sur le score moyen et non séparément sur chaque canal.

## Résultats

Nominal : gain moyen 2,011 %, intervalle [1,511 ; 2,594] %. Gains séparés 2,649 % (p2) et 1,373 % (p3). Le filtre physique est légèrement meilleur, mais l'intervalle est entièrement inclus dans la marge pratique +/-5 %. Les gains par réalisation vont de 1,772 à 2,175 %. Les RMSE du filtre générique sont 0,060398 / 0,160976 ; physique 0,058798 / 0,158765. Temps d'inférence indicatifs, par réalisation complète : 18,33 s / 38,28 s. Les comparaisons historiques avec AR et ExtraTrees utilisaient la première graine physique : 10,48 % et 7,64 %. En remplaçant celle-ci par la moyenne des erreurs sur cinq graines, on obtient 10,40 % et 7,56 %.

Stress hors famille : les deux taux relatifs sont multipliés respectivement par 1+0,35*tanh(u+v) et 1+0,35*tanh(u-v) dans le générateur, sans réajuster les deux filtres. Sur 128 trajectoires indépendantes, gain moyen -1,083 %, intervalle [-2,388 ; 0,243] %. Le stress n'est pas un test de robustesse universelle ni une preuve d'infériorité statistique ; il établit seulement l'absence de supériorité au seuil retenu dans ce contrôle. Deux graines et un seul changement de forme fonctionnelle.

La comparaison ne montre pas de supériorité pratique de la structure physique sur ce concurrent latent, dans le régime testé. Elle ne réfute pas l'existence des contraintes ni TO-H4, et ne démontre pas qu'aucune structure spécifique n'apporterait un gain substantiel. Ni calibration des paramètres ni analyse de la fidélité de la reconstruction du concurrent, ni démonstration de convergence, ni test physique/cosmologique, ni comparaison à budget égal. L'horloge de référence est toujours exacte. Les données sont synthétiques et la calibration de D reste ouverte.
