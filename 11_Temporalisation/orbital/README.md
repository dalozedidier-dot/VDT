# Discriminant à progression fixée

Exécuter `python test_orbital.py` dans ce dossier pour reproduire [resultats.csv](resultats.csv).

Six lots de 4096 trajectoires (dont un déterministe) ; J=0,6, alpha=1, relaxation de 20 unités ; x1=x2=x3=0,05 au début de la mesure. Classement par signe de u+v au début du sondage. Seuils epsilon=0,05 / 0,2 / 0,5 de p1, p_i=-log(x_i/x_i(0)). Interpolation au premier franchissement et horizon maximal de 50. Pas 0,01, contrôle 0,005 pour D=0,1. L'indicateur est p3/epsilon au passage de p1=epsilon.

Les IC à 95 % sont des intervalles bootstrap percentile des moyennes (1000 réplications). q05 et q95 sont les quantiles individuels. L'horloge alternative positive conserve la même trajectoire discrète par construction ; ce n'est pas une simulation indépendante. Les franchissements de la séparatrice observés avant le pas final ne sont pas assimilables à des transitions engagées. Toutes les trajectoires finies sont incluses ; voir l'[audit complémentaire](../audit/README.md).

Le test porte sur les lois des trajectoires observables conditionnées par l'organisation, et non sur la modification d'une loi fondamentale.
