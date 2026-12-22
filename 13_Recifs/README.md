# Une couverture antérieure aide-t-elle à prévoir la reprise du corail ?

Les [observations](suivi.csv) proviennent de Michael J. Emslie, [Increasing disturbance frequency undermines coral reef recovery](https://doi.org/10.5281/zenodo.11375985), version 1 du 29 mai 2024, sous licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Le fichier reprend quatre colonnes du tableau « manta tow by reef 2021.csv » de l’archive data.zip. Les 3 472 lignes sont conservées et les valeurs manquantes sont laissées vides. Les analyses suivantes sont propres à VDT.

Pour 498 récifs suivis entre 1983 et 2021, le programme cherche une baisse relative de couverture de 20, 30 ou 40 % sur un an. Il exige une mesure deux ans avant la baisse, juste avant, au moment du constat et à l’échéance retenue. La reprise signifie qu’à cette échéance le récif atteint au moins 80 % du niveau précédant la baisse. Une reprise intermédiaire suivie d’un recul peut échapper à cet indicateur.

Les comparaisons utilisent cinq groupes de récifs. Les observations d’un même récif restent dans le même groupe. La régression logistique de référence connaît l’année, les couvertures avant et après la baisse et la perte relative. La seconde ajoute la couverture mesurée deux ans avant le constat. Pour le seuil de 30 %, le gain au score de Brier atteint 0,00860 à un an sur 125 épisodes, 0,00342 à deux ans sur 124 épisodes et −0,00218 à trois ans sur 104 épisodes. Les échantillons diffèrent avec le suivi disponible. Les [neuf comparaisons](reprise.csv) se recouvrent.

Sur les 112 épisodes disposant des deux suivis, dans 50 récifs, la tendance antérieure améliore légèrement la prévision du déficit à un an, mesuré relativement à la couverture avant la chute. Ce déficit améliore ensuite de 0,05348 le score de prévision du maintien ou du retour au seuil à deux ans. La [dernière comparaison](suite.csv) ajoute au rapport continu de couverture son indicateur de franchissement du seuil. Le gain de 0,00201 renseigne sur la forme du prédicteur. Le seuil étant entièrement déterminé par le rapport, il n’apporte aucune information indépendante.

Ces essais exploratoires se rapprochent de H1, H3 et H7. La baisse observée ne précise ni la cause du choc ni le délai exact de reprise. Le régime est approché par une tendance. Les tests réservent des récifs, sans réserver une catégorie de perturbation. Les données manquantes peuvent sélectionner les épisodes retenus.

Depuis la racine, avec pandas et scikit-learn, lancer « python 13_Recifs/recifs.py --check ».

## Suivi complet
Le [contrôle à cohorte constante](Cohorte.md) compare les mêmes épisodes à un, deux et trois ans. Vérification depuis la racine avec `python 13_Recifs/cohorte.py --check`. Les [180 résultats](cohorte.csv) couvrent trois seuils, trois horizons et vingt répartitions par récif.
