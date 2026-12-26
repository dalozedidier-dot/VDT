# EPI-VDT 0.2 • Mémoire inflammatoire
Analyse exploratoire complémentaire

## 01 | De la chromatine à la réponse ultérieure
Dans les données cutanées, le classement des différences d’expression entre témoins et animaux ayant un antécédent inflammatoire se ressemble davantage à un et deux ans pour les gènes associés aux domaines durables que pour ceux associés aux domaines de courte durée. Cette comparaison porte sur des groupes de gènes définis à partir du travail de Cowley et de ses collègues.
### Ce que les auteurs ont classé
La table S2 contient 934 domaines de mémoire. La table S6 en retient 117 durables et 117 de courte durée. En soustrayant une base à la coordonnée de départ de S6 et en conservant la fin, les 234 intervalles correspondent exactement aux domaines de mémoire de S2. Nous avons vérifié l’appartenance au catalogue sans refaire la détection des régions à partir des lectures brutes.
### Ce que nous avons comparé
Les annotations donnent 112 identifiants de gènes distincts pour le premier groupe et 104 pour le second. Cinq figurent dans les deux groupes. Leur traitement séparé laisse 107 et 99 identifiants exclusifs. Associer une région à un gène ne suffit pas à démontrer qu’elle en régule l’expression.
> Les auteurs ont utilisé des mesures à un an pour constituer les classes. Leur comparaison à cet âge relève de l’exploration rétrospective. La validation demanderait une autre cohorte.
Les analyses de la peau et du côlon portent sur des études différentes. Aucun rapprochement individuel entre les deux tissus n’a été effectué.

## 02 | Quelle part de l’écart tient à la dispersion ?
Les 16 profils cutanés de GSE92967 sont répartis en quatre comparaisons de deux profils par groupe. Le filtre principal conserve 11 597 lignes communes après normalisation en log₂(1 + CPM). CPM désigne le nombre de comptes par million.
### Correction pour deux profils indépendants par groupe
La différence entre deux moyennes empiriques incorpore leur variabilité. Pour un ensemble de lignes fixé, si les profils sont indépendants et de même loi au sein de chaque groupe, la correction s’écrit D² corrigé = D² entre groupes − (D² A + D² B)/4. A et B désignent les distances entre les deux profils de chaque groupe. La sélection des lignes sur les mêmes données peut modifier les propriétés de cet estimateur.
| Situation | D² observé | Terme retiré | D² corrigé |
|---|---:|---:|---:|
| J6 | 0,96103 | 0,08472 | 0,87631 |
| J30 | 0,05601 | 0,12645 | −0,07044 |
| Blessure + 6 h | 0,07929 | 0,06192 | 0,01737 |
| Blessure + 12 h | 0,05199 | 0,02814 | 0,02385 |
À J30, la dispersion estimée dépasse le carré de la distance observée. La valeur signée reste dans les résultats. En prendre la racine ou en déduire une équivalence serait injustifié.
### Une différence technique entre les deux échéances
La distance non corrigée diminue de 75,86 % entre J6 et J30. La diminution va de 74,07 % sans filtre à 77,01 % à 5 CPM. Les profils de J6 proviennent de HiSeq 4000 et ceux de J30 de HiSeq 2500. Chaque contraste compare des groupes sur la même plateforme, mais le changement de plateforme entre âges limite la comparaison de leurs amplitudes.

## 03 | Le signal dépend du groupe de gènes
Pour chaque âge de GSE300005, le contraste est la moyenne des deux profils avec antécédent moins celle des deux témoins, en log₂(1 + CPM). Nous comparons les rangs de ces contrastes entre un et deux ans pour les gènes présents aux deux âges.
![Corrélations par seuil](peau.png)
À 1 CPM, 76 gènes du groupe durable et 60 du groupe court sont retenus. Les corrélations atteignent 0,374 et 0,042. L’écart de 0,332 concerne l’ordre des contrastes. Il ne mesure ni la durée de la mémoire ni une probabilité de réparation.
### Les permutations portent sur les profils entiers
À chaque âge, quatre profils se répartissent de six façons entre deux groupes de taille égale. Les deux ensembles de gènes suivent la même permutation. Parmi les 36 combinaisons, quatre donnent un écart absolu au moins aussi grand à 0,5 et 1 CPM, contre douze à 5 CPM. Les seuils portent sur les mêmes données.
> Ces proportions sont descriptives. Elles supposent des étiquettes échangeables à chaque âge et ne prennent pas en compte la sélection initiale des régions. Deux profils par groupe laissent très peu de possibilités de départager les hypothèses.

## 04 | Deux calculs sur les mêmes expériences
Les tables S9 à S11 fournissent les contrastes logarithmiques publiés à J30, un an et deux ans après l’épisode initial, pour une même durée de stimulation. Nous regroupons les doublons par la médiane et conservons les identifiants disponibles aux trois échéances. La table S8, consacrée à la blessure, reste séparée.
| Groupe | Gènes | ρ à un et deux ans | Retrait d’un gène |
|---|---:|---:|---:|
| Durable | 95 | 0,311 | 0,292 à 0,352 |
| Court | 80 | −0,037 | −0,077 à −0,002 |
| Hors S6 | 15 545 | −0,058 | Non calculé |
| Ensemble | 15 724 | −0,057 | Non calculé |
Quatre autres gènes communs aux deux classes entrent dans le total. La dernière colonne indique la plage obtenue en retirant successivement un gène. Cette vérification recherche l’influence d’une valeur isolée. Elle ne mesure pas l’incertitude entre animaux.
### Ce que la corrélation laisse de côté
Dans le groupe durable, la médiane des contrastes passe de +0,103 à un an à −0,073 à deux ans. Les rangs peuvent rester partiellement concordants tandis que le niveau médian change de signe. Un classement relativement stable ne suffit pas à conclure au maintien de l’intensité de la réponse.
### Pourquoi les valeurs diffèrent de la première analyse
Le calcul initial sur 10 867 lignes donnait −0,140 à 1 CPM. La présente table utilise des contrastes publiés et une intersection sur trois échéances. La page précédente reprend les comptages sur deux âges avec le filtre initial. Ces deux calculs partagent les mêmes expériences et ne constituent pas deux validations indépendantes.

