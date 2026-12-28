# VDT · Viabilité dynamique et transformabilité

[Manuscrit de travail 0.9](08_Manuscript/VDT_v0.9.md) · [Protocoles et contrôles](07_Replication/V09.md)

## Validation sur de nouvelles données

[Comparaisons sur les batteries du KIT, les trajectoires ERK et les parcelles de Konza](16_Validation/README.md) · [Protocole](16_Validation/protocole.md) · [Résultats détaillés](16_Validation/results/)

## Réseau enzymatique et sélection moléculaire

[Résultats et réplication](15_Enzymes/) · [Complément scientifique](15_Enzymes/VDT_Resultats.pdf)

Sur les trois parcours étudiés, l’indicateur de couverture n’améliore pas régulièrement la prévision de l’activité en fin de palier. Le test après restauration reste ouvert.

## Socle et versions antérieures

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

## Écologie de terrain

Dans les [relevés du projet Portal](10_Ecologie/README.md), six relevés antérieurs améliorent surtout la prévision après une non-détection. Le gain devient moins stable lorsque le modèle de référence dispose déjà de deux relevés.

## Extension cosmologique

Le [test de l’accélération cosmique](09_Cosmologie/acceleration/README.md) confronte la dynamique de deux régions aux distances de Pantheon+ et aux mesures de DESI DR2.

Le [programme cosmologique](09_Cosmologie/README.md) propose de mesurer ce que l’histoire des vides apporte à la prévision de l’expansion régionale, une fois prises en compte les propriétés présentes. Ses hypothèses H1 à H3 ont leur propre numérotation. Les [tests de cohérence géométrique](09_Cosmologie/Tests.md) utilisent la covariance complète des distances anisotropes de DESI DR2 sur cinq intervalles. Le [croisement de Pantheon+ avec DESIVAST](09_Cosmologie/Supernovae.md) identifie 50 trajets à travers les vides intérieurs. Sur les 45 objets du même relevé, la longueur du plus grand segment ne procure aucun gain prédictif stable. Le rôle de l’histoire des vides reste à tester.

## Extension : temporalisation organisationnelle

