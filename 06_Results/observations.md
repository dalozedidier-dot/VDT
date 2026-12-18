# Photométrie réelle de Roman et Rubin

Les deux séries portent sur des cibles et des échelles de temps différentes. Le [rapport numérique](observations.json) conserve les empreintes des fichiers, les valeurs journalières de Rubin et les facteurs de normalisation de Roman. Le [programme](../05_Code/observed.py) traite les deux instruments séparément.

## Roman, 24 visites de M13

Le [journal de la série L](https://roman-docs.stsci.edu/files/278176851/278176859/1/1796739026385/visits_L.csv) recense 140 visites. L’analyse retient deux séquences consécutives de douze visites du 2 octobre 2026 en bande F146, dans la zone 249p38x38y28 du programme 01055. Les catalogues de niveau 4 de [MAST](https://mast.stsci.edu/) contiennent 119 874 détections sur 202 minutes entre les débuts de la première et de la dernière visite. La [documentation de mise en service](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets) précise les limites de ces produits préliminaires.

Le calcul retient les sources ponctuelles dont les indicateurs psf_flags et warning_flags sont nuls, avec une erreur positive et un rapport flux sur erreur supérieur à 20. Sur ce petit champ, les coordonnées sont projetées localement. Chaque source doit être le plus proche voisin réciproque de sa référence initiale dans un rayon de 0,15 seconde d’arc. Une seconde correspondance à moins du double de ce rayon entraîne son exclusion.

Les 2 547 sources présentes aux 24 visites forment un échantillon sélectionné pour sa détectabilité. Le flux de chaque source est rapporté à sa médiane temporelle. La division par la médiane de chaque visite retire les changements communs au champ, y compris un éventuel signal partagé. La médiane des écarts absolus à la médiane temporelle atteint 1,25 %.

Pour chaque source, on compare les flux médians des deux moitiés par leur rapport. La médiane des changements absolus atteint 0,53 %, contre 0,65 % au centre de la distribution obtenue par 499 permutations de visites entières. Le test unilatéral d’un excès de variation donne p = 0,998. Les rayons de 0,10 et 0,20 seconde d’arc conduisent respectivement à 2 547 et 2 545 séries et à la même conclusion. Cette comparaison suppose les visites échangeables sous le modèle nul. Elle ne permet pas de classer chaque étoile comme constante ou variable.

## Rubin, objet 313761043604045880

L’objet est celui de l’[exemple public du courtier Fink](https://doc.lsst.fink-broker.org/services/api/diaobjectid/). Sur 743 détections, 740 ont un flux différentiel PSF utilisable, une incertitude positive, un indicateur de mesure valide et une fiabilité d’au moins 0,9 à la date limite. Chaque bande est analysée séparément. La série d’alertes privilégie les écarts détectables par rapport à une image de référence. Elle ne décrit pas toutes les visites du télescope.

| Bande | Détections | Jours | Coupure par détection, MJD TAI | Coupure par jour | p corrigée par permutation des jours |
|---|---:|---:|---:|---:|---:|
| g | 163 | 34 | 61217,42 | 61217 | 0,002 |
| r | 183 | 24 | 61230,42 | 61344 | 0,004 |
| i | 224 | 35 | 61217,42 | 61217 | 0,002 |
| z | 170 | 27 | 61222,42 | 61222 | 0,002 |

Le premier calcul cherche le contraste standardisé maximal entre deux périodes sur toutes les dates admissibles. Le second regroupe les détections par partie entière du jour MJD TAI. L’incertitude journalière retenue est le maximum de la médiane des erreurs et de la dispersion empirique du jour. Les huit comparaisons au modèle gaussien de flux constant donnent chacune p corrigée = 0,004 après 1 999 simulations et correction de Bonferroni.

Pour éprouver la dépendance à ce modèle, un contrôle permute 1 999 fois les médianes journalières et recherche à nouveau la différence absolue maximale entre moyennes, sans pondération et avec cinq jours au moins de chaque côté. Le tableau donne les probabilités corrigées pour les quatre bandes de cette seconde famille. Les deux familles restent exploratoires. Des corrélations entre jours et des lacunes saisonnières peuvent invalider l’échangeabilité.

Les variations persistent après regroupement. En bande r, le déplacement de 114 jours de la coupure révèle la sensibilité de sa datation. Une évolution progressive ou périodique peut aussi produire un contraste élevé. Il serait prématuré d’attribuer une rupture physique unique à cet objet.
