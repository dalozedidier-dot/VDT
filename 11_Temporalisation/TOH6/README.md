# TO-H6 — Transfert interventionnel et transformation médiée par l'activité

Didier Daloze — 22 décembre 2026. Extension exploratoire de VDT, distincte du socle H1–H7. Tous les résultats sont synthétiques. TO-H6 est une hypothèse proposée : une représentation explicite des mécanismes organisationnels peut améliorer l'anticipation des conséquences d'interventions même si son avantage prédictif observationnel est faible.

## Étapes et résultats

| Étape | Résultat et portée |
|---|---|
| [Alignement latent et stress multiples](../TOH5/alignement/README.md) | Les deux log-taux latents appris sont liés aux contraintes nominales par une transformation linéaire inversible. Gain reconstructif du filtre physique après recalibrage affine : 16,87 % sur u et 22,06 % sur v. Gain prédictif à coût rapproché +2,084 % [1,461 ; 2,753], équivalence pratique à ±5 %, pas à ±2 %. |
| [Diagnostic modal et transfert interventionnel](interventions/README.md) | Première corrélation canonique 0,9896, seconde 0,6120 ; alignements des directions côté vérité avec les modes symétrique et antisymétrique 0,9997 et 0,9923 en valeur absolue. Ces dernières valeurs ne mesurent pas la reconstruction. Comparaison oracle physique contre dynamique gaussienne apprise : contrôle de propagation à état initial exact. |
| [Identification de D, reconfiguration et TO-H6 partiel](endogene/README.md) | Observation prolongée et stress sur sigma ; comparaison de modèles à paramètres appris ; transformation médiée par activité, avec alpha=0 comme témoin. |

## Diagnostic de D : correction d'interprétation

Le biais nominal existe déjà avec les équations correctes et sigma connu : D moyen 0,1362 pour D vrai 0,05, prior discret uniforme {0,05 ; 0,20 ; 0,35}, 96 trajectoires et fenêtre courte. Les stress fonctionnels antérieurs ne sont pas appariés avec ce lot. On ne peut donc pas attribuer tout le biais à la seule erreur de mécanisme.

Dans le nouveau contrôle apparié, D vrai 0,05, sigma vrai et supposé 0,05, l'estimation moyenne atteint 0,0710 à s=3,6, masse moyenne sur D vrai 0,8804. Avec sigma vrai 0,10 supposé 0,05, elle atteint 0,2137. Le filtre reste moins performant à faible bruit de lecture malgré sigma correctement spécifié ; une explication numérique reste à isoler. La masse postérieure vraie ne constitue pas une couverture d'intervalle. La non-identifiabilité structurelle de D n'est pas démontrée ; une estimation continue calibrée à partir des seules observables ne l'est pas davantage. D demeure un paramètre de nuisance insuffisamment identifié dans ce protocole.

Lorsque les états internes exacts sont disponibles en apprentissage supervisé (autre protocole), les quatre modèles retrouvent D entre 0,04961 et 0,04968. Cela ne valide pas son inférence à partir d'observables bruitées.

## TO-H6 : transfert interventionnel

À l'horizon physique t=0,50, RMSE de réponse 0,08637 pour le polynôme générique appris sans interventions, 0,05668 avec interventions ; 0,03068 et 0,02237 pour la structure partielle correspondante. Les deux modèles apprennent les paramètres de dérive et D, connaissent les taux et la forme de diffusion, et disposent des états complets exacts pendant l'apprentissage et l'initialisation du test. La structure partielle a quatre coefficients de dérive, le polynôme 112 coefficients ; budgets et complexités non égalisés. Les références Monte-Carlo ne démontrent pas la convergence formelle. L'expérience soutient TO-H6 dans ce modèle supervisé particulier ; le transfert à partir d'observables bruitées, la robustesse et une réalisation physique indépendante restent ouverts. Les horizons en s du premier test ne sont pas comparables directement aux horizons en t du second.

## Transformation endogène médiée par l'activité

Les trois préparations d'activité sont imposées extérieurement ; les contraintes commencent dans le même attracteur A et ne sont pas perturbées directement. Après deux unités de temps physique, x1=x2=x3=0,05 dans les trois branches. Les bruits sont appariés.

Pour D=0,03 et alpha=5 ou 20, les 512 trajectoires de la branche activite_12 sont en B à la restauration puis aux temps de suivi 1, 5 et 20 ; les témoins restent en A à ces temps. Avec alpha=0, les contraintes coïncident exactement entre branches sous bruit commun. La persistance est constatée aux temps discrets testés, pas continûment ni indéfiniment. Les attracteurs existaient déjà : changement d'organisation via rétroaction interne, et non création d'une loi ou preuve d'autonomie complète. Les ratios futurs ne sont pas mesurés par un test orbital séparé ici : b=-2u-v est calculé depuis l'état vrai.

## Réplication et limites

Les sept nouveaux programmes et leurs six copies de dépendances historiques, ainsi que les 19 tableaux CSV, ont été vérifiés par empreinte Git par rapport aux fichiers locaux. Les données binaires NPZ et les journaux originaux restent dans les archives de conversation ; ils ne sont pas transférés ici. Le [workflow dédié](https://github.com/dalozedidier-dot/VDT/actions/workflows/toh6.yml) régénère les sorties et les NPZ, sans modifier les tableaux historiques sur la branche principale. Son exécution GitHub intégrale reste à vérifier. Les temps d'exécution et le choix du budget rapproché peuvent varier selon le matériel.

Les protocoles ont été définis localement avant les calculs concernés (diagnostics post hoc indiqués), sans préenregistrement externe. Les conclusions portent sur les mécanismes simulés. Aucune validation indépendante, ni prédiction cosmologique quantitative discriminante, n'est établie.
