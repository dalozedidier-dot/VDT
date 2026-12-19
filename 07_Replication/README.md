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

## Déclenchement des workflows

Les [onze workflows](../README.md#exécuter-une-analyse-sur-github) se lancent séparément. Sur main, une modification du code commun peut déclencher le socle et les simulations. Les changements des mesures BAO ou des scripts DESI déclenchent le calcul cosmologique hors ligne. Les tests de ces trois workflows s’appliquent également aux demandes de fusion qui touchent leur périmètre.

Le workflow d’accélération compare les mesures de Pantheon+ et de DESI sur demande ou à la modification du calcul, de ses données ou de ses dépendances sur main. Les calculs sur les distances externes, les récifs, les cultures et les contacts disposent chacun de leur propre workflow. Ils utilisent les [sources documentées](../04_Real_Data/Registre.md). Le workflow de Portal récupère les séries écologiques et contrôle leurs empreintes à chaque modification des scripts, des données de référence ou des dépendances sur main. Le workflow Pantheon+ et DESIVAST télécharge les six fichiers nécessaires aux trajets. Il se lance sur main quand ses scripts, ses tableaux CSV ou les dépendances du module changent. Pour vérifier une branche avant fusion, sélectionner cette branche dans le lancement manuel. Chaque workflow réagit aussi à une modification de son propre fichier.

Le workflow de réplication s’exécute sur demande, à la publication d’une étiquette commençant par v ou lorsque le manuscrit, le PDF, le programme de construction ou le workflow de réplication change sur main ou dans une demande de fusion. Il recalcule les contrôles hors ligne et inclut les tableaux de supernovæ déjà versionnés. Pour vérifier leur origine, consulter le calcul Pantheon+ du même commit ou le lancer séparément. Le dossier execution/workflows contient les définitions versionnées.

## Contrôle du téléchargement

Après extraction de vdt-complet, ouvrir un terminal dans le dossier contenant SHA256SUMS.json. La commande suivante utilise uniquement la bibliothèque standard de Python 3.12.

```sh
python 05_Code/bundle.py verify .
```

Le contrôle compare les empreintes des fichiers avec le manifeste et signale les fichiers absents ou supplémentaires. Les caches Python sont ignorés. Le manifeste contrôle les altérations accidentelles. Pour vérifier la provenance, rapprocher le commit et le numéro d’exécution dans execution/provenance.json de ceux affichés par GitHub.

La construction de l’archive recalcule les simulations, les exemples, les statistiques de la fiche 286 et la synthèse du registre. Les sorties hors ligne doivent correspondre aux références avec une tolérance absolue de 10⁻¹² pour les flottants. Les tests recalculent aussi les contrastes journaliers de Rubin. Les catalogues et les fiches originales restent chez leurs producteurs. Les [instructions de réplication](extension.md) permettent de régénérer les analyses à partir de ces sources. Pour les quatre extraits spatiaux, utiliser la commande avec --download indiquée plus haut.
