# Audit scientifique et technique du dépôt VDT

**Les résultats enzymatiques sont reproductibles dans le modèle réduit. Le gain prédictif spécifique de la méta-viabilité reste indéterminé.** La principale lacune de diffusion concerne la branche épigénétique. Son archive de réplication laisse de côté toute l’étude alors que la vérification réussit.

## Mise à jour après les fusions

La [branche principale après fusion](https://github.com/dalozedidier-dot/VDT/tree/0eb5eb68014e2fb3cb65d0028a09c81e88bdb24c) réunit désormais les deux études. Le correctif joint utilise la liste des fichiers suivis par Git, exclut uniquement le .gitignore racine et contrôle la couverture avant de produire le manifeste SHA-256. Les chiffres ci-dessous décrivent les archives antérieures.

## Versions et périmètre

| Version examinée | Fichiers suivis | Fichiers vérifiés par le programme d’archivage, sorties comprises |
|---|---:|---:|
| [main](https://github.com/dalozedidier-dot/VDT/tree/dccea0aa73ab70c44207ebeb40b3fe71ea99c7d4) | 298 | 303 |
| [Enzymes nº 2](https://github.com/dalozedidier-dot/VDT/tree/c2d7f3e165373f45b91a616b62a495ed18c49c52) | 307 | 312 |
| [EPI nº 3](https://github.com/dalozedidier-dot/VDT/tree/6bbde06242f110d4eaed8b8645bc813c93aed8ad) | 336 | 304 |

Git a contrôlé l’intégrité des objets de 193 commits accessibles. Les vérifications de contenu portent sur les trois versions ci-dessus, soit 941 entrées et 334 contenus Git distincts. Les deux propositions ont été examinées séparément. La nº 3 ne reprend pas les correctifs de la nº 2.

L’inventaire contient le chemin, les empreintes Git et SHA-256 et la comparaison avec l’archive. CRLF indique un changement de fins de ligne sous Windows. Les contrôles portent sur la lecture des fichiers, la syntaxe Python, JavaScript et PowerShell, la structure JSON, YAML et CSV, l’ouverture des documents et l’intégrité des PNG. Les 502 occurrences de liens Markdown locaux repérées ont une cible. Les 222 occurrences externes sont recensées. Les ancres, chaque citation, les équations des documents et les versions historiques n’ont pas fait l’objet d’une vérification exhaustive. Une lecture réussie ne valide pas le contenu scientifique.

## Le défaut d’archive est reproductible

Dans [bundle.py](https://github.com/dalozedidier-dot/VDT/blob/6bbde06242f110d4eaed8b8645bc813c93aed8ad/05_Code/bundle.py#L67), le filtre retient les répertoires numérotés et quelques fichiers racine. Il exclut experiments/epigenetic_memory. Sur la nº 3, 37 fichiers de cette étude et le .gitignore racine manquent. Sur main et la nº 2, seul le .gitignore racine manque. Le manifeste est calculé après sélection. Une omission échappe ainsi au contrôle des empreintes.

Recommandation initiale pour la diffusion, inclure le répertoire expérimental, comparer les chemins archivés à la liste Git avec des exclusions explicites et faire échouer le test si une étude disparaît. Conserver séparément les résultats recalculés et les fichiers de référence. Les trois constructions ont utilisé les mêmes sorties du socle commun. La comparaison finale de main part d’une copie propre.

## Contrôles effectués

Les sept suites ont exécuté 141 tests en comptant les répétitions. Les journaux donnent 109 noms de tests distincts. Les 82 de main se répartissent entre le socle (29), la cosmologie (13), l’accélération (8) et les enzymes (32). La nº 2 reprend les 32 derniers et en ajoute deux. La nº 3 ajoute 14 tests initiaux et 11 pour la seconde phase. Tous ont réussi. Les 50 commandes Python consignées comprennent des répétitions et des constructions d’archives. Leurs codes de sortie sont nuls. Les téléchargements sont consignés séparément.

| Domaine | Résultat et limite |
|---|---|
| Théorie, préenregistrements, simulations et manuscrits | Les calculs hors ligne et les hypothèses concordent avec les références. La concordance ne démontre ni l’antériorité de chaque hypothèse ni l’originalité du cadre. |
| Catalogue de 270 fiches | Résumé interne reproduit. Le site source a répondu HTTP 403. La fidélité de la transcription reste à établir. |
| Gaia et Euclid | Les empreintes et les résultats des permutations coïncident pour DR4 (1 742 lignes), DR3 (1 807) et Euclid (2 500). Pour DR4, les probabilités corrigées de 0,080 et 0,104 dépassent 5 %. |
| Roman et Rubin | Les 24 catalogues Roman et les calculs concordent. Rubin renvoie 747 lignes brutes contre 743. L’empreinte change. Les quatre bandes et leurs résultats sont identiques, avec 163, 224, 183 et 170 mesures. Conserver la date et la version de chaque extraction. |
| DESI | La requête spatiale DR1 a renvoyé un message XML d’erreur de connexion, y compris après relance. La valeur publiée reste à vérifier. Le contrôle distinct sur les fichiers FITS confirme 1 543 lignes de visée et quatre ajustements GLS. |
| Cosmologie | Contrôles BAO, historique, croissance, géométrie, Pantheon+, DES et H(z) exécutés. Ces contrôles ne permettent pas d’attribuer l’expansion à un mécanisme VDT. |
| Écologie, accessibilité et agronomie | Contrôles Portal, milieu, contacts et sites réussis. Les quatre empreintes Portal et sept empreintes agronomiques concordent. Météo et végétation ont été reprises à la révision indiquée. |
| Récifs | Empreinte MD5 Zenodo conforme. Les quatre colonnes et les 3 472 lignes sont retrouvées dans le fichier source. Contrôles de reprise, cohorte et seconde analyse réussis. |
| Batteries | Les empreintes Git de la table des métadonnées et de 2 167 fichiers concordent. Le tableau des quatre cellules est reproduit depuis la copie nettoyée. La transformation depuis les fichiers instrumentaux originaux reste à examiner. |
| Temporalisation | H4, analyse orbitale, audit, horloge interne, détection, filtrage, inversion et calcul autonome exécutés. Les sept tableaux réécrits concordent avec les références aux tolérances relative de 1e-8 et absolue de 1e-10. Les invariants TOH6 ont été contrôlés sur les sorties enregistrées. Les longues simulations TOH5 et TOH6 n’ont pas été régénérées intégralement. Les requêtes GitHub n’ont fourni aucun historique de lancement pour ces deux workflows. |

## Ce que permettent les données biologiques

L’archive [4TU](https://doi.org/10.4121/0ef4bcb9-09e0-4a74-9fa1-21d467f951f4) contient le même projet Origin, octet pour octet, que celui utilisé pour les deux réplications. Chacune retrouve les 13 tableaux attendus. La figure 4a et Nd@3 concernent le même parcours. Les 17 paliers passent par 0, 0,05, 0,1 mM, puis progressent de 0,1 mM jusqu’à 0,7 avant le retour. Le calcul à 20 µM évalue 15 des 17 paliers de ce parcours.

Pour la variante 0, les gains de Brier par série valent environ −0,002292, −0,004076 et +0,000709. Leur moyenne à poids égaux vaut −0,001887. En ajoutant les variables initiales simulées au comparateur, le gain moyen atteint −0,001857. Le signe varie selon les parcours. La comparaison au réseau mécaniste complet, la mémoire après restauration, le bilan thermodynamique intégral et le test de sélection sur des trajectoires individuelles censurées restent ouverts.

Pour EPI, les cinq tableaux initiaux et les cinq de la phase suivante concordent. Les 75 empreintes incluent 31 en-têtes BigWig de 2 048 octets. Les pistes entières ne sont donc pas certifiées. Deux profils regroupés par condition ne fournissent pas de suivi individuel. Les 36 affectations donnent neuf valeurs de partition possibles pour le contraste absolu, avec un minimum bilatéral de 1/9. Cette épreuve ne peut conclure à 5 %. L’audit EPI joint précise les divergences de métadonnées de GSE300005 et les limites de l’identification clonale.

## Lire les preuves

Le fichier commandes.tsv renvoie aux journaux par nom. Les fichiers sources.tsv et sources2.tsv consignent les acquisitions initiales. SOURCE indique une réponse reçue, dont la validité doit être contrôlée séparément. Les nouvelles tentatives figurent dans retry.log, deltas.log et erreur_NOIRLab.xml. Les mentions OK de deltas.log incluent des comparaisons entre copies pour les simulations non relancées. Les scripts du dossier controles documentent les vérifications complémentaires et dépendent des copies de travail et caches locaux. Le dossier ne contient pas les archives brutes volumineuses. Les constats décrivent les versions antérieures à la correction.
