# Première exécution du 18 décembre 2026

## Ce que la couverture ajoute à la prédiction

Dans la simulation avec signal, la couverture améliore le score de Brier de 0,0257 par rapport à M3. L’intervalle à 95 % va de 0,0157 à 0,0356. Le modèle utilisant la moyenne des réponses au panel obtient toutefois une erreur encore plus faible, de 0,0097 en moyenne. La comparaison indique que les observations du panel apportent de l’information. Elle laisse ouverte la justification du seuil choisi pour résumer ces observations.

Le gain associé au renouvellement atteint 0,0141. Son intervalle de 0,0072 à 0,0213 recouvre le seuil illustratif de 0,01. Le scénario nul et les métriques par modèle figurent dans les [sorties détaillées](run.json). Ces simulations testent le comportement des calculs.

## Traces observées chez les coraux

La fiche 286 rapporte une détection dans 85 des 86 colonies de Pocillopora et dans les 36 colonies de Cladopsammia. Sous les hypothèses binomiales, les bornes inférieures des intervalles à 95 % atteignent respectivement 93,7 % et 90,3 %. Si deux détections de chaque groupe étaient reclassées, ces bornes tomberaient à 90,1 % et 81,3 %.

Chez Gorgonia, sept analyses positives sur neuf correspondent à six ou sept échantillons positifs sur huit si l’on compte un échantillon dès sa première détection. La fréquence des traces renseigne peu sur leurs effets. Pour H2, il manque une mesure ultérieure de continuité rattachée aux mêmes unités et des covariables initiales. L’origine des segments reste une conjecture dans cette analyse.

## Ressemblance entre voisins sur le ciel

| Catalogue | Objets | Mesure observée | Moyenne après permutation locale | p corrigée globale | p corrigée locale |
|---|---:|---:|---:|---:|---:|
| Gaia DR4 | 1 742 | 7,789 mas/an | 8,301 mas/an | 0,080 | 0,104 |
| Gaia DR3 | 1 807 | 8,082 mas/an | 8,427 mas/an | 0,472 | 0,424 |
| Euclid Q1 | 2 500 | −0,0172 | 0,0010 | 1 | 1 |
| DESI DR1 | 2 442 | 0,2162 | 0,2411 | 0,024 | 0,016 |

Le tableau présente les écarts médians en valeur positive pour Gaia et DESI. Le code inverse leur signe pour orienter tous les tests dans le sens de la ressemblance. Euclid mesure un accord angulaire sans unité.

Dans ce champ DESI, l’écart médian de redshift entre voisins est inférieur d’environ 10 % à la moyenne des médianes après permutation locale. Le résultat subsiste au seuil de 5 % après correction. La sélection par identifiant limite sa portée. Une réplication sur des champs indépendants avec un masque de sélection permettrait de préciser la part de structure spatiale dans ce résultat.

Les deux versions Gaia et le champ Euclid restent sous le niveau de preuve retenu. Ces instantanés ne mesurent ni l’histoire individuelle des objets ni le renouvellement des possibilités du vivant.

## Contrôle temporel

Le détecteur retrouve la rupture injectée au jour MJD 60040 dans la série simulée Roman. Dans le témoin simulé Rubin, le maximum obtenu reste compatible avec un flux constant (p = 0,783).