Le [programme de temporalisation organisationnelle](11_Temporalisation/README.md) examine les relations de progression indépendantes d'une horloge commune. Les tests TO-H4 distinguent reconnaissance, reconstruction et détection. Le [bilan TO-H5](11_Temporalisation/TOH5/README.md) rapporte un gain prédictif conditionnel face à l'autorégression et à ExtraTrees, mais pas de supériorité pratique face à un modèle latent générique (gain +2,01 %, marge ±5 %). Le [contrôle d'alignement](11_Temporalisation/TOH5/alignement/README.md) confirme l'équivalence pratique à ±5 % à coût d'inférence rapproché (+2,08 %) et un avantage reconstructif sous modèle nominal (16,87 % sur u et 22,06 % sur v). Le [prolongement TO-H6](11_Temporalisation/TOH6/README.md) étudie le transfert interventionnel avec paramètres appris et la persistance d'une réorganisation médiée par l'activité après restauration des observables (témoin alpha=0). Le [nouveau test de signature](11_Temporalisation/TOH6/signature/README.md) mesure une différence d'environ 352 entre les moyennes des rapports de progression après restauration (alpha=5, D=0,03, epsilon=0,20), avec égalité exacte à alpha=0 ; seuil probabiliste et réversibilité sont caractérisés. Le pilote TO-H6 indirect donne un avantage à faible bruit (+36,83 %) mais un désavantage à bruit plus élevé (-22,18 %). L'estimation de D depuis les seules observables reste insuffisamment calibrée. Ces résultats sont synthétiques : aucune validation physique ou cosmologique.

## Données de terrain et limites des comparaisons

Le [registre des données](04_Real_Data/Registre.md) relie les hypothèses aux observations disponibles. Les résultats incluent les échecs de transfert, les recouvrements entre catalogues et les limites des tests indirects.

## Histoire, reprise et progression relative

Sur les [récifs à suivi complet](13_Recifs/Cohorte.md), après une perte d’au moins 30 %, l’ajout de la couverture antérieure améliore la prévision dans 20 répartitions sur 20 à un an, 19 à deux ans et 18 à trois ans. Ces répartitions réutilisent 92 épisodes sur 44 récifs. Les autres seuils donnent des résultats moins réguliers.

Sur les [batteries NASA Ames](14_Batteries/README.md), les 636 décharges de quatre cellules permettent de comparer la durée relative de plusieurs phases et l’échauffement à tension fixée. Les 508 courbes hors sélection initiale reproduisent le sens de la variation entre 3,80 et 3,30 V. Le franchissement d’une même tension ne garantit pas la restauration de l’état interne.

[Audit des sections et pistes de réplication](07_Replication/Audit_sections.md)

## Exécuter une analyse sur GitHub

Ouvrir le workflow voulu et choisir **Run workflow** pour lancer uniquement ce calcul. Les liens ci-dessous donnent accès aux dernières exécutions et aux fichiers produits.

| Workflow | Objet | Sortie |
|---|---|---|
| [Tests du socle](https://github.com/dalozedidier-dot/VDT/actions/workflows/tests.yml) | Modèles, données de référence et tests unitaires | Journal de tests |
| [Simulations et hypothèses H1 à H7](https://github.com/dalozedidier-dot/VDT/actions/workflows/hypotheses.yml) | Comparaison des calculs hors ligne aux références | vdt-offline |
| [DESI DR2 et historicité](https://github.com/dalozedidier-dot/VDT/actions/workflows/cosmologie-desi.yml) | Distances, covariance et témoins synthétiques | vdt-desi |
| [Pantheon+ et DESIVAST](https://github.com/dalozedidier-dot/VDT/actions/workflows/supernovae.yml) | Téléchargement des catalogues, calcul et contrôle des trajets | vdt-supernovae |
| [Écologie de Portal](https://github.com/dalozedidier-dot/VDT/actions/workflows/ecologie-portal.yml) | Six espèces et parcelles réservées | vdt-portal |
| [Accélération cosmique](https://github.com/dalozedidier-dot/VDT/actions/workflows/acceleration.yml) | Contraste régional et expansion | vdt-acceleration |
| [Distances externes](https://github.com/dalozedidier-dot/VDT/actions/workflows/distances.yml) | DES-Dovekie et chronomètres | vdt-distances |
| [Récifs](https://github.com/dalozedidier-dot/VDT/actions/workflows/recifs.yml) | Reprise après perte de couverture | vdt-recifs |
| [Agronomie](https://github.com/dalozedidier-dot/VDT/actions/workflows/agronomie.yml) | Classements sur des sites réservés | vdt-agronomie |
| [Accessibilité](https://github.com/dalozedidier-dot/VDT/actions/workflows/accessibilite.yml) | Ordre des contacts observés | vdt-accessibilite |
| [Temporalisation organisationnelle](https://github.com/dalozedidier-dot/VDT/actions/workflows/temporalisation.yml) | Simulations TO-H4, audit, détection et filtrage | vdt-temporalisation |
| [TO-H5 : robustesse et prévision](https://github.com/dalozedidier-dot/VDT/actions/workflows/toh5.yml) | Calibration, prédiction et comparaison latente | vdt-toh5-replication |
| [TO-H6 : alignement et interventions](https://github.com/dalozedidier-dot/VDT/actions/workflows/toh6.yml) | Reconstruction, diagnostic D, transfert interventionnel, signature post-restauration, seuil et réversibilité | vdt-toh6-replication |
| [Archive de réplication](https://github.com/dalozedidier-dot/VDT/actions/workflows/archive.yml) | Dossier scientifique et vérification du ZIP publié | vdt-complet |

Les changements du code et des données déclenchent les analyses concernées. Pour préparer une archive après une nouvelle analyse, lancer le workflow de réplication sur le commit voulu. [Consulter les règles de déclenchement et vérifier l’archive](07_Replication/README.md).

[Audit de reproductibilité, résultats et limites](audit/Audit.md)

[Cinétique, retour après rinçage et limites du test de sélection](17_Restauration/README.md)
