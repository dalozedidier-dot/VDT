# Métastabilité et premier test de temporalisation

Exécuter depuis ce dossier : `python test_h4.py`. Le script reproduit [sorties.csv](sorties.csv) et [h4.csv](h4.csv) ; il écrase ces fichiers localement.

- Horizon de 100 unités, 512 trajectoires par minimum pour les sorties, rayons de destination 0,2 / 0,3 / 0,4 ; pas 0,02 et contrôles 0,01.
- Origine : 0=A=(-1,-1), 1=B=(1,1), 2=C=(-sqrt(1-2J),sqrt(1-2J)), 3=D=(sqrt(1-2J),-sqrt(1-2J)). Les deux derniers minima existent pour J<1/3.
- `exposure` est la somme des temps observés, censurés au premier passage dans une boule autour d'un autre minimum ou à 100. `events` compte ces passages et `to0` à `to3` leurs destinations.
- Test de taux : relaxation de 20 unités, classement par minimum le plus proche dans un rayon de 0,45, restauration x_i=0,05, fenêtre h=0,1. Rapport des moyennes des taux k3/k1, bootstrap percentile à 95 % (1 000 réplications).

Les taux mesurés à temps fixe ne constituent pas un invariant sous un changement de temps dépendant de l'état. Voir le [test orbital](../orbital/README.md).

Le potentiel quartique est connu : Berglund et Gentz, *The Eyring–Kramers law for potentials with nonquadratic saddles*, 2010, exemple 4.1.
