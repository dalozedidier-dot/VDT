# Plan exploratoire du 18 décembre 2026

Ce document décrit les choix de la première exécution. Il ne constitue pas un préenregistrement indépendant.

## VDT-MICRO-01

Le simulateur produit 900 unités indépendantes. Les 600 premières servent à ajuster les régressions logistiques sur deux défis. Les 300 autres rencontrent deux défis distincts pour l’évaluation. Chaque unité dispose aussi de huit mesures initiales de réponse, chacune issue de douze tirages. Le seuil de couverture vaut 0,75. La variable latente influence ces réponses et, dans le scénario avec signal, la continuité future. Le témoin nul dépend uniquement de l’état initial.

M0 utilise cet état. Les modèles suivants ajoutent successivement le milieu, les ressources, la trace et la couverture. Deux concurrents ajoutent à M3 la moyenne du panel ou un bruit indépendant. Après la période de récupération, les deux modèles tardifs reçoivent l’état actualisé et le statut de perte. M5 reçoit aussi le retour simulé après perte. Le suivi est complet par construction.

Le gain est la baisse du score de Brier, calculée par unité sur ses deux défis puis moyennée. Les intervalles percentiles à 95 % reposent sur 2 000 rééchantillonnages appariés des unités de validation, à modèles et défis fixes. Le seuil de 0,01 sert à éprouver la règle de décision. Les contrastes sont exploratoires. Le biais moyen de probabilité mesure la calibration globale et l’aire sous la courbe ROC mesure la discrimination.

H2, H6 et H7 ont ici des contrôles numériques. H1 exige des délais de reprise, H3 les deux liens entre régime, déficit et issue future. H4 et H5 restent ouverts faute de données discriminantes. Aucun seuil biologique ni effectif confirmatoire n’est fixé.

## Organisation spatiale

Pour chaque objet, on retient son plus proche voisin sur la sphère. Le graphe orienté reste fixe au cours de 999 permutations des mesures entre positions. Pour Gaia, la statistique est l’opposé de la médiane des distances entre vecteurs de mouvement propre dans les coordonnées locales du petit champ. Pour DESI, elle est l’opposé de la médiane des écarts absolus de redshift. Pour Euclid, on moyenne le cosinus du double de la différence des angles pour respecter la symétrie à 180°.

Une valeur élevée correspond à une plus grande ressemblance. Le test unilatéral compte les permutations qui atteignent ou dépassent la valeur observée, avec une unité ajoutée au numérateur et au dénominateur. Une seconde permutation conserve les quadrants délimités par les médianes des coordonnées et, pour Gaia, deux classes de magnitude. La correction de Bonferroni porte sur les huit tests. Les versions Gaia se recouvrent. Leur comparaison renseigne sur la sensibilité au catalogue.

## Séries temporelles

Pour une cible dans une bande par instrument, le programme cherche la plus grande différence absolue standardisée entre moyennes pondérées par l’inverse des variances. Chaque côté comprend au moins cinq dates. Les 999 simulations sous flux constant reproduisent les incertitudes et répètent la recherche de la date. Les erreurs sont supposées gaussiennes indépendantes. Une cadence irrégulière, des erreurs corrélées ou une sélection sur détection peuvent modifier l’interprétation. Les deux séries sont traitées séparément. La date du maximum ne démontre pas à elle seule une rupture.
