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

## Contrôle du téléchargement

Après extraction de vdt-complet, ouvrir un terminal dans le dossier contenant SHA256SUMS.json. La commande suivante utilise uniquement la bibliothèque standard de Python 3.12.

```sh
python 05_Code/bundle.py verify .
```

Le contrôle compare les empreintes des fichiers avec le manifeste et signale les fichiers absents ou supplémentaires. Les caches Python sont ignorés. Le manifeste contrôle les altérations accidentelles. Pour vérifier la provenance, rapprocher le commit et le numéro d’exécution dans execution/provenance.json de ceux affichés par GitHub.

Chaque exécution recalcule les simulations, les exemples, les statistiques de la fiche 286 et la synthèse du registre. Les sorties hors ligne doivent correspondre aux références avec une tolérance absolue de 10⁻¹² pour les flottants. Les tests recalculent aussi les contrastes journaliers de Rubin. Les catalogues et les fiches originales restent chez leurs producteurs. Les [instructions de réplication](extension.md) permettent de régénérer les analyses à partir de ces sources. Pour les quatre extraits spatiaux, utiliser la commande avec --download indiquée plus haut.
