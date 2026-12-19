# Que prévoit l’histoire des captures à Portal ?

Pour six espèces, la fréquence des détections et le nombre moyen de captures aux six séances précédentes améliorent la prévision de la prochaine détection par rapport à la seule séance courante et à la saison. Ce gain se concentre sur les cas où aucun individu de l’espèce n’a été capturé à la séance courante.

| Début des fenêtres de test | Prévisions | Gain moyen | Après non-détection | Après détection | Gain face à deux séances connues |
|---|---:|---:|---:|---:|---:|
| 2005 | 5 958 | 0,00445 | 0,00848 | −0,00040 | 0,00158 |
| 2010 | 3 234 | 0,00534 | 0,00982 | −0,00067 | 0,00154 |
| 2015 | 2 046 | 0,00453 | 0,00930 | −0,00214 | 0,00109 |

Un gain positif correspond à une baisse du score de Brier, la moyenne des erreurs quadratiques sur les probabilités. Pour la coupure de 2010, le score passe de 0,10109 à 0,09576, contre 0,10119 avec deux variables aléatoires. Les 3 234 prévisions portent sur 539 fenêtres communes aux six espèces, dans 16 parcelles et 13 années. Les trois dates de coupure réutilisent une partie des mêmes données.

## Limites du gain

En espaçant les fenêtres pour éviter tout recouvrement sur une même parcelle, le gain face au modèle à deux séances vaut −0,00020, 0,00030 et −0,00178 dans l’ordre des trois coupures. Ajouter le nombre de séquences détection, non-détection, détection au modèle déjà enrichi dégrade ensuite la prévision pour les trois coupures espacées. L’expérience ne permet pas de reconnaître un effet propre du retour après perte.

La probabilité de capture dépend aussi des conditions de détection. Les variations du milieu, les ressources et les déplacements entre parcelles peuvent expliquer une partie du signal. Cette étude exploratoire porte sur une information prédictive apparentée à H2 et H7. Elle ne mesure ni la disparition locale, ni la filiation, ni une réponse à un défi expérimental réservé.

## Données et méthode

Les [relevés de Portal](https://github.com/weecology/PortalData/tree/18698ae96b0b2d47a88fdb3e0116af0aac75f834) proviennent du [projet décrit par Ernest et ses collègues](https://doi.org/10.1101/332783). Les codes DM, DO, PB, PP, OT et PM suivent la nomenclature du catalogue. Les fenêtres couvrent huit nouvelles lunes consécutives sur une parcelle témoin, avec 49 pièges par séance, sampled = 1 et qcflag = 1. Le programme exclut les séances anormales signalées par les codes 4, 5, 6, 10, 14 et 18, ainsi que les enregistrements 7, 8, 9, 11, 13, 15 et 17. Les séries comptent les captures par espèce.

Chaque régression logistique est ajustée séparément par espèce. Toutes les cibles d’apprentissage précèdent la coupure et la parcelle évaluée est exclue de l’apprentissage. La saison est représentée par le sinus et le cosinus du mois. La septième séance fournit le compte transformé par log(1 + x) et la présence observée. La huitième fournit la cible.

Dans le [tableau complet](portal.csv), current utilise la séance courante, history ajoute les deux résumés historiques, recent inclut les deux dernières séances et rich combine recent et les résumés. Le modèle order ajoute à rich le nombre de retours observés. Les colonnes older_gain et return_gain mesurent ces deux derniers apports successifs. Les intervalles descriptifs du gain principal proviennent de 5 000 rééchantillonnages par parcelle ou par année, séparément, sans réajustement. Ils ne corrigent pas simultanément les dépendances spatiales et temporelles.

## Reproduction depuis la racine de VDT

~~~bash
git clone https://github.com/weecology/PortalData.git cache/portal
git -C cache/portal checkout 18698ae96b0b2d47a88fdb3e0116af0aac75f834
python -m pip install -r requirements.txt pandas
python 10_Ecologie/portal.py cache/portal --check
~~~

## Température, précipitations et végétation

Le [contrôle environnemental](milieu.csv) reprend le même découpage par année et parcelle. La température et les précipitations proviennent des 60 jours précédant la date de référence du septième relevé lunaire. Une journée exige au moins 22 observations horaires et une fenêtre au moins 57 journées exploitables. Le dernier indice de végétation MODIS utilisé date de 30 à 75 jours avant cette référence. Ces variables décrivent le site, sans mesurer les ressources propres à chaque parcelle.

Avec la coupure de 2010 et les contrôles météo, le score de Brier passe de 0,09867 à 0,09359 sur 3 114 prévisions quand on ajoute l’histoire. Avec MODIS en plus, il passe de 0,10106 à 0,09512 sur 1 824 prévisions. Les échantillons ne sont pas identiques. Les termes quadratique et cubique ajoutés au compte courant transformé n’améliorent aucun des cinq scores agrégés. Ce contrôle de non-linéarité ne suffit pas à reconnaître ou à exclure un verrouillage. Les modèles de cette extension standardisent les variables sur l’apprentissage.

Lancer « python 10_Ecologie/milieu.py cache/portal --check » après récupération de la version indiquée plus haut.
