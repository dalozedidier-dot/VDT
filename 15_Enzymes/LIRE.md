# Épreuves du cadre VDT

Le complément scientifique figure dans VDT_Resultats.pdf et dans sa version Word. Ce dossier ne modifie pas l’article. Les résultats restent exploratoires.

## Reproduction

Utiliser Python 3.12 avec les versions indiquées dans requirements.txt. Depuis le répertoire extrait, exécuter les commandes suivantes. Pour une exécution étape par étape, préparer les séries en suivant la section Sources. Les calculs remplacent les CSV du même nom.

```
python simulation.py
python attente.py
python kriukov.py
python validation.py
python robustesse.py
python controle.py
python selection.py
```

Le script simulation.py produit sensibilite.csv, panel.csv et controle.csv. Le dernier fichier compare LSODA, BDF et Radau. Les unités sont la mM et l’heure, sauf indication contraire. Les scénarios k2fix gardent la dissociation à 66 par heure. Sfactor multiplie le substrat total initial. Le complexe inhibé commence à zéro. Le scénario STI transfère une constante du dépôt sous hypothèse. La colonne prep de controle.csv code A par 0 et B par 1. attente.py donne les 42 défis retardés à chaque délai. Les seuils ont été choisis à titre exploratoire.

## Sources

Les trois CSV expérimentaux proviennent de [Kriukov, Huskens et Wong, dépôt 4TU, version 1, CC0](https://doi.org/10.4121/0ef4bcb9-09e0-4a74-9fa1-21d467f951f4). Le fichier OPJU et les séries individuelles restent chez le dépositaire. Pour une exécution manuelle, télécharger la version 1 depuis le DOI et décompresser son fichier OPJU. Pour refaire l’extraction, lancer la commande suivante avant validation.py.

```
python extraire.py "Dataset15_Experimental data.opju"
```

Le lecteur ciblé vérifie l’empreinte du fichier, décode les blocs numériques compressés, contrôle les tailles et fins de blocs et conserve les valeurs manquantes. Les colonnes finales sans temps aligné sont vides et retirées. Les colonnes C et D ont des corrélations respectives de 0,957, 0,989 et 0,989 pour la montée, la descente et l’aller-retour. Ces contrôles internes ne remplacent pas une comparaison cellule par cellule avec un export officiel Origin. Les données de concentration ne sont pas les traces instrumentales d’absorbance. Les points extrêmes sont conservés.

Le script kriukov.py transpose le cas Nd seul des scripts SupplementaryFig12B du dépôt. Le bilan de spéciation est résolu par Newton. Le pas de conversion de 1 seconde est intégré analytiquement avec dilution. Les scripts MATLAB ne sont pas exécutés directement. La vérification interne porte sur le bilan total et la concordance des segments simulés avec la trajectoire recalculée. La réduction n’a pas été comparée à une sortie MATLAB indépendante.

validation.py conserve les deux parcours simples à 60/13 min. Les variantes 0, 1 et 2 appliquent respectivement 60/13, 5 ou 10 minutes à l’aller-retour. Les durées des paliers sont arrondies aux cinq minutes les plus proches. La régression est ajustée uniquement aux deux séries simples. Dans previsions.csv, les probabilités des séries simples sont donc internes à l’ajustement. Les scores de test portent uniquement sur les lignes aller_retour retenues pour une variante à la fois. robustesse.py recalcule les seuils et plages. controle.py produit rotation.csv avec réajustement par série et flux.csv pour la seule réaction réversible.

## Sélection

Sans argument, selection.py reproduit la borne sur les classes de [Kong et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3615084/) et un contrôle synthétique. Pour les données individuelles, utiliser python selection.py mesures.csv 30 avec un horizon de 30 unités de temps. Le fichier doit contenir une ligne par liaison initiale. Les champs groupe, survie, temps, rupture sont décrits dans le script. Les bornes de censure sont descriptives. Elles ne corrigent pas les différences de populations ni la variabilité d’échantillonnage.
