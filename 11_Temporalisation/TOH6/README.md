# TO-H6 — Transfert interventionnel et transformation médiée par l'activité

Didier Daloze — 22 décembre 2026. Extension exploratoire de VDT, distincte du socle H1–H7. Tous les résultats sont synthétiques. TO-H6 est une hypothèse proposée : une représentation explicite des mécanismes organisationnels peut améliorer l'anticipation des conséquences d'interventions même si son avantage prédictif observationnel est faible.

## Étapes et résultats

| Étape | Résultat et portée |
|---|---|
| [Alignement latent et stress multiples](../TOH5/alignement/README.md) | Les deux log-taux latents appris sont liés aux contraintes nominales par une transformation linéaire inversible. Gain reconstructif du filtre physique après recalibrage affine : 16,87 % sur u et 22,06 % sur v. Gain prédictif à coût rapproché +2,084 % [1,461 ; 2,753], équivalence pratique à ±5 %, pas à ±2 %. |
| [Diagnostic modal et transfert interventionnel](interventions/README.md) | Première corrélation canonique 0,9896, seconde 0,6120 ; alignements des directions côté vérité avec les modes symétrique et antisymétrique 0,9997 et 0,9923 en valeur absolue. Ces dernières valeurs ne mesurent pas la reconstruction. Comparaison oracle physique contre dynamique gaussienne apprise : contrôle de propagation à état initial exact. |
| [Identification de D, reconfiguration et TO-H6 partiel](endogene/README.md) | Observation prolongée et stress sur sigma ; comparaison de modèles à paramètres appris ; transformation médiée par activité, avec alpha=0 comme témoin. |
| [Signature temporelle, seuil, cycle et TO-H6 indirect](signature/README.md) | Signature post-restauration mesurée sur les observables, seuil probabiliste et cycle inverse, stress de forme, pilote à observations bruitées. |

## Diagnostic de D : correction d'interprétation

Le biais nominal existe déjà avec les équations correctes et sigma connu : D moyen 0,1362 pour D vrai 0,05, prior discret uniforme {0,05 ; 0,20 ; 0,35}, 96 trajectoires et fenêtre courte. Les stress fonctionnels antérieurs ne sont pas appariés avec ce lot. On ne peut donc pas attribuer tout le biais à la seule erreur de mécanisme.

Dans le nouveau contrôle apparié, D vrai 0,05, sigma vrai et supposé 0,05, l'estimation moyenne atteint 0,0710 à s=3,6, masse moyenne sur D vrai 0,8804. Avec sigma vrai 0,10 supposé 0,05, elle atteint 0,2137. Le filtre reste moins performant à faible bruit de lecture malgré sigma correctement spécifié ; une explication numérique reste à isoler. La masse postérieure vraie ne constitue pas une couverture d'intervalle. La non-identifiabilité structurelle de D n'est pas démontrée ; une estimation continue calibrée à partir des seules observables ne l'est pas davantage. D demeure un paramètre de nuisance insuffisamment identifié dans ce protocole.

Lorsque les états internes exacts sont disponibles en apprentissage supervisé (autre protocole), les quatre modèles retrouvent D entre 0,04961 et 0,04968. Cela ne valide pas son inférence à partir d'observables bruitées.

## TO-H6 : transfert interventionnel

À l'horizon physique t=0,50, RMSE de réponse 0,08637 pour le polynôme générique appris sans interventions, 0,05668 avec interventions ; 0,03068 et 0,02237 pour la structure partielle correspondante. Les deux modèles apprennent les paramètres de dérive et D, connaissent les taux et la forme de diffusion, et disposent des états complets exacts pendant l'apprentissage et l'initialisation du test. La structure partielle a quatre coefficients de dérive, le polynôme 112 coefficients ; budgets et complexités non égalisés. Les références Monte-Carlo ne démontrent pas la convergence formelle. L'expérience soutient TO-H6 dans ce modèle supervisé particulier ; le transfert à partir d'observables bruitées et la robustesse font l'objet du pilote complémentaire ci-dessous ; la réalisation physique indépendante reste ouverte. Les horizons en s du premier test ne sont pas comparables directement aux horizons en t du second.

## Transformation endogène médiée par l'activité

Les trois préparations d'activité sont imposées extérieurement ; les contraintes commencent dans le même attracteur A et ne sont pas perturbées directement. Après deux unités de temps physique, x1=x2=x3=0,05 dans les trois branches. Les bruits sont appariés.

