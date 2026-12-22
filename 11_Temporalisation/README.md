# Temporalisation organisationnelle

*Reconfiguration endogène des contraintes, transformation des échelles temporelles et inéquivalence sous reparamétrisation du temps.*

Didier Daloze — extension exploratoire de VDT — 22 décembre 2026.

Cette extension est distincte du socle VDT et de ses hypothèses H1 à H7. La notation TO-H4 ci-dessous désigne le discriminant orbital du programme de temporalisation, pas H4 du socle.

## Objet et statut

Un système peut retrouver les mêmes observables sans restaurer son organisation interne. On examine si cette reconfiguration persistante modifie les relations de progression de ses processus, indépendamment d'une horloge commune. Il s'agit d'une preuve de possibilité dans un modèle construit à cet effet, pas d'une validation physique ni d'une nouvelle théorie du temps.

## Modèle

Trois observables positives x_i évoluent selon dx1/dt = -exp(u)x1, dx2/dt = -exp(v)x2, dx3/dt = -exp(-u-v)x3. Les contraintes suivent du = [u-u³+J(v-u)+alpha(x1²-x3²)]dt + sqrt(2D)dW_u et dv = [v-v³+J(u-v)+alpha(x2²-x3²)]dt + sqrt(2D)dW_v, avec bruits indépendants. Après relaxation des observables, le potentiel est U=(u²-1)²/4+(v²-1)²/4+J(u-v)²/2.

Pour J>1/2, deux minima A=(-1,-1) et B=(1,1) et une séparatrice u+v=0. Pour J<1/3, quatre attracteurs existent. Ces bifurcations et la métastabilité du potentiel quartique couplé sont connues (Berglund, Fernandez et Gentz, 2007 ; Berglund et Gentz, 2010). Au voisinage de J=1/2 la formule classique d'Eyring–Kramers n'est pas uniforme ; la courbure transverse doit être grande devant sqrt(D).

## TO-H4 : discriminant orbital

Sur des observables fixées, des champs F_A et F_B colinéaires par un facteur positif peuvent décrire les mêmes orbites orientées. Des rapports de durées finies ne sont pas invariants sous un changement non linéaire de temps.

Posons p_i=-log(x_i/x_i(0)). Alors dp3/dp1=exp(-2u-v). Pour epsilon>0, I_epsilon=p3(tau_epsilon)/epsilon, où tau_epsilon est le premier passage de p1 à epsilon. Cette quantité est invariante trajectoire par trajectoire sous une reparamétrisation croissante commune. Au voisinage de A et B, elle tend respectivement vers exp(3) et exp(-3). Les deux organisations partagent les mêmes équations fondamentales dans l'espace joint.

Le changement d'horloge s=p1 conduit au générateur L_s=exp(-u)L_t : dérive multipliée par exp(-u), amplitude de diffusion par exp(-u/2).

## Résultats exploratoires et réplication

Les cinq premières séries couvrent TO-H4 :
- [Métastabilité et taux à temps fixe](controles/README.md)
- [Discriminant à progression fixée](orbital/README.md)
- [Audit du classement et intégration en horloge interne](audit/README.md)
- [Détection aveugle et agrégation causale](detection/README.md)
- [Reconstruction, filtrage et prédiction](filtrage/README.md)

Les contrôles suivants couvrent [TO-H5 : robustesse, calibration et valeur prédictive](TOH5/README.md).

