# Les distances de Pantheon+ et les vides de DESI

Sur 646 identifiants de supernovæ au-delà de z = 0,24, 19 lignes de visée traversent au moins un vide intérieur de VoidFinder. Seize rencontrent plusieurs segments disjoints. Cette sélection limite la précision avec laquelle on peut comparer un long passage continu à plusieurs passages plus courts.

## Les mesures

La pente exprime la variation du résidu de magnitude lorsque la part du trajet occupée par le plus long segment augmente de dix points de pourcentage, à fraction totale traversée dans les vides, relevé et décalage vers le rouge comparables. Un résidu positif correspond à une source plus faible que prévu. Les intervalles à 95 % supposent la covariance publiée connue et des erreurs gaussiennes.

| Sélection | N | Pente en magnitudes | Intervalle à 95 % | p bilatérale |
|---|---:|---:|---:|---:|
| zHD > 0,24 | 19 | 0,201 | [−0,144 à 0,547] | 0,253 |
| Avec densité de galaxies dans un rayon de 10 Mpc/h | 19 | 0,139 | [−0,292 à 0,570] | 0,527 |
| zHD > 0,023 | 50 | 0,103 | [−0,106 à 0,312] | 0,334 |
| Avec la même mesure de densité | 50 | 0,077 | [−0,138 à 0,291] | 0,485 |

En retirant successivement un objet de l’échantillon élargi, la pente reste positive, entre 0,025 et 0,170. En retirant un secteur entier de dix degrés en ascension droite, elle varie de −0,088 à 0,250. En limitant la géométrie à la plus grande sphère de chaque vide, on obtient −0,158 sur 46 objets. L’interprétation du signe dépend de la région observée et de la définition géométrique.

## Prévoir les distances dans un secteur écarté de l’ajustement

Sur les 45 objets du relevé 1, le modèle de référence inclut une constante, le logarithme de zHD, la fraction totale traversée et la densité de galaxies dans un rayon de 10 Mpc/h. Le modèle enrichi ajoute la longueur relative du plus grand segment. Chaque secteur est réservé à tour de rôle. Les erreurs indiquées sont les racines des erreurs quadratiques moyennes sur les objets écartés, chaque objet comptant une fois.

| Largeur et décalage | Secteurs | Référence en magnitudes | Avec segment | p unilatérale |
|---|---:|---:|---:|---:|
| 10° et 5° | 4 | 0,2025 | 0,2216 | 0,838 |
| 10° et 0° | 4 | 0,1908 | 0,1874 | 0,108 |
| 5° et 0° | 6 | 0,1779 | 0,1786 | 0,325 |
| 5° et 2,5° | 6 | 0,1768 | 0,1820 | 0,588 |

Pour chaque découpage, 20 000 tirages gaussiens avec la covariance du sous-échantillon donnent la fréquence des gains au moins aussi élevés sous le modèle de référence. Les quatre découpages se recouvrent. Le seul gain observé disparaît quand on décale les frontières.

## Construction et limites

Les [distances Pantheon+](https://github.com/PantheonPlusSH0ES/DataRelease/tree/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR) comportent 1 701 lignes, avec 1 543 valeurs distinctes de CID. Les coordonnées et zHD sont identiques au sein de chaque CID. Le calcul conserve l’ordre des lignes pour extraire la sous-matrice STAT+SYS, symétrisée pour corriger un écart maximal de 3 × 10⁻⁸. Les 50 lignes retenues correspondent à 50 CID distincts.

Les [catalogues DESIVAST v1.0](https://data.desi.lbl.gov/public/dr1/vac/dr1/desivast/v1.0/) fournissent 1 333 vides au nord et 156 au sud avec EDGE = 0 dans MAXIMALS. Chaque rayon suit les coordonnées de la source jusqu’à sa distance comobile ou 677,4 Mpc/h si cette limite est atteinte avant la source. Le calcul fusionne les intersections superposées des sphères HOLES et divise les longueurs par cette distance tronquée. Le masque angulaire exact manque. Un zéro dans les trajets indique seulement qu’aucune intersection retenue n’a été trouvée. Les zéros sont exclus des ajustements.

Les tables GALZONE de ZOBOV fournissent 643 683 entrées avec OUT = 0. Le comptage dans des cylindres de rayons 5, 10 et 20 Mpc/h rapporte le nombre de traceurs au volume géométrique. Les bords peuvent réduire ce nombre. Le contrôle complémentaire utilise la fraction de galaxies marquées EDGE dans le cylindre de 10 Mpc/h. La pondération q(1−q), où q est la distance relative à la source, explore la position des masses. Ces indicateurs ne reconstituent ni la masse totale ni la propagation relativiste de la lumière.

Les moindres carrés généralisés portent sur m_b_corr diminuée du module de distance d’un modèle plat avec Ωₘ = 0,315 et H₀ = 70 km/s/Mpc. La distance de luminosité combine la distance comobile à zHD et le facteur 1 + zHEL. Chaque relevé a sa propre constante. Les variantes modifient le modèle de distance à géométrie des trajets fixée. Les relevés représentés par un seul objet ne contribuent pas à identifier la pente. Les valeurs p sont exploratoires, sans correction pour la multiplicité des analyses.

La comparaison décisive pour H1 demanderait des catalogues simulés ΛCDM reproduisant la sélection, les vitesses et les lentilles, ainsi que le masque angulaire du relevé. Ces données ne suivent pas l’histoire des domaines requise par H2 et H3.

## Reproduction

Depuis 09_Cosmologie, après installation des dépendances du module, le premier programme télécharge six fichiers et vérifie leurs empreintes SHA-256. Le second recalcule les intersections par recherche de voisinage et produit vectoriel, puis vérifie quatre régressions par les équations normales.

~~~bash
python scripts/sightlines.py ../cache --out ../cache/mesures
python scripts/audit_rays.py ../cache ../cache/mesures
~~~

Les [trajets](trajets.csv), les [110 ajustements et retraits](ajustements.csv) et les [prévisions par secteur](prediction.csv) permettent de contrôler les résultats. Les 110 lignes décrivent des calculs liés sur les mêmes observations.
