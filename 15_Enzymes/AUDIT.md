## Rectificatif et contrôles complémentaires

L’annexe décrit une lecture graphique de la figure 4a. La mention des séries Origin inexploitées vaut pour cette analyse seule. Le rapport de résultats exploite les colonnes du fichier Dataset15_Experimental data.opju du [dépôt 4TU](https://doi.org/10.4121/0ef4bcb9-09e0-4a74-9fa1-21d467f951f4). Ces deux lectures du même essai ne constituent pas deux réplications indépendantes. La chronologie de rédaction reste à établir.

Page 2 du rapport, lire « protocole de perte, de retour confirmé et de seconde épreuve commune » à la place du renvoi aux sections 11 et 12, absent de l’annexe en dix sections. Les données servent ici à prévoir une activité en fin de palier. Elles ne permettent pas de conclure à une mémoire après restauration.

La colonne B de Nd@3 donne successivement 0, 0,05, 0,1, 0,2, 0,3, 0,4, 0,5, 0,6 et 0,7 mM, puis les mêmes valeurs en sens inverse. Le script extraire.py vérifie les 17 paliers à chaque extraction.

### Que change la connaissance de l’état initial du palier ?

Le premier comparateur résumait la cinétique par la trypsine prédite en fin de palier. Dans test_audit.py, la régression reçoit aussi les concentrations totales initiales simulées de néodyme et de trypsine, la consigne et la durée. Le trypsinogène se déduit du bilan g + x = 101 µM. Cet état décrit le modèle réduit de kriukov.py. Une comparaison avec le réseau mécaniste complet reste ouverte.

À 60/13 min, chaque parcours est réservé une fois. La standardisation et la régression logistique (C = 1) utilisent uniquement les deux autres parcours. Au seuil de 20 µM, le gain de Brier vaut le score de référence moins le score avec couverture.

| Parcours réservé | Paliers retenus | Référence | Avec couverture | Gain |
|---|---:|---:|---:|---:|
| Montée | 9 | 0,029507 | 0,035865 | −0,006357 |
| Descente | 9 | 0,038766 | 0,038071 | +0,000696 |
| Aller-retour | 15 | 0,075851 | 0,075759 | +0,000092 |

À poids égal par parcours, le gain moyen atteint −0,002818, −0,001857, −0,001539 et −0,000828 aux seuils respectifs de 15, 20, 25 et 30 µM. La dégradation en montée suffit à effacer les deux gains à 20 µM. Ces trois parcours ont déjà servi à explorer les seuils.

### Quelle part du résultat dépend de la préparation ?

Le modèle suit le complexe inhibé j dès le premier calcul. Le nouveau contrôle place initialement 0 %, 50 % ou 100 % de l’inhibiteur disponible dans j. Chaque paire conserve x + c + j, g + c et i + j. L’appariement énergétique partiel est recalculé sur la fraction restante. L’inhibiteur total initial ne représente que 0,01167 µM. Les trois préparations donnent les mêmes neuf points sur 61 au-delà de 10 µM d’écart à 20 h, de 4,15 à 4,55 µM par pas de 0,05 µM. La grille ne résout pas un déplacement plus fin.

Dans plages.csv, porter K_M de 0,45 à 0,55 mM déplace la plage de 3,45 à 3,85 µM vers 4,95 à 5,35 µM. À k₂ fixé à 66 h⁻¹, aucun point ne franchit le seuil pour k₁ égal à 100 ou 400 mM⁻¹ h⁻¹. Ces variantes changent aussi le K_M implicite selon k₂ = k₁ K_M − kcat. Elles ne permettent pas d’isoler un effet propre de k₂.

À la référence, 3600/(200 × 0,5 + 3,3) ≈ 34,85 s décrit la relaxation locale de ES à concentrations libres fixées. Le changement de bassin peut persister après cette relaxation. La durée de la trace moléculaire et celle de sa conséquence sont deux observations distinctes.

Exécuter python -m unittest test_audit dans ce répertoire pour reproduire ces contrôles sur les prévisions archivées. La réplication intégrale vérifie séparément ces prévisions depuis les données sources.
