# Provenance des mesures

Les [requêtes ADQL](queries.json) enregistrent les services, les champs et les coupes utilisés. Le dépôt contient les statistiques et les empreintes des fichiers obtenus le 18 décembre 2026. Les archives conservent les tables originales et leurs conditions d’utilisation. Avant de republier des extraits ou de citer les relevés, consulter les consignes des collaborations.

| Source | Mesure et sélection |
|---|---|
| [Gaia DR4](https://gea.esac.esa.int/archive/documentation/GDR4/) et [DR3](https://gea.esac.esa.int/archive/documentation/GDR3/) | Mouvements propres dans un rayon de 0,5° autour de (56,75°, 24,12°), G < 18 et RUWE < 1,4. Données ESA Gaia, traitement DPAC. |
| [Euclid Q1 MER](https://euclid.esac.esa.int/dr/q1/dpdd/merdpd/dpcards/mer_finalcatalog.html) | Angles de position de sources étendues, probabilité supérieure à 0,95 et ellipticité entre 0,2 et 0,9. La sélection concerne Q1. [DR1-Foundation](https://euclid.esac.esa.int/dr/dr1/expsup/master.html) demande une autre extraction. |
| [DESI DR1](https://data.desi.lbl.gov/doc/releases/dr1/) via [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/) | Galaxies du relevé principal avec ZWARN nul et redshift entre 0,05 et 0,8. Cette analyse locale ne mesure pas les oscillations acoustiques baryoniques. |

La limite de 2 500 lignes triées par identifiant restreint la zone effectivement échantillonnée pour Euclid et DESI. Pour DESI, le programme conserve la dernière ligne de chaque identifiant après tri lexicographique des lignes. Cette convention arbitraire rend la sélection reproductible. Il reste à comparer les doublons selon la qualité des observations. Les permutations locales ne corrigent que grossièrement la sélection spatiale, les effets instrumentaux et la variation de profondeur.

## Claude Conjectures

Les [effectifs transcrits](cc286.json) proviennent de la figure 1c de la [fiche 286](https://conjectures.claude.com/genome-gazing/286) du [catalogue](https://conjectures.claude.com/genome-gazing). [Yoon et ses collègues](https://assets.claude.com/2f8597c2309bb90e3d0ff585508583bc4a045f3b.pdf) décrivent la méthode de découverte. Le calcul porte sur les détections rapportées. Les intervalles binomiaux exacts supposent des colonies indépendantes et une probabilité commune dans chaque groupe. La parenté et le regroupement géographique pourraient rendre ces intervalles trop étroits.

## Roman et Vera C. Rubin

Les [observations réelles](../06_Results/observations.md) sont analysées par observed.py. Le [fichier exemple](../03_Synthetic/series.csv) contient uniquement des valeurs simulées. Pour appliquer le test à des observations, fournir un CSV par paire de séries avec les colonnes survey, object_id, band, mjd, flux et sigma. Chaque instrument doit fournir au moins douze dates strictement croissantes, une bande et une cible. Flux et incertitude doivent partager la même unité. Le programme ne réalise aucun appariement astrométrique. La sélection des observations doit être documentée séparément à partir des [données Roman](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets) et des [produits Rubin](https://rubinobservatory.org/for-scientists/data-products/recent-data-releases).
