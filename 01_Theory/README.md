# Maintien et retour

Dans [VDT 0.8](../VDT_v0.8.pdf), pages 14 et 18, une organisation peut quitter un état de haute couverture H et le retrouver en passant par L. Une rupture D exclut la trajectoire. Le solveur impose le domaine de maintien à chaque pas, y compris au terme. À horizon nul, l’état doit appartenir à la fois au domaine et à la cible.

Le calcul retient à chaque étape la meilleure espérance parmi les actions disponibles. Il suppose un état entièrement observé et des actions communes à tous les états. Un seul noyau donne le cas sans choix. Pour A, le trajet H vers L puis H ajoute 0,24 à la probabilité de maintien de 0,49. Pour B, aucun retour depuis L ne contribue au résultat. Le test par énumération suit tous les chemins admissibles jusqu’à quatre pas.

La couverture Cp additionne les poids des défis dont la probabilité de réussite atteint le seuil p, puis divise cette somme par le poids total. Donner toute la probabilité d’exposition à E1 égalise les chances de continuité des deux organisations. Leurs couvertures à poids égaux restent respectivement de 0,5 et de 1.
