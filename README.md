# VDT · Viabilité dynamique et transformabilité

*Historicité, continuité et renouvellement des possibilités du vivant*

Didier Daloze · Programme de recherche · Version de travail du 14 décembre 2026

[Lire la version 0.8 (PDF)](VDT_v0.8.pdf)

## Que permet de prévoir l’histoire d’une organisation ?

Deux populations qui se maintiennent dans un même milieu peuvent réagir différemment à un changement de conditions. VDT propose de mesurer la part des défis qu’elles peuvent surmonter, puis d’examiner si cette couverture et son renouvellement améliorent la prévision de leur continuité.

[Résultats du 18 décembre 2026](06_Results/README.md) · [Exécuter les tests](07_Replication/README.md) · [Programmes Python](05_Code/)

Le [solveur](01_Theory/README.md) reproduit les exemples du manuscrit. Le [protocole exploratoire](02_Preregistration/README.md) compare six modèles sur des données simulées. La réponse moyenne aux défis y prédit mieux la continuité que la couverture au seuil choisi. Cette comparaison devra accompagner les essais sur des populations observées.

## Sept hypothèses et données externes

Les [programmes H1 à H7](02_Preregistration/H1-H7.md) comparent des modèles sur des unités réservées ou des mesures appariées. Chaque hypothèse dispose d’un scénario simulé avec signal et d’un contrôle. La validation biologique reste ouverte.

L’[analyse des 270 fiches Claude Conjectures](06_Results/catalogue.md) distingue les observations rapportées des travaux envisagés. Onze rapprochements lexicaux ont fait l’objet d’une relecture ciblée. Le [registre par fiche](06_Results/catalogue.csv) conserve les résultats et les empreintes des pages.

Après les comparaisons spatiales de Gaia, Euclid et DESI, les [observations de Roman et Rubin](06_Results/observations.md) permettent d’examiner des variations dans le temps. Roman fournit 24 visites de M13. Rubin suit un objet en quatre bandes. Les deux analyses portent sur la photométrie et gardent une interprétation distincte de celle des tests du vivant.

[Reproduire les analyses](07_Replication/extension.md) · [Code](05_Code/) · [Vérifications automatiques](https://github.com/dalozedidier-dot/VDT/actions)

## Extension cosmologique

Le [programme cosmologique](09_Cosmologie/README.md) propose de mesurer ce que l’histoire des vides apporte à la prévision de l’expansion régionale, une fois prises en compte les propriétés présentes. Ses hypothèses H1 à H3 ont leur propre numérotation. Les [tests de cohérence géométrique](09_Cosmologie/Tests.md) utilisent la covariance complète des distances anisotropes de DESI DR2 sur cinq intervalles. Le [croisement de Pantheon+ avec DESIVAST](09_Cosmologie/Supernovae.md) identifie 50 trajets à travers les vides intérieurs. Sur les 45 objets du même relevé, la longueur du plus grand segment ne procure aucun gain prédictif stable. Le rôle de l’histoire des vides reste à tester.

## Deux archives GitHub Actions

Télécharger **vdt-complet** pour consulter le manuscrit, les protocoles, le code, les résultats des cinq observatoires et le registre des 270 fiches. Le dossier [06_Results](06_Results/) contient les résultats de référence. Dans l’archive, execution contient le journal des tests, les sorties recalculées, la synthèse du registre et la provenance. [Vérifier une archive](07_Replication/README.md).

Le fichier **vdt-offline** conserve les deux sorties JSON des calculs hors ligne.