## 05 | Quelles cellules peut-on relier à un clone ?
L’API publique IGVF a permis de retrouver quatre ensembles d’analyse du côlon murin. La matrice brute d’organoïdes IGVFFI1250KMMT comporte 77 229 colonnes distinctes. Les auteurs décrivent 52 564 cellules après traitement et 172 clones étudiés. Les trois nombres se rapportent à des étapes différentes.
### Contrôle de la table d’attribution
La table publique comporte 4 670 cellules annotées dans six lignées. Parmi elles, 638 portent plusieurs étiquettes. Après séparation, on obtient 5 364 attributions et 440 étiquettes distinctes. Parmi ces étiquettes, 279 apparaissent sur plusieurs cellules et neuf dans plusieurs lignées.
Le script des auteurs restreint les attributions aux cellules retenues dans les métadonnées ATAC. Leur correspondance avec la matrice ARN n’a pas été établie. Après harmonisation des séparateurs, aucun identifiant de la colonne atac_cell et seulement 13 de la colonne barcode_cell coïncident avec les colonnes ARN. Ces coïncidences ne sont pas utilisées.
> La transmission clonale reste indéterminée. Il manque la correspondance validée entre les identifiants des modalités, les cellules retenues et les lignées. Aucun seuil de taille n’a été choisi pour retrouver artificiellement les 172 clones.
### Des fonctions observées séparément
Naik et ses collègues rapportent une fermeture accélérée des blessures après plusieurs histoires inflammatoires. Les profils transcriptionnels examinés ici ne fournissent pas, pour les mêmes unités, un ensemble de temps de fermeture et de mesures moléculaires antérieures. Les différences d’histoire initiale ne constituent pas à elles seules un panel de défis futurs.

## 06 | Ce que les six tests permettent de conclure
### R1 et R2 • Régions et rapprochement des états
Les correspondances entre les deux tables de régions sont vérifiées. Le rapprochement global à J30 reste compatible avec des différences localisées. Les mesures de la première étude et celles de Cowley ne suivent pas les mêmes animaux. L’équivalence physiologique demeure ouverte.
### R3 et R4 • Transmission et fonction
L’audit identifie la rupture de correspondance dans les identifiants. Le lien entre l’histoire d’une lignée et une récupération fonctionnelle ultérieure exige des observations appariées. La vitesse de fermeture ne peut être déduite des contrastes transcriptionnels.
### R5 • Prévision sans fuite entre séries
Le nouveau calcul réserve une série entière. Sur les autres séries, une validation interne estime pour chaque unité la probabilité de réussir chaque défi antérieur sans utiliser sa série. La couverture est la fraction des défis dont la probabilité franchit le seuil. Pour la série réservée, elle est estimée à partir des seules séries d’apprentissage.
Le modèle M3 utilise l’état, l’histoire, la chromatine et une variation antérieure fournie. M4 ajoute la couverture. Les variations doivent être disponibles avant la cible. Cette comparaison logicielle sur données fictives ne remplace pas un modèle biologique dynamique validé.
### R6 • Retour après perte
Le calcul sépare le maintien du retour après une perte observée sur des trajectoires complètes. Sans perte, le taux de retour conditionnel est indéfini. Les trajectoires incomplètes sont rejetées. Les effets des censures et des ruptures nécessitent un suivi distinct avant application biologique.
> Le gain prédictif biologique et la restauration des capacités après des perturbations successives restent à mesurer.

## 07 | Sources et reproduction
### Peau murine
[Naik et al. • Mémoire inflammatoire et réparation](https://pmc.ncbi.nlm.nih.gov/articles/PMC5808576/)
[GSE92967 • Profils et plateformes](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE92967)
[Cowley et al. • Tables complémentaires S2, S6, S8 à S11](https://pmc.ncbi.nlm.nih.gov/articles/PMC13295011/)
[GSE300005 • Comptages à un et deux ans](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE300005)
### Côlon murin
[Nagaraja et al. • Étude originale](https://www.nature.com/articles/s41586-026-10258-4)
[IGVF • Matrice des organoïdes](https://api.data.igvf.org/matrix-files/IGVFFI1250KMMT/)
[Table d’attribution des auteurs](https://github.com/snagaraja13/colitis_memory/blob/344d7a9a0083cdb87b9139c92244d36b82c9581e/ref/mouse_organoids.cleaned_clone_calls.txt)
[Contrôle des métadonnées dans le script original](https://github.com/snagaraja13/colitis_memory/blob/344d7a9a0083cdb87b9139c92244d36b82c9581e/3_SHARE_TRACE/04_SHARE_TRACE.variance_testing.R)
### Réplication locale
Le dossier phase2 contient les scripts, les empreintes des huit sources supplémentaires et cinq tables de résultats. Le calcul vérifie les empreintes du premier dossier avant de recalculer la dispersion, les appariements régionaux, les permutations et les comptages clonaux. Les données originales restent hébergées par leurs dépositaires.
Les analyses sont rétrospectives. Les groupes et les seuils explorés ne doivent pas servir de confirmation indépendante sur les mêmes observations.