Pour D=0,03 et alpha=5 ou 20, les 512 trajectoires de la branche activite_12 sont en B à la restauration puis aux temps de suivi 1, 5 et 20 ; les témoins restent en A à ces temps. Avec alpha=0, les contraintes coïncident exactement entre branches sous bruit commun. La persistance est constatée aux temps discrets testés, pas continûment ni indéfiniment. Les attracteurs existaient déjà : changement d'organisation via rétroaction interne, et non création d'une loi ou preuve d'autonomie complète. Dans ce premier test, les ratios futurs ne sont pas mesurés séparément ; le nouveau contrôle ci-dessous complète précisément ce point.

## Signature temporelle après restauration et réversibilité

Le [nouveau module signature](signature/README.md) mesure les relations de progression des observables après une seconde restauration à t=22. Pour D=0,03, alpha=5, epsilon=0,20, départ A, I moyen 19,5381 (témoin) contre 0,05555 (activité 12), soit un facteur d'environ 352. Le ratio géométrique apparié vaut 0,002808 [0,002767 ; 0,002851]. À alpha=0, égalité exacte sous bruit commun. L'invariant est calculé par premier passage de p1, pas déduit de l'état vrai des contraintes. Le contrôle de changement d'horloge reparamètre les mêmes incréments ; il vérifie une identité algébrique.

Sur 512 trajectoires par configuration, la fraction en B au suivi tardif passe de 21,48 % à alpha=1,5 à 47,07 % à 1,75, 73,24 % à 2 et 100 % à 3. Le seuil descriptif p=0,5 est proche de 1,78 dans ce protocole, pas une constante universelle ni une bifurcation de la loi dynamique. À alpha=2, 378/512 trajectoires effectuent un cycle A→B→A avec préparation inverse ; à alpha=3,5,20, 512/512. Les attracteurs préexistent. Les préparations et restaurations sont externes ; le changement des contraintes est médié par l'activité interne. Le retour de bassin n'est pas une inversion microscopique du temps. La persistance n'est établie qu'aux horizons testés.

## TO-H6 : formes incorrectes et observations bruitées

Le contrôle de forme réutilise les états réservés du test supervisé (diagnostic, pas confirmation indépendante). À t=0,50 avec apprentissage interventionnel, RMSE 0,02237 pour la forme correcte, 0,02616 avec rétroaction linéaire, 0,02931 sans rétroaction, 0,05668 pour le générique, 0,17958 pour le quintique et 0,17528 sans couplage. L'avantage dépend de la pertinence des hypothèses de dérive ; le test sans rétroaction concerne des interventions directes dans un régime peu actif, et ne contredit pas le témoin alpha=0 du test endogène.

Le pilote indirect utilise seulement les observations bruitées pour l'apprentissage et l'initialisation nominale, avec loi de lecture, horloge physique et action connues. À t=0,50, critère de contraste des log-progressions, gain de la structure partielle face au polynôme après apprentissage interventionnel : +36,83 % [30,28 ; 42,09] pour sigma=0,01, et -22,18 % [-37,48 ; -10,38] pour sigma=0,05. À bruit plus élevé, le générique est meilleur ; une initialisation exacte diagnostique ne supprime pas le désavantage. Le paramètre de nuisance D sélectionné vaut 0,01 dans toutes les configurations (vrai 0,05). Le résidu naïf de dérive n'est pas un estimateur valide de D avec un lag de 0,1. Les intervalles sont descriptifs, sans correction multiple. Le pilote ne réalise pas l'assimilation séquentielle après action ; le filtre complet calibré et la validation physique restent ouverts.

## Réplication et limites

Les sept programmes et leurs six copies de dépendances historiques, ainsi que les 19 tableaux CSV des étapes précédentes, ont été vérifiés par empreinte Git. Le module signature ajoute six scripts, 24 CSV et les dépendances épinglées, tous vérifiés par empreinte Git ; les quatre NPZ historiques restent dans l'archive de conversation. Les données binaires NPZ et les journaux originaux restent dans les archives de conversation ; ils ne sont pas transférés ici. Le [workflow dédié](https://github.com/dalozedidier-dot/VDT/actions/workflows/toh6.yml) régénère les sorties et les NPZ, sans modifier les tableaux historiques sur la branche principale. Son exécution GitHub intégrale reste à vérifier. Les temps d'exécution et le choix du budget rapproché peuvent varier selon le matériel.

Les protocoles ont été définis localement avant les calculs concernés (diagnostics post hoc indiqués), sans préenregistrement externe. Les conclusions portent sur les mécanismes simulés. Aucune validation indépendante, ni prédiction cosmologique quantitative discriminante, n'est établie.