Python 3, NumPy, pandas, SciPy et scikit-learn. Installer les dépendances avec `python -m pip install -r 11_Temporalisation/requirements.txt` depuis la racine du dépôt, puis exécuter les scripts indiqués dans chaque série, depuis son dossier. Le [workflow manuel](https://github.com/dalozedidier-dot/VDT/actions/workflows/temporalisation.yml) régénère les tables. Les fichiers CSV sont des résultats simulés. Les intervalles bootstrap des contrôles multi-graines incluent aussi la variabilité des réalisations testées, mais pas toute l'incertitude du modèle.

À J=0,6, D=0,20, epsilon=0,20, l'audit rapporte une moyenne de 14,571 contre 0,162 après classement au début de la mesure. Sans franchissement discret de la séparatrice : 15,285 contre 0,127. Par préparation initiale : 9,368 contre 5,309. Le conditionnement sur la survie n'est pas une comparaison à durée physique identique. Un franchissement discret ne prouve pas une transition engagée et peut manquer des recroisements.

## Reconnaître, reconstruire, détecter, prédire

Ces quatre problèmes sont distincts. La notation TO-H4a désigne l'identification d'une organisation ; TO-H4b désigne la détection de sa transformation. Une bonne classification ne démontre ni une détection précise des transitions ni un gain prédictif.

**Reconstruction idéale.** Posons a=ln(dp2/dp1)=v-u, b=ln(dp3/dp1)=-2u-v. Alors u=-(a+b)/3, v=(2a-b)/3. La matrice a un déterminant de 3 ; l'application de sortie sur les deux ratios positifs est inversible. Deux observables ne donnent qu'une combinaison instantanée, mais cela ne prouve pas une non-identifiabilité dynamique. Dans le modèle diffusif idéal, d[b]_s/ds=10D exp(-u), avec s=p1, ce qui donne théoriquement une seconde information lorsque D>0 est connu et la variation quadratique résolue. Ce dernier argument est analytique, non validé par les simulations de mesure.

| Axe | Résultat et statut |
|---|---|
| TO-H4a : classification aveugle | 89,95 % d'exactitude équilibrée pour D=0,20 sans bruit de lecture ; deux classes imposées, même mécanisme à l'apprentissage et au test. |
| TO-H4b : transitions | 44 événements retrouvés sur 100, 433 alertes, précision 10,16 %, rappel 44 % avec tolérance de deux fenêtres. Résultat insuffisant. |
| Reconstruction | Filtre à trois observables, D=0,20, sigma=0,05 : RMSE u=0,213, v=0,260 ; inversion naïve 2,101 et 3,159. Le filtre connaît les équations et p1 est exact. |
| Prédiction | Même configuration : RMSE p2 0,0172 contre 0,0588 (persistance), p3 0,2262 contre 0,2388. À sigma=0,01, le filtre ne surpasse pas systématiquement la persistance. |
| Transitions filtrées | Seulement sept transitions engagées de référence à D=0,20 ; comparaison des performances non concluante. |

La détection utilise 512 trajectoires d'apprentissage et 7168 trajectoires de test (4096 + 3072), avec lectures répétées à différents niveaux de bruit. Le filtrage utilise 320 trajectoires physiques simulées (160 par intensité D), réutilisées pour les comparaisons de capteurs et de bruit ; 192 particules par trajectoire et 60 fenêtres.

Les résultats sont conditionnels au modèle construit. L'estimation du nombre de classes, la robustesse à un mécanisme concurrent, un modèle transitoire causal, la convergence forte en temps interne restent à tester ; les témoins autorégressifs et latents ont depuis été étudiés dans TO-H5. Les simulations de filtrage sont en temps interne s (bruit multiplicatif), Euler–Maruyama, et non en temps physique additif ; le schéma de Milstein multidimensionnel complet n'est pas implémenté. Le protocole discret et bruité dépend de la cadence de lecture même si l'invariant idéal ne dépend pas de l'horloge.

## Bilan corrigé : TO-H5

La représentation explicite des contraintes améliore certaines prévisions dans le régime synthétique D=0,05, sigma=0,05 : +10,48 % face à AR et +7,64 % face à ExtraTrees sur 512 trajectoires réservées (une réalisation physique, 1536 particules). Toutefois le concurrent à deux log-taux latents persistants, appris sans les équations physiques, réduit le gain à +2,011 % [1,511 ; 2,594] (cinq réalisations par filtre, mêmes 512 trajectoires). Cet intervalle descriptif est entièrement dans la marge pratique de ±5 % : **la supériorité pratique de la structure organisationnelle spécifique n'est pas établie**. Le contrôle hors famille donne -1,083 % [-2,388 ; 0,243] sur 128 nouvelles trajectoires, deux réalisations par filtre. Aucun gain significatif dans ce stress. Il ne s'agit pas d'une réplication indépendante supplémentaire des 512 trajectoires.

Les résultats de prédiction TO-H5 concernent les niveaux futurs bruités à un pas, avec score moyen des gains relatifs de RMSE par canal, à la différence des incréments latents des premiers tests TO-H4. La calibration de D reste insuffisante malgré l'amélioration du filtre auxiliaire. L'augmentation du nombre de particules et la normalisation log des poids améliorent l'inférence sans prouver sa convergence. Les résultats négatifs du filtre oracle ne démontrent pas une limite informationnelle fondamentale. L'ambiguïté D exp(-u) concerne la seule variation quadratique, pas nécessairement la vraisemblance complète.

L'existence, l'identifiabilité, la reconstructibilité, la calibration, la prédictivité et l'utilité ne s'impliquent pas automatiquement. La portée explicative doit être distinguée de l'efficacité prédictive. Aucune réalisation physique indépendante, aucune prédiction cosmologique quantitative discriminante, aucune supériorité à budget égal n'est établie.

## Prolongement : alignement, TO-H6 et transformation endogène

Les [nouveaux contrôles d'alignement](TOH5/alignement/README.md) montrent que les deux log-taux latents appris sont reliés à u,v par une transformation linéaire inversible. À coût d'inférence rapproché sur 256 nouvelles trajectoires, gain prédictif physique +2,084 % [1,461 ; 2,753], équivalence pratique à ±5 %. Après recalibrage affine du concurrent, le gain reconstructif est de 16,87 % sur u et 22,06 % sur v. Les corrélations canoniques des scores estimés et vrais sont 0,9896 et 0,6120 ; l'alignement des directions côté vérité avec les modes symétrique et antisymétrique (0,9997 et 0,9923 en valeur absolue) ne mesure pas leur reconstruction. La structure physique et la dynamique apprise sont deux représentations organisationnelles, pas une comparaison avec/sans organisation.

Le [module TO-H6](TOH6/README.md) introduit le transfert interventionnel. Le modèle à structure partielle apprend ses paramètres, mais bénéficie d'états complets exacts, comme le concurrent polynomial. La réduction d'erreur interventionnelle est conditionnelle à ce protocole ; elle ne démontre ni causalité physique indépendante ni transfert à partir des seules observables bruitées.

D est déjà biaisé dans le régime nominal à fenêtre courte (0,1362 pour 0,05 vrai). À sigma=0,05 connu et s=3,6, D moyen 0,0710 ; sous-estimer sigma=0,10 à 0,05 donne 0,2137. L'identification continue et calibrée reste ouverte. Ne pas confondre masse postérieure vraie, calibration SBC et identifiabilité structurelle.

Le [test de reconfiguration médiée par l'activité](TOH6/endogene/README.md) compare des préparations externes de x, puis restaure les mêmes observables sans toucher directement aux contraintes. Pour D=0,03, alpha=5 ou 20, les 512 trajectoires activite_12 sont en B aux quatre temps de suivi, les témoins en A. Pour alpha=0, les contraintes coïncident entre branches à bruit commun. La persistance est bornée à l'horizon et aux instants observés. Les attracteurs préexistent : il ne s'agit pas de création d'une loi ni d'autonomie complète.

## Signature temporelle endogène et TO-H6 indirect

Le [contrôle de signature post-restauration](TOH6/signature/README.md) complète le test endogène : après vingt unités de suivi et seconde restauration commune, I_epsilon mesuré par premier passage de p1 diffère (19,5381 contre 0,05555 pour alpha=5, D=0,03, epsilon=0,20, départ A), facteur ~352 ; alpha=0 supprime exactement le contraste apparié. Le seuil probabiliste p=0,5 est proche de alpha=1,78 dans ce protocole ; les cycles A→B→A sont possibles par préparation inverse. Les attracteurs préexistent, le rythme commun ne change pas les rapports de progression. Ce résultat est une preuve de possibilité dans le modèle, pas une nouvelle loi ni une autonomie démontrée.

Les contrôles TO-H6 de forme montrent une robustesse partielle. Le pilote indirect, avec reconstruction commune depuis les seules observations bruitées et actions connues, donne un gain de +36,83 % à sigma=0,01 mais un désavantage de -22,18 % à sigma=0,05 (horizon physique t=0,50, apprentissage interventionnel). D choisi=0,01 au lieu de 0,05 vrai ; calibration et assimilation séquentielle après action restent ouvertes. Voir le [bilan TO-H6](TOH6/README.md) et le [workflow](https://github.com/dalozedidier-dot/VDT/actions/workflows/toh6.yml).

## Limites et prochaines étapes

- Compléter la convergence numérique, le bruit sur p1 pour le filtre, et la validation croisée sur des mécanismes distincts ; distinguer persistance, reconstruction, détection et prédiction.
- Contrôler les préparations et les effets de projection ; ne pas assimiler une différence de lois conditionnelles à un changement de générateur fondamental.
- Positionner le protocole par rapport aux réseaux adaptatifs (Gross et Blasius, 2008 ; Berner et al., 2023) et aux processus quantiques multi-temps (Pollock et al., 2018).
- Physique quantique : étudier une contrainte réellement endogène, en distinguant le self-trapping et la rétroaction déjà connus. Le travail de Barontini sur les atomes froids est un point de comparaison, pas une validation de TO-H4.
- Cosmologie : relier une organisation gravitationnelle définie à des observables telles que d ln G / d ln a. Le [programme cosmologique existant](../09_Cosmologie/README.md) et le [test d'accélération](../09_Cosmologie/acceleration/README.md) restent distincts. Aucune prédiction cosmologique discriminante n'est dérivée ici.

L'originalité du programme doit être établie par comparaison bibliographique et confrontation physique indépendante. Les simulations seules ne démontrent ni une loi générale du réel ni l'origine de l'accélération cosmique.
