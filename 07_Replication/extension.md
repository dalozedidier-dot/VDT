# Reproduire les analyses du 18 décembre 2026

Utiliser Python 3.12 et les [dépendances](../requirements.txt) depuis la racine du dépôt. Les calculs hors ligne emploient des graines fixes. Les tests relisent aussi le registre des fiches et recalculent les contrastes journaliers de Rubin.

```powershell
python -m unittest discover -s 05_Code -v
python 05_Code/hypotheses.py
```

Pour un tableau externe conforme au [contrat des sept tests](../02_Preregistration/H1-H7.md), utiliser par exemple la commande suivante.

```powershell
python 05_Code/hypotheses.py --hypothesis H1 --csv mesures.csv
```

Les commandes suivantes utilisent PowerShell 7, Node.js 24 et le lecteur Parquet hyparquet 1.35.2. Elles téléchargent les sources publiques dans cache, puis régénèrent les rapports locaux. Les pages HTML sont lues comme du texte. Les scripts ne lancent aucun code contenu dans les fiches. Pour conserver le premier rapport, travailler dans une copie du dépôt.

```powershell
./05_Code/collect.ps1
python 05_Code/catalogue.py
./05_Code/observations.ps1
npm install --prefix cache --no-save --ignore-scripts hyparquet@1.35.2
node 05_Code/convert.mjs cache/node_modules/hyparquet/src/index.js
python 05_Code/observed.py
```

Le registre est fixé à 270 identifiants distincts. Un changement du catalogue exige de dater une nouvelle extraction. Comparer les empreintes des pages avec [le registre initial](../06_Results/catalogue.csv). Les archives originales et leurs conditions de réutilisation restent chez les producteurs. Le dépôt contient les programmes, les résultats dérivés et les empreintes. Les téléchargements réseau sont séparés des vérifications automatiques.

Pour Roman, les identifiants des produits correspondent aux visites 004001 à 004012 et 005001 à 005012 du premier passage analysé. Le journal de M13 donne l’heure de début de chaque visite. Pour Rubin, Fink peut retourner de nouvelles alertes après la date de collecte. Le programme applique la borne MJD TAI 61389,1573267083. Une mise à jour des traitements peut changer les données antérieures. Le rapport indique les sommes SHA-256 des fichiers sources pour rendre ces changements détectables.
