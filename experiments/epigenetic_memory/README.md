# EPI-VDT • Mémoire inflammatoire
[Phase 0.2 • Réanalyse régionale et audit clonal](phase2/README.md)

Analyse exploratoire de huit séries GEO, dont deux superséries. Les 67 empreintes de sources.csv portent sur 17 matrices de métadonnées, 19 fichiers de comptage et les 2 048 premiers octets de 31 pistes BigWig. Les fichiers sources restent chez les auteurs.

[PDF](EPI_VDT.pdf) · [Word](EPI_VDT.docx) · [Rapport scientifique](scientific_report.md) · [Plan et hypothèses](hypotheses.md) · [Résultats](results/) · [Données et empreintes](sources.csv)

## Réplication
Depuis ce dossier, dans un environnement Python 3.12 isolé, exécuter les commandes suivantes. Utiliser un cache dédié hors du dépôt. Le changement d’une empreinte arrête le calcul. Les métadonnées GEO peuvent être régénérées par le dépositaire. Comparer les versions avant toute mise à jour.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python analyse.py ../../../../cache-epi ./recalcul --download
python -c "import pathlib as p, pandas as d; [d.testing.assert_frame_equal(d.read_csv(f), d.read_csv(p.Path('recalcul')/f.name)) for f in p.Path('results').glob('*.csv')]"
python figure.py
```

La figure utilise les tables de référence. Les tests de vdt.py utilisent des données fictives. Les modèles M0 à M4 attendent des caractéristiques déterminées avant l’épreuve, sans information sur son issue. Aucune valeur prédictive biologique n’est attribuée à ces tests. Aucun fichier individuel humain ne figure dans le dépôt.
