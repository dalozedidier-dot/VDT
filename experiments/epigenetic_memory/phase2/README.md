# EPI-VDT 0.2 • Réanalyse régionale et audit clonal

[Annexe PDF](EPI_VDT_02.pdf) · [Word](EPI_VDT_02.docx) · [Rapport](scientific_report.md) · [Cinq tables](results/)

Les groupes définis par les auteurs donnent une concordance de rang supérieure pour les domaines durables dans cette réanalyse. La différence ne suffit pas à démontrer un gain prédictif biologique. Les identifiants de clones ne sont pas joints à la matrice ARN.

Depuis ce sous-dossier, avec Python 3.12 et un cache dédié hors du dépôt, exécuter les commandes suivantes. Le téléchargement inclut la matrice IGVF de 282 Mo. Le manifeste parent et celui de cette phase sont vérifiés. Les sources restent chez leurs dépositaires.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python replication.py ../../../../cache-epi --download
python graphique.py
```

La commande sans --download utilise un cache déjà renseigné. La régénération des fichiers par les dépositaires peut modifier les empreintes. Examiner toute différence avant de modifier le manifeste.

Le test R5 porte sur des données fictives. Les probabilités de réponse au panel sont apprises sur les séries internes. Le seuil et le panel doivent être fixés avant évaluation. Les prédicteurs de base sont fournis, y compris la variation antérieure. Le code ne traite ni les données censurées ni les ruptures comme des récupérations.
