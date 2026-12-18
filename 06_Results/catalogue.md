# Que permettent les 270 fiches de Claude Conjectures ?

Le [registre](catalogue.csv) couvre les 270 identifiants distincts du [catalogue Genome Gazing](https://conjectures.claude.com/genome-gazing) consulté le 18 décembre 2026. Pour retrouver une fiche, ajouter son numéro à l’adresse du catalogue après une barre oblique. Chaque ligne conserve l’empreinte SHA-256 du document et les résultats de trois lectures automatiques. Les [travaux de Yoon et de ses collègues](https://assets.claude.com/2f8597c2309bb90e3d0ff585508583bc4a045f3b.pdf) décrivent la démarche de découverte.

Les fiches réunissent 3 686 entrées bibliographiques et 1 711 sous-rubriques de données. Le comptage inclut les références répétées entre fiches. Une rubrique « Outcome » apparaît dans 22 fiches et « Experimental evidence » dans quatre. Le vocabulaire relatif aux limites apparaît dans les 270 fiches. Dans 49 cas, le texte mentionne un intervalle de confiance ou de crédibilité, un bootstrap ou une permutation. Ces fréquences décrivent la rédaction des fiches. Elles ne mesurent ni la qualité des expériences ni leur indépendance.

## Dépistage documentaire

Pour chaque hypothèse, le [programme](../05_Code/catalogue.py) recherche trois groupes de termes anglais. Dans les colonnes H1 à H7, chaque chiffre indique la présence de l’un de ces groupes dans le résumé ou dans les éléments de preuve. Le code 101 indique que les groupes un et trois apparaissent. Les colonnes suffixées par _summary et _proposed isolent le résumé et les suites proposées. Les chiffres doivent être lus comme du texte pour conserver les zéros initiaux.

| Hypothèse et groupes recherchés | Aucun | Un | Deux | Trois |
|---|---:|---:|---:|---:|
| H1 croissance, reprise, antériorité | 243 | 26 | 1 | 0 |
| H2 trace, prédiction, continuité | 15 | 161 | 88 | 6 |
| H3 régime, déficit, conséquence ultérieure | 152 | 104 | 14 | 0 |
| H4 intervention, témoin, effet | 0 | 225 | 45 | 0 |
| H5 rétroaction, forçage, trajectoire | 267 | 3 | 0 | 0 |
| H6 panel, couverture, validation | 71 | 132 | 64 | 3 |
| H7 retour, perte, temporalité | 128 | 117 | 23 | 2 |

Aucun résumé seul ne réunit les trois groupes pour une même hypothèse. Si les expériences envisagées étaient confondues avec les observations rapportées, six fiches supplémentaires seraient retenues pour H2 et une pour H7. La sensibilité au vocabulaire est forte. Le mot anglais « control » peut décrire une vérification technique. Sa présence dans chaque fiche, au singulier ou au pluriel, ne documente pas une intervention causale.

## Relecture des passages qui réunissent trois groupes

| Fiches | Lecture des passages | Information à établir pour VDT |
|---|---|---|
| 39 et 60 | H2 rapproche un héritage et la persistance de formes moléculaires. | Mesurer la continuité future des mêmes unités et comparer les prévisions avec et sans trace. |
| 108 et 139 | Le verbe anglais « trace » sert à remonter à une origine. | Définir une trace mesurée avant l’issue. |
| 146 | La continuité concerne un cadre de lecture. | Distinguer cette propriété de la continuité fonctionnelle de la population. |
| 204 | La persistance intervient dans un critère de sélection. | Réserver une issue indépendante de cette sélection. |
| 238 et 322 | Un ensemble de génomes ou de gènes constitue le panel. | Établir des réponses à des défis initiaux et réserver d’autres défis. |
| 250 | Le terme « panel » désigne notamment une partie de figure. | Documenter une couverture de défis mesurée par unité. |
| 24 | Le retour concerne la récupération de fragments au cours d’une analyse. | Observer la perte puis le retour d’une capacité au sein de la même unité. |
| 295 | La perte et le regain apparaissent dans une reconstruction historique. | Dater le renouvellement avant une nouvelle épreuve et mesurer son issue. |

Ces passages ne suffisent à qualifier aucun des onze rapprochements. La recherche lexicale peut manquer des formulations synonymes. Les autres fiches n’ont pas fait l’objet d’une expertise individuelle de leurs données brutes. Le calcul distinct sur la [fiche 286](README.md) porte sur les effectifs rapportés.
