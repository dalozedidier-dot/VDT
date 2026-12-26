# Mémoire inflammatoire et possibilités de réponse
Didier Daloze • VDT • Étude exploratoire

## 01 | Des archives aux unités observées
Les huit séries recensées concernent la peau murine, le côlon murin et les cellules souches hématopoïétiques humaines. Les identifiants GEO révèlent deux recouvrements. GSE300050 contient les 19 profils de GSE299177 et les huit de GSE300005. GSE316619 contient les douze de GSE316762. Une supersérie ne constitue pas une confirmation indépendante.
### Ce que nous avons analysé
Les comptages cutanés proviennent de GSE92967, GSE171596 et GSE300005. Ils représentent 28 profils répartis entre sept comparaisons. Chaque comparaison porte sur deux profils témoins et deux profils avec inflammation actuelle ou antérieure. Le nombre de profils ne donne pas à lui seul le nombre d’animaux indépendants.
Les pistes d’accessibilité de la chromatine de GSE299177 et de méthylation de GSE316762 ont fourni des résumés globaux. Nous avons lu les en-têtes binaires des pistes. Une analyse des régions individuelles demanderait de les aligner sur un ensemble de positions commun.
### Limite de la transposition
Dans VDT, l’accessibilité désigne ce qu’une organisation peut accomplir sous des contraintes données. Une mesure de chromatine concerne la disponibilité physique de régions de l’ADN. Pour relier ces deux grandeurs, il faut montrer que la seconde améliore la prévision d’une fonction mesurée indépendamment.
> Les calculs qui suivent sont des réanalyses descriptives. Ils ne reproduisent pas l’ensemble des traitements statistiques des publications originales.

## 02 | Le rapprochement des profils cutanés
Dans GSE92967, nous comparons les moyennes des deux groupes à chaque échéance. Chaque profil est exprimé en log₂(1 + comptes par million). Les lignes qui atteignent un compte par million dans au moins deux des quatre profils sont conservées. L’intersection entre les quatre comparaisons donne 11 597 lignes.
![Distances entre groupes](peau.png)
Les points représentent la racine de la moyenne des carrés des différences entre groupes. Les segments montrent l’étendue obtenue avec les seuils de 0,5, 1 et 5 comptes par million. Ils ne représentent pas des intervalles de confiance.
### Pourquoi le jour 30 reste difficile à interpréter
La distance entre groupes passe de 0,980 à 0,237. À J30, la distance entre les deux témoins vaut 0,540 et celle entre les deux profils ayant un antécédent inflammatoire vaut 0,463. Ces écarts individuels et la distance entre moyennes ont des variances différentes. Leur comparaison donne un ordre de grandeur de la dispersion.
Après blessure, les distances atteignent 0,282 à six heures et 0,228 à douze heures. Ces groupes distincts ne décrivent pas la trajectoire d’une même cellule. Sans marge physiologique fixée à l’avance, la proximité des profils ne démontre pas l’équivalence fonctionnelle.

## 03 | Une réponse est-elle conservée à deux ans ?
Dans GSE300005, les deux matrices comportent chacune 24 594 lignes et quatre profils mesurés six heures après une nouvelle sollicitation. Nous calculons, pour chaque ligne retenue, la différence entre les moyennes logarithmiques du groupe avec antécédent et du groupe témoin du même âge.
### Concordance des contrastes entre un an et deux ans
| Seuil en CPM | Lignes communes | ρ de Spearman | Part bilatérale |
|---|---:|---:|---:|
| 0,5 | 11 638 | −0,128 | 20 sur 36 |
| 1 | 10 867 | −0,140 | 20 sur 36 |
| 5 | 8 644 | −0,191 | 20 sur 36 |
Pour chaque âge, six répartitions permettent de placer quatre profils dans deux groupes de taille égale. Leurs combinaisons donnent 36 comparaisons. Dans vingt cas, la corrélation absolue atteint ou dépasse celle observée. Le calcul suppose l’échangeabilité des profils dans chaque âge. Les éventuels effets de lot ou appariements peuvent invalider cette hypothèse.
> La concordance globale observée ne permet de conclure ni à une inversion de la réponse ni à la disparition d’une mémoire localisée. Les milliers de lignes n’augmentent pas le nombre de profils indépendants.
### Un contrôle à plus court terme
Dans GSE171596, la distance entre groupes à J30 après stimulation atteint 0,304 sur 12 959 lignes au seuil de 1 CPM. L’étude et les identifiants de lignes diffèrent de GSE300005. Cette distance n’entre pas dans le calcul de concordance annuelle.

