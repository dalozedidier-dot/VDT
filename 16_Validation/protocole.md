# Validation externe de l’information historique

Protocole prospectif interne fixé après lecture des métadonnées et en-têtes, avant calcul des scores. Le premier commit du protocole permet de distinguer les ajustements ultérieurs. Il ne constitue pas un enregistrement auprès d’un tiers.

## Deux prévisions principales

Pour les batteries KIT (10.35097/1969), retenir les trois répliques des programmes P001 à P076. Au contrôle de décharge à température ambiante, prévoir la variation de capacité estimée en Ah jusqu’au contrôle suivant. Retenir la médiane des estimations valides par numéro de contrôle. Exiger quatre contrôles consécutifs terminés et un cinquième observé. Réserver chaque programme entier dans un des cinq plis selon son numéro modulo cinq. Les fichiers P000 sont hors champ.

Pour ERK (10.5281/zenodo.7808385), prévoir la variation du rapport de fluorescence nucléaire ERK KTR sur fluorescence moyenne de l’image, du dernier point avant une impulsion au point mesuré dix minutes après le début de celle-ci. Tolérance de deux minutes pour le point final. Exclure les fenêtres avec nouvelle impulsion avant ou au point final. Exiger quatre points passés adjacents dans la même trajectoire. Ne pas utiliser les variables normalisées par l’histoire, la présélection ni une information postérieure dans les prédicteurs. Réserver des fichiers expérimentaux entiers par ordre lexical modulo cinq. Contrôler le regroupement des répétitions. La seconde archive (10.5281/zenodo.15282876) ne sera considérée comme validation que si horodatage, stimulations et indépendance sont vérifiables.

## Comparaisons

Pour chaque signal x, comparer la persistance (variation nulle), une régression Ridge sur le présent et le temps, puis avec la dernière variation, puis avec les deux variations antérieures. Le modèle enrichi ajoute la longueur du chemin total parcouru sur les trois intervalles et son excès sur le déplacement absolu. Ces deux variables sont des fonctions des entrées historiques. Elles testent une représentation de la trajectoire, sans mesurer directement l’ensemble des futurs accessibles. Ajouter un concurrent non linéaire par arbres avec les mêmes entrées historiques de base. Standardisation apprise dans chaque pli, Ridge alpha 1.

Critère principal par domaine, erreur absolue moyenne du modèle historique moins celle du modèle enrichi. Calculer une moyenne par programme ou fichier puis donner le même poids à chaque groupe. Intervalle descriptif par 2 000 rééchantillonnages de groupes, graine 2026. Publier les cinq plis, les exclusions et les résultats défavorables. Contrôler l’ordre des deux variations anciennes par échange aléatoire. Une meilleure prévision que la persistance ne suffit pas à établir un avantage propre à VDT. Aucun résultat de ces deux tests ne prouve une restauration, un mécanisme causal ou un avantage face à un modèle physique complet.

Les autres domaines restent exploratoires. Pour Dryad 10.25349/D99C85, vérifier les empreintes des deux fichiers et le plan de parcelles avant toute analyse. Les observations absentes ne seront pas imputées comme récupérations.
