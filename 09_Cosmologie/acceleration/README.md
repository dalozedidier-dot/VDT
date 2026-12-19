# Le contraste entre vides et régions denses suffit-il à expliquer l’accélération ?

Les supernovæ permettent de distinguer une expansion accélérée d’une expansion à vitesse constante. Elles départagent moins facilement plusieurs mécanismes capables de reproduire des distances voisines. Les mesures radiales et transversales de DESI ajoutent une contrainte que le modèle à deux régions satisfait difficilement dans les variantes étudiées ici.

## Ce que mesurent les supernovæ

Le test reprend le principe du [contraste sans étalonnage absolu de Seikel et Schwarz](https://arxiv.org/abs/0810.4484). Dans une géométrie FLRW plate sans phase accélérée depuis l’émission, H(z)/(1+z) ne décroît pas avec z. Le rapport entre distance comobile et ln(1+z) ne peut alors augmenter. On compare les moyennes de m_b_corr − 5 log₁₀[(1+zHEL) ln(1+zHD)] dans deux intervalles disjoints. Chaque identifiant reçoit le même poids au sein de son intervalle, réparti entre ses mesures. La variance du contraste de poids w est wᵀ C w.

Après exclusion des calibrateurs, 349 identifiants entre 0,023 inclus et 0,1 exclu servent de référence à 543 entre 0,2 et 0,5. L’écart atteint 0,1011 ± 0,0208 magnitude, soit 4,85 écarts-types sous les hypothèses du calcul. Le retrait successif de chacun des vingt relevés donne de 3,49 à 5,87 écarts-types. La comparaison de 0,1 à 0,2 avec 0,3 à 0,5 donne 3,25 écarts-types tous relevés confondus. Dans le seul relevé 1, ce dernier contraste tombe à 0,86. Les choix des intervalles sont exploratoires. Les décalages entre relevés et la géométrie supposée comptent dans l’interprétation.

Le contrôle BAO utilise la conséquence (1+z) ln(1+z) D_H − D_M ≤ 0. À z = 0,934, la violation atteint 2,67 écarts-types, avec p unilatérale corrigée pour six comparaisons de 0,0226. Ces tests portent sur l’existence d’une phase accélérée. Ils ne datent pas son début.

## Une contrainte instantanée

On note f la fraction de volume des vides, h le rapport du taux d’expansion des régions denses au taux moyen H et q le paramètre de décélération. Pour deux [domaines disjoints](https://arxiv.org/pdf/1608.01608#page=7) sans rétroaction interne, Q/H² = 6(1−f)(1−h)²/f. Sans Λ, la valeur requise vaut 1,5 Ωₘ − 3q. Pour f = 0,80, Ωₘ = 0,30 et q = −0,55, il faudrait 2,10. Le contraste fournit au plus 1,50 pour 0 ≤ h ≤ 1.

Un ajustement ΛCDM plat aux 1 371 mesures retenues donne Ωₘ = 0,328 et q₀ = −0,508. Reproduire cet état sans Λ, en gardant cette densité, demanderait Q/H² = 2,016. Même à h = 0, la fraction des vides ne pourrait dépasser 0,7485 pour atteindre cette cible par le seul contraste. Cette traduction conditionnelle ne mesure pas Q ni f.

## La prévision sur DESI

Les 1 161 mesures Pantheon+ à 0,023 ≤ zHD < 0,5 servent à ajuster une constante de magnitude et à choisir une valeur parmi 17 par famille. Les deux premières paires DESI, à z = 0,510 et 0,706, évaluent ensuite D_M − R D_H, où R est le rapport prévu par le modèle, sans ajustement d’échelle. Le calcul propage la covariance des mesures. Les χ² externes conditionnent sur les paramètres choisis, sans propagation de leur incertitude. Les modèles et les grilles ont été explorés sur des données déjà consultées.

| Famille | Valeur choisie | χ² supernovæ | χ² DESI sur deux rapports |
|---|---:|---:|---:|
| ΛCDM plat | Ωₘ = 0,325 | 1 070,15 | 2,67 |
| Décélération constante | q = −0,40 | 1 070,84 | 21,80 |
| Contraste constant | h₀ = 0,15 | 1 076,97 | 335,45 |
| Contraste proportionnel à a | h₀ = 0,05 | 1 071,69 | 36,95 |
| Contraste proportionnel à a² | h₀ = 0 | 1 076,09 | 1,58 |

Les trois dernières lignes fixent f₀ = 0,80 et Ωₘ = 0,30. Les grilles vont de 0,10 à 0,50 pour Ωₘ dans ΛCDM, de −0,8 à 0 pour q et de 0 à 0,80 pour h₀. Avec x = ln(1+z), a = exp(−x), d = 1−h = (1−h₀)aᵏ et E = H/H₀, la conservation des volumes et l’équation d’accélération imposent

~~~text
df/dx = −3 d (1−f)
d(E²)/dx = [2 − 4 (1−f) d²/f] E² + Ωₘ₀ exp(3x)
~~~

La conversion en distances suppose un trajet lumineux effectif plat et 1+z = 1/a. Elle n’est pas déduite d’une solution relativiste inhomogène. Sur 663 variantes à contraste constant, 621 gardent f positif jusqu’à z = 0,706. Le meilleur compromis sur les deux jeux donne une somme de χ² de 1 119,38 contre 1 072,82 pour le témoin ΛCDM du tableau.

## Pourquoi la variante en a² ne suffit pas

Cette variante a été ajoutée après examen des premiers écarts. Sur les douze mesures BAO avec une seule échelle libre, son χ² atteint 10,72 contre 18,77 pour le témoin retenu sur les supernovæ. Les 210 mesures Pantheon+ à zHD ≥ 0,5 donnent des χ² conditionnels très proches, 139,50 et 139,58. Le calcul tient compte des corrélations entre les deux parties de Pantheon+ et de l’incertitude de la constante de magnitude à forme fixée.

Une difficulté physique apparaît quand on reconstruit les facteurs d’échelle régionaux aᵥ = a(f/f₀)^(1/3) et aᵣ = a[(1−f)/(1−f₀)]^(1/3). La variante impose aujourd’hui une accélération relative des vides de +0,3125 H₀². Une région de matière sans pression, de densité positive ou nulle, sans Λ ni rétroaction interne, ne peut avoir cette accélération. Le bon accord des distances ne valide pas l’explication par le contraste seul.

## Imposer la dynamique locale

Un second calcul intègre séparément les deux rayons normalisés avec une accélération −Ωᵢ₀/(2 aᵢ²) en unités de temps H₀⁻¹. Les densités régionales sont exprimées en unités de densité critique globale. Les vitesses initiales et la densité des régions denses sont déduites des moyennes. Sur 495 combinaisons, 488 atteignent z = 0,706 sur la branche étudiée. Parmi elles, 203 accélèrent aujourd’hui en moyenne. Ces nombres dépendent du maillage.

La variante choisie sur Pantheon+ donne un χ² de 1 072,56 puis 52,63 sur les deux rapports DESI. Même en sélectionnant sur la somme des deux χ², le minimum atteint 1 096,85, soit environ 24 de plus que le témoin. Les grilles ne constituent pas une recherche continue ni un test exhaustif des modèles de rétroaction. Le calcul n’impose pas un âge initial commun aux régions, ne construit pas leur raccordement et ne prédit pas la croissance des structures. Le résultat défavorable concerne cette famille et cette prescription de distance.

## Reproduction

Le [fichier de résultats](resultats.json) distingue les ajustements aux supernovæ, les contrôles externes et les comparaisons conjointes. Les sources sont [Pantheon+](https://github.com/PantheonPlusSH0ES/DataRelease/tree/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR) et [DESI DR2](https://github.com/CobayaSampler/bao_data/tree/bb0c1c9009dc76d1391300e169e8df38fd1096db/desi_bao_dr2). Depuis la racine du dépôt, avec Python 3.12, lancer les commandes suivantes.

~~~bash
python -m pip install -r requirements.txt pandas
cd 09_Cosmologie/acceleration
python -m unittest test_acceleration -v
python acceleration.py ../../cache/pantheon --check
~~~

## Nouvelles observations de distances et chronomètres

Les [distances DES-Dovekie](https://github.com/des-science/DES-SN5YR/tree/c9a4fcafc4cbd19bd750dee47fc76194a45c181f/4_DISTANCES_COVMAT) et leur matrice de précision STAT+SYS sont vérifiées par empreinte. Les observations sont lues dans l’ordre du diagramme de Hubble. Le code reconstitue la matrice symétrique à partir du triangle supérieur, inverse cette matrice avant toute sélection et vérifie le calcul sur l’ensemble complet. Il ajuste seulement une constante de magnitude pour chaque forme fixée et chaque sous-échantillon.

| Échantillon | N | Vitesse constante | ΛCDM, Ωₘ = 0,325 | Contraste en a² |
|---|---:|---:|---:|---:|
| Catalogue complet | 1 820 | 1 759,79 | 1 631,54 | 1 635,92 |
| Relevé DES seul | 1 623 | 1 484,09 | 1 417,61 | 1 424,55 |
| DES sans CID commun avec Pantheon+ | 1 475 | 1 332,72 | 1 285,98 | 1 290,23 |

Les colonnes donnent les χ². Le retrait des 339 identifiants communs sur le catalogue complet, dont 148 dans DES, ne garantit pas l’indépendance des étalonnages ni l’absence d’alias. Les sous-échantillons se recouvrent. Même si la courbe en a² reste proche du témoin, elle conserve le défaut de dynamique locale décrit plus haut.

La [compilation de 32 chronomètres](https://github.com/zhangskt/cosmic-chronometers-H-z-data/tree/5c057912548b546d17a3b05e2dd765d420f4cb32) apporte des estimations de H(z). La compilation est secondaire. Ses références individuelles restent à contrôler. Une première comparaison ajuste seulement H₀ en utilisant les erreurs diagonales, puis retire les quinze lignes signalées comme corrélées. Le classement change. Cette analyse de sensibilité ne permet pas de départager les modèles et n’entre pas dans le χ² des supernovæ.

Les [résultats externes](externe.csv) se reproduisent depuis la racine avec « python 09_Cosmologie/acceleration/externe.py cache --check ».
