# Que reste-t-il après le retour apparent de la trypsine ?

**La réponse simulée conserve de petits écarts après rinçage. Au seuil de 20 µM, aucun ne modifie la classification dans les conditions examinées.** Le test de prévision sur les trois parcours expérimentaux porte sur la fin des paliers. Seule la simulation permet ici de comparer des futurs après un retour apparent.

## Le comparateur cinétique

Le [dépôt 4TU de Kriukov et collègues](https://doi.org/10.4121/0ef4bcb9-09e0-4a74-9fa1-21d467f951f4) contient le code MATLAB de la figure supplémentaire 12B. Le [calcul indépendant](mecanisme.py) résout les six bilans algébriques, reconstruit les 21 espèces et actualise les totaux toutes les secondes. La dilution est intégrée analytiquement et la catalyse par Runge-Kutta d’ordre quatre en temps transformé. Le script d’origine utilise fsolve et ode23tb. La comparaison porte sur les équations et les prévisions. Le code MATLAB lui-même n’a pas été exécuté.

Dans cette configuration, le calcium, le lanthane et l’inhibiteur STI sont absents au départ et à l’entrée. Leurs concentrations restent donc nulles et le système se réduit à la branche du néodyme. Pour les trois parcours, on conserve le temps de séjour de 60/13 min, l’alimentation en trypsine de 1 µM et la chronologie de la variante 0 du [tableau expérimental](../15_Enzymes/previsions.csv). Les colonnes de départ n0 et x0 sont en µM. La prévision est la moyenne des 300 dernières valeurs simulées avant la fin de chaque palier.

Sur les [35 paliers](trajectoires.csv), la différence maximale entre les deux prévisions de trypsine totale est de 9,45 × 10⁻⁹ µM. Cette précision décrit l’accord numérique entre deux solveurs. Elle ne donne aucune indication sur l’erreur vis-à-vis des mesures. Les constantes de liaison instantanée du modèle 12B ne permettent pas de déterminer toutes les vitesses inverses ni d’établir le bilan thermodynamique intégral.

### Une anomalie dans le bilan du calcium

Dans SupplementaryFig12Bcompsqeq.m, le bilan du calcium compte une fois CaTgCa et deux fois CaTgNd. Avec les espèces définies dans ce même fichier, le comptage des atomes conduit à deux fois CaTgCa et une fois CaTgNd. La transcription conserve les coefficients publiés pour permettre leur vérification. La différence est nulle sans calcium. Avant d’étendre le calcul aux mélanges, cette convention doit être clarifiée avec les auteurs. Le test numérique sur des valeurs fictives expose la différence de comptage.

### Prévisions sur séries réservées

Chaque parcours est réservé à tour de rôle. Standardisation et régression logistique sont ajustées sur les deux autres. La référence reçoit la prévision mécaniste, le néodyme et la trypsine initiaux simulés, la consigne et la durée. Le trypsinogène initial est déterminé par conservation. Le modèle enrichi reçoit en plus la couverture calculée dans l’étude antérieure sur cinq doses. Les 33 paliers évaluables sont répartis en 9, 9 et 15 observations. Les deux autres restent dans la chronologie.

| Seuil de trypsine | Gain de Brier moyen à poids égal par série |
|---|---:|
| 15 µM | −0,002818 |
| 20 µM | −0,001857 |
| 25 µM | −0,001539 |
| 30 µM | −0,000828 |

Un gain positif favoriserait la couverture. À 20 µM, les [trois gains](brier.csv) valent −0,006357, +0,000696 et +0,000092. Le résultat moyen dépend beaucoup de la montée. Les colonnes full et reduced utilisent les mêmes variables initiales recalculées et diffèrent par le solveur de la prévision. Il s’agit d’une réanalyse des mêmes séries, sans nouvelle validation expérimentale.

## Après la première exposition

La [simulation de retour](retour.py) utilise la réduction vérifiée et l’alimentation de 5 µM du scénario 12B. Le témoin reste à son équilibre initial sans néodyme. L’autre préparation reçoit 1 mM de néodyme pendant 30 minutes puis un rinçage de 30, 60, 90 ou 120 minutes. Les deux durées les plus longues, comme celle de 60 minutes, constituent des extensions exploratoires.

Pour chacun des 51 temps de séjour, le retour est jugé sur les cinq dernières minutes. La trypsine doit rester à moins de 1 µM de 5 µM, avec une dérive absolue maximale de 0,1 µM par minute. La simulation compare ensuite six doses de néodyme de 0,2 à 1,2 mM, par pas de 0,2 mM. La réponse est le minimum de trypsine totale sur les cinq dernières minutes d’une exposition de 30 minutes, borne finale comprise. Le tableau distingue le témoin, la préparation rincée et une copie de cette préparation dont le néodyme total a été artificiellement annulé.

| Rinçage | Temps de séjour admissibles | Comparaisons | Changements à 20 µM | Écart maximal absolu en µM |
|---|---:|---:|---:|---:|
| 30 min | 9 | 54 | 0 | 0,0110 |
| 60 min | 27 | 162 | 0 | 0,2351 |
| 90 min | 45 | 270 | 0 | 0,7067 |
| 120 min | 51 | 306 | 0 | 0,1727 |

Ces lignes portent sur des groupes différents. Sur les neuf temps de séjour communs, pour une nouvelle dose de 1 mM, l’écart maximal passe de 0,000883 µM après 30 minutes à moins de 0,000001 µM après 60 minutes. Les comparaisons réutilisent des états simulés et ne représentent pas des réplications indépendantes.

Après 90 minutes, à 1,2 mM, deux cas illustrent la sensibilité au choix du seuil. Pour un séjour de 8,8 minutes, la réponse passe de 24,995 à 25,047 µM. Pour 9,8 minutes, elle passe de 29,766 à 30,020 µM. Les deux franchissements persistent quand le néodyme résiduel est annulé. La trypsine initiale reste cependant différente du témoin. Une tolérance de retour de 0,1 µM exclut ces deux cas. À état complet et entrées identiques, ce modèle déterministe donne une trajectoire identique.

[Les 1 224 comparaisons](panel_retour.csv) · [Les 48 combinaisons de durées, tolérances et seuils](sensibilite_retour.csv)

## Actine et intégrines

La [figure 5 de Kong et collègues](https://pmc.ncbi.nlm.nih.gov/articles/PMC3615084/) rapporte environ 40 % et 90 % de liaisons dans la classe longue après des histoires différentes. La figure S3B du supplément, page 5, donne des proportions de survie lues approximativement à 0,78 puis 0,75 ou 0,76. Il s’agit de moyennes graphiques. La copie locale du supplément a pour SHA-256 549541ddd30307b7aaa33b3267719dd566b23b70c05784c576ee989a3f4286e1. La nouvelle requête au serveur de l’éditeur a échoué et n’a pas permis de recouper cette copie.

Si les populations initiales sont comparables et si la classe de chaque liaison reste fixe, les fractions initiales minimales de liaisons courtes à la première condition et longues à la seconde ne peuvent dépasser ensemble 1. La [marge calculée](selection_agregee.csv) vaut donc s₂ × 0,90 + s₁ × 0,60 − 1. Elle est comprise entre 0,143 et 0,152 avec ces lectures. Si chacune des quatre proportions favorables à cette contradiction est abaissée simultanément de 4,88 à 5,18 points selon le scénario, la marge s’annule. Cette sensibilité déterministe ne fournit ni intervalle statistique ni preuve d’un changement individuel. Les fractions de classes reposent elles-mêmes sur une estimation.

L’[article sur l’actine](https://pmc.ncbi.nlm.nih.gov/articles/PMC6398476/) discute explicitement le biais de sélection avant la mesure. Aucune table exploitable reliant l’ensemble des liaisons initiales aux pertes, ruptures et censures n’a été identifiée dans les sources consultées. Le [test individuel](../15_Enzymes/selection.py) reste donc ouvert. Il faudrait des identifiants par liaison et par répétition, le groupe initial, la survie à la préparation, le temps observé et la distinction entre censure et rupture.

## Reproduction

Depuis ce dossier, avec Python 3.12, exécuter les commandes suivantes. Le dernier argument est facultatif. Il active la vérification des six fichiers MATLAB dans l’archive 4TU originale. Le contrôle automatique recalcule les cinq tableaux à partir des entrées déjà publiées. Pour repartir du projet Origin, consulter aussi la [réplication expérimentale](../15_Enzymes/LIRE.md).

~~~sh
python -m pip install -r ../15_Enzymes/requirements.txt
python -m unittest -v
python verifier.py
python verifier.py chemin/vers/enz.zip
~~~
