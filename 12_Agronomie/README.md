# La couverture des milieux prédit-elle le classement sur un autre site ?

Les [essais agronomiques agridat](https://vincentarelbundock.github.io/Rdatasets/articles/data.html) sont lus à une [révision fixe](https://github.com/vincentarelbundock/Rdatasets/tree/1dcc2bf5f955cc1224a3e1307256e1fe86b68dae/csv/agridat). Le programme vérifie les empreintes des sept tableaux. Les cinq essais multienvironnements totalisent 22 249 lignes avant filtrage.

Chaque site est retiré entièrement à tour de rôle. Les répétitions disponibles sont moyennées par variété, site et année. Le rendement relatif est rapporté à la moyenne des variétés du même site et de la même année. Les observations de rendement manquantes sont écartées. Une variété doit avoir au moins trois observations site-année hors du site réservé. Une comparaison exige quatre variétés au minimum et des classements non constants.

Sur le site réservé, on compare les corrélations de rang de Spearman obtenues avec deux prédicteurs. Le premier utilise la moyenne des rendements relatifs dans les autres milieux. Le second utilise la fraction de ces milieux où la variété atteint un seuil. Le calcul porte sur un transfert géographique et peut utiliser des années ultérieures sur les autres sites.

| Essai | Site-années retenus | Écart moyen au seuil de 100 % |
|---|---:|---:|
| Maïs, Barrero | 107 | −0,0222 |
| Blé, Crossa | 25 | +0,0149 |
| Avoine, Edwards | 34 | −0,0094 |
| Soja, Gauch | 55 | +0,0019 |
| Orge, Minnesota | 149 | +0,0069 |

Un écart positif favorise la couverture. Au seuil de 110 %, les cinq écarts moyens deviennent négatifs. Les [classements](sites.csv) permettent de suivre cet effet de seuil. Les site-années partagent des variétés et des observations d’apprentissage. Leur nombre ne représente pas autant d’essais indépendants. Cette comparaison inspirée de H6 porte sur le rendement, sans mesure directe de continuité.

Les [contrastes de fertilisation](contrastes.csv) utilisent les unités de rendement propres à chaque essai. Pour le blé de Payne, les 120 couples rotation-année par dose proviennent de six rotations répétées sur vingt années. Pour le riz de Gomez, les clés de répétition et de variété ne sont pas uniques. Le calcul compare uniquement les moyennes par site et dose à la dose nulle. Ces trois sites ne suffisent pas à établir les trente paires indépendantes du protocole H4.

Depuis la racine, avec pandas et SciPy, lancer « python 12_Agronomie/sites.py cache --check ».