## 04 | Ce que mesurent les pistes épigénétiques
Le résumé de chaque piste BigWig fournit une somme et un nombre de bases couvertes. Leur rapport donne une moyenne par piste. Les moyennes de groupe accordent le même poids à chaque piste. Des différences de couverture et de normalisation peuvent déplacer ces valeurs sans changement local comparable.
### Peau murine • Signal moyen des pistes ATAC
| Échéance | Témoins | Antécédent | Profils par groupe |
|---|---:|---:|---:|
| 180 jours | 0,04279 | Indisponible | 3 et 0 |
| Un an | 0,04074 | 0,04678 | 4 et 4 |
| Dix-huit mois | 0,04109 | 0,03973 | 2 et 2 |
| Deux ans | 0,04336 | 0,03797 | 2 et 2 |
À 180 jours, GSE299177 fournit uniquement des témoins. Les trois autres comparaisons ne permettent pas d’estimer une vitesse de disparition de la mémoire. Une moyenne globale peut masquer des régions qui évoluent en sens opposés.
### Côlon entier • Fraction moyenne de méthylation
| Groupe | Témoins | Après colite | Écart en points |
|---|---:|---:|---:|
| DMSO | 71,24 % | 69,93 % | −1,30 |
| T5224 | 69,95 % | 68,59 % | −1,36 |
Chaque case repose sur trois pistes. Les différences sont calculées avant arrondi. Parmi les vingt répartitions possibles dans chaque groupe, deux puis six donnent un écart absolu au moins aussi grand. La composition cellulaire du tissu entier et les bases couvertes peuvent varier. Ces résultats ne permettent aucune attribution à des clones précis.
> Les données clonales relèvent du dépôt IGVF cité par les auteurs. Les douze pistes GEO ne permettent pas de suivre les mêmes clones.

## 05 | Où en sont les six hypothèses ?
### H1 et H2 • Récupération et réponses futures
La comparaison cutanée établit un rapprochement descriptif entre groupes. Les réponses après blessure renseignent sur l’expression mesurée à deux instants. Une équivalence physiologique et un ensemble de possibilités fonctionnelles restent à établir.
### H3 et H4 • Persistance et accumulation
Les mesures à plusieurs âges autorisent une comparaison transversale. Elles ne donnent pas la durée d’une trace chez un même individu. Le nombre de cycles antérieurs ne se déduit pas de l’âge des prélèvements.
### H5 • Apport prédictif
Le programme compare cinq modèles sur des séries séparées. Les contrôles utilisent des données fictives. Pour mesurer le gain biologique, il faudrait relier, pour chaque unité, son état avant épreuve, son histoire, une référence dynamique indépendante et l’issue ultérieure. Les tables étudiées ne fournissent pas cet appariement.
### H6 • Restauration des possibilités
La couverture de VDT 0.8 mesure la fraction pondérée des défis dont la probabilité de réussite atteint un seuil. Il faut observer cette couverture avant la perte, pendant celle-ci et après la reprise. Une réponse ultérieure, extérieure au classement, permettrait de vérifier la valeur de cette mesure.
> Le gain prédictif de la VDT reste indéterminé. Aucun score obtenu sur les données fictives ne constitue une estimation de ce gain.

## 06 | Reproduction et sources
### Données primaires
[Naik et al. • Peau murine, GSE92967](https://pubmed.ncbi.nlm.nih.gov/29045388/)
[Larsen et al. • Mémoire inflammatoire, GSE171596](https://pubmed.ncbi.nlm.nih.gov/34320411/)
[Cowley et al. • Persistance, GSE300050](https://pubmed.ncbi.nlm.nih.gov/41886579/)
[Accessibilité de la chromatine, GSE299177](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE299177)
[Réponse transcriptionnelle, GSE300005](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE300005)
[Nagaraja et al. • Mémoire de la colite](https://www.nature.com/articles/s41586-026-10258-4)
[Données intestinales, GSE316619](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE316619)
[Méthylation, GSE316762](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE316762)
[Code et renvoi vers IGVF](https://github.com/snagaraja13/colitis_memory)
### Périmètre de la réplication
Les 19 fiches humaines de GSE249479 ont été recensées. Les observations humaines ne sont pas incluses dans les calculs murins. Les archives Zenodo ont été inventoriées sans exécuter les notebooks des auteurs.
[Cellules souches humaines, GSE249479](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE249479)
[Zenodo • Code de Cowley et al.](https://zenodo.org/records/18057636)
[Zenodo • Données et notebooks humains](https://zenodo.org/records/18850871)
Le dossier experiments/epigenetic_memory contient le manifeste des sources et leurs empreintes, les cinq tableaux de résultats et les tests. Le protocole est rétrospectif. Le fichier hypotheses.md précise les conditions d’une validation indépendante.
