# Épreuves du cadre VDT

[Annexe scientifique en PDF](VDT_Annexe.pdf) · [Annexe Word](VDT_Annexe.docx) · [Contrôles complémentaires](AUDIT.md)

[Résultats en PDF](VDT_Resultats.pdf) · [Version Word](VDT_Resultats.docx) · [Méthodes et sources](LIRE.md)

## Ce que prédit la couverture

Sur les données de [Kriukov et al.](https://doi.org/10.4121/0ef4bcb9-09e0-4a74-9fa1-21d467f951f4), deux parcours servent à ajuster les modèles et le troisième à les évaluer. Chaque série est réservée à tour de rôle. Avec un séjour de 60/13 min, le gain moyen de Brier atteint **−0,001887** à poids égal par parcours. Avec l’état initial simulé, le gain moyen vaut **−0,001857** au même seuil de 20 µM. Une valeur positive favoriserait la cinétique enrichie. Ce test porte sur l’activité en fin de palier. Les trois parcours ne suffisent pas à établir un avantage après récupération.

| Question | Fichiers |
|---|---|
| Le choix de la série change-t-il les conclusions ? | [Rotation](rotation.csv), [seuils et temps de séjour](robustesse_scores.csv), [prévisions](previsions.csv) |
| Dans quelles conditions les trajectoires divergent-elles ? | [19 variantes](plages.csv), [1 159 paires](sensibilite.csv), [trois solveurs](controle.csv) |
| Les réponses restent-elles distinctes après convergence ? | [Délais](attente.csv), [défis](panel.csv), [impulsions simulées](kriukov12B.csv) |
| Que permet le bilan de liaison ? | [Flux et entropie locale](flux.csv) |
| Comment traiter les censures ? | [Bornes descriptives](selection.py) |

## Exécution avec Python 3.12

Depuis la racine du dépôt, dans un environnement virtuel dédié, exécuter les commandes suivantes.

```sh
python -m pip install -r 15_Enzymes/requirements.txt
python -m unittest discover -s 15_Enzymes -v
python -m unittest discover -s 05_Code -v
python -X utf8 15_Enzymes/replication.py
```

Les tests unitaires fonctionnent hors ligne après installation. La dernière commande récupère le dépôt 4TU dans un répertoire temporaire, vérifie le fichier Origin par SHA-256, extrait trois séries et recalcule les dix tableaux publiés. Les références du dépôt restent intactes. Les empreintes des séries ignorent uniquement la différence de fin de ligne entre Windows et Linux. La comparaison numérique utilise des tolérances absolue et relative de 10⁻⁶. Les seuils de décision, la conservation de matière, la concordance des solveurs et les résultats défavorables font aussi l’objet de tests distincts.

Pour rejouer les calculs sans réseau, fournir le fichier OPJU de la version 1 en argument.

```sh
python -X utf8 15_Enzymes/replication.py "Dataset15_Experimental data.opju"
```

Le calcul ionique est une adaptation Python limitée au néodyme seul. Les données individuelles de liaisons et les paramètres inverses nécessaires au bilan total d’entropie restent indisponibles. L’extraction du projet Origin est spécifique à cette version et reste à comparer avec un export natif indépendant.
