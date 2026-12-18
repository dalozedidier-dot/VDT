# Reproduire les calculs

Depuis la racine du dépôt, dans un environnement Python 3.12 isolé, installer les dépendances puis lancer les tests.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s 05_Code -v
python 05_Code/run.py --out offline.json
python 05_Code/run.py --download --catalogs cache --out reproduction.json
```

La commande hors ligne reproduit les exemples, les simulations et le calcul sur les effectifs publiés. La dernière commande contacte les trois archives et télécharge quatre extraits. Pour utiliser les fichiers déjà obtenus, retirer `--download`. Comparer les empreintes SHA-256 et les statistiques à [run.json](../06_Results/run.json). Une évolution des tables ou du format CSV peut changer les empreintes.

Pour les séries externes, ajouter `--series chemin.csv` selon le [format décrit](../04_Real_Data/README.md). GitHub Actions exécute la partie hors ligne et conserve son rapport. Une nouvelle exécution des mêmes calculs vérifie leur reproductibilité. Une réplication scientifique exige des données indépendantes.
