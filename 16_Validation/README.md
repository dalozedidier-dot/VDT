# Les variations passées aident-elles à prévoir la suivante ?

La comparaison porte sur la capacité mesurée lors des contrôles de batteries et sur la fluorescence cellulaire après une impulsion lumineuse. Le [protocole initial](https://github.com/dalozedidier-dot/VDT/blob/1debaac/16_Validation/protocole.md) a été publié avant le calcul des scores. L’étude de Konza et les contrôles complémentaires sont exploratoires.

![Erreurs absolues moyennes par modèle dans les deux domaines](comparaison.png)

**Le gain observé sur la première étude ERK ne garantit pas une bonne prévision ailleurs.** Sur les six dates de la seconde archive, la prévision la plus précise en moyenne consiste à garder le dernier niveau observé. La figure ci-dessus représente seulement les validations internes par groupes.

## Ce que mesure le test

À partir de quatre observations consécutives, le modèle historique reçoit la dernière valeur, le temps et trois variations signées. Le modèle enrichi reçoit aussi la somme des valeurs absolues des variations et la différence entre cette somme et la valeur absolue du déplacement net. Une suite de hausses et de baisses qui se compensent donne un excès positif. Ces variables sont entièrement calculables à partir des données du premier modèle. Le gain éventuel mesure donc l’intérêt de cette transformation pour une régression linéaire régularisée.

Les scores sont des erreurs absolues moyennes. Une réduction est favorable. Chaque pli réserve des groupes entiers, sans réutiliser leurs observations pour ajuster les coefficients ou la standardisation. On calcule d’abord l’erreur par groupe, puis la moyenne des groupes. Les intervalles à 95 % décrivent 2 000 rééchantillonnages des erreurs des groupes déjà prédits, sans nouvel ajustement. Les groupes peuvent partager des conditions expérimentales et les apprentissages se recouvrent. Ces intervalles ne garantissent pas la précision sur une nouvelle étude.

| Mesure | Batteries, Ah | ERK, rapport sans unité |
|---|---:|---:|
| Persistance | 0,099228 | 0,106647 |
| État actuel et temps | 0,071213 | 0,092596 |
| Dernière variation ajoutée | 0,053396 | 0,092552 |
| Trois variations signées | 0,056212 | 0,090302 |
| Trois variations et trajet | 0,056231 | 0,086498 |
| Arbres sur les variables historiques | 0,046478 | 0,073889 |
| Gain de la régression enrichie | −0,000020 | +0,003804 |
| Intervalle descriptif | [−0,000156, +0,000118] | [+0,002207, +0,005651] |

Les deux études portent sur des signaux différents. Il serait injustifié de moyenner ces gains ou d’y voir une mesure directe du nombre de futurs accessibles.

## Batteries

Les [mesures KIT, version 2](https://doi.org/10.35097/1969) comprennent 240 fichiers EOC. Les douze fichiers P000 sont exclus par le protocole. Les 76 programmes restants comportent chacun trois cellules. Les contrôles de décharge à température ambiante utilisent cyc_condition égal à 2 et cyc_charged égal à 0. Le temps est le numéro du contrôle. La cible est la variation de capacité estimée en Ah jusqu’au contrôle suivant. Un contrôle absent interrompt la fenêtre.

Sur 228 cellules, 195 fournissent 3 113 fenêtres dans 67 programmes. Les 33 autres ne donnent aucune fenêtre complète. La perte possible des cellules les plus dégradées limite la généralisation. Le gain est positif dans 34 programmes sur 67. La dernière variation à elle seule permet une meilleure prévision moyenne que les trois variations enrichies. Les résultats portent sur la population observable au contrôle suivant. Ils ne mesurent ni la probabilité de défaillance ni la durée de vie restante.

[Effectifs](results/kit_counts.csv) · [Programmes](results/kit_groups.csv) · [Plis](results/kit_scores.csv) · [Intervalle](results/kit_interval.csv)

## Réponse cellulaire ERK

Dans les [données de Nałęcz-Jawecki et collègues](https://doi.org/10.5281/zenodo.7808385), la variable observée est le rapport entre fluorescence nucléaire moyenne ERK KTR et fluorescence moyenne du canal dans l’image. La cible est sa variation entre la minute précédant l’impulsion et dix minutes après le début de celle-ci. Le programme cherche le point exact puis le plus proche à deux minutes près, avec priorité au point antérieur en cas d’égalité. La présence d’une autre impulsion jusqu’au point retenu exclut la fenêtre. La cadence est d’une minute. Aucun filtre de présélection fondé sur la trajectoire entière n’est utilisé par notre code.

Les 81 fichiers contiennent 40 500 identifiants locaux de suivi. Sur 642 617 observations au moment d’une impulsion, 638 732 ont les points nécessaires et 468 321 respectent aussi la condition d’isolement. Ces fenêtres proviennent de 40 090 identifiants fichier-trajectoire distincts. Plusieurs fenêtres proviennent d’une même trajectoire. Les identifiants ne garantissent pas autant de cellules biologiquement indépendantes.

La régression enrichie réduit l’erreur de 4,21 % par rapport à la régression historique. Le gain est positif dans les cinq plis et dans 62 fichiers sur 81. Les arbres donnent une erreur inférieure dans chacun des cinq plis. L’échange aléatoire des deux variations anciennes laisse une erreur de 0,086805, proche de 0,086498. L’échange conserve exactement la longueur du trajet et son excès. Il ne teste donc que la place des deux variations signées.

[Effectifs](results/erk_counts.csv) · [Fichiers](results/erk_groups.csv) · [Plis](results/erk_scores.csv) · [Intervalle](results/erk_interval.csv)

## Transfert sans réajustement vers une seconde étude ERK

Les modèles sont ajustés une fois sur les 81 fichiers de la première étude, puis appliqués aux [acquisitions de la seconde archive](https://doi.org/10.5281/zenodo.15282876). Les expériences portent sur deux lignées, STE1 et BEAS2B. Les six dates partagent le même calendrier de 59 impulsions. Les 48 puits ne constituent donc pas 48 protocoles indépendants. La seconde étude implique notamment la même équipe. Il s’agit d’un transfert entre archives, sans réplication indépendante par un autre laboratoire.

Le programme utilise les fichiers de suivi nucléaire indiqués dans les métadonnées et convertit les secondes en minutes. Sur 2 878 654 observations au moment d’une impulsion, 1 894 950 satisfont les conditions temporelles et 1 516 630 sont aussi isolées. Ces dernières proviennent de 342 385 identifiants locaux de suivi. Une trajectoire peut être fragmentée. Les identifiants ne dénombrent donc pas des cellules indépendantes. Les 48 entrées ont été lues pendant le téléchargement avec vérification de leur CRC, puis l’empreinte MD5 de l’archive complète et les six fichiers de métadonnées ont été contrôlés.

| Prévision | Erreur absolue moyenne |
|---|---:|
| Persistance de la dernière mesure | 0,102912 |
| État actuel et temps | 0,186207 |
| Dernière variation ajoutée | 0,190105 |
| Trois variations signées | 0,185746 |
| Trois variations et trajet | 0,176138 |
| Arbres sur les variables historiques | 0,170177 |

Les erreurs sont moyennées par puits puis par date, avec huit puits par date. Le gain de 0,009608 face à la régression historique est positif sur quatre dates sur six. Pourtant, la persistance devance les cinq modèles ajustés à chacune des six dates en moyenne et dans 46 puits sur 48. Les conditions de mesure, les lignées et la sélection des fenêtres peuvent modifier la distribution des signaux. Ces données ne permettent pas d’isoler la cause de cet échec de transfert. La priorité est de tester cette explication sur une troisième étude sans optimiser les modèles sur ces six dates.

[Effectifs par puits](results/transfer_counts.csv) · [Erreurs par puits](results/transfer_wells.csv) · [Résultats par date](results/transfer_dates.csv)

## Contrôles exploratoires

La séparation principale utilise le chemin complet trié dans l’archive, puis son indice modulo cinq à partir de zéro. Des positions issues d’une même répétition peuvent donc partager le même contexte entre apprentissage et test. Un second calcul réserve à tour de rôle chacune des trois familles de stimulation. Les erreurs de la régression enrichie sont alors de 0,09438, 0,07741 et 0,06443 pour les familles binaire, intervalle minimal et intervalle libre. Les arbres obtiennent respectivement 0,09478, 0,08201 et 0,06552. Le classement dépend de la séparation. Trois familles ne permettent pas d’établir une supériorité générale.

La longueur seule donne 0,086554. Une autre régression qui ajoute les valeurs absolues et les carrés des variations donne 0,086553. Ajouter les deux indicateurs aux arbres ramène leur erreur de 0,073889 à 0,073690. Quand chaque trajectoire reçoit le même poids au sein d’un fichier, le gain linéaire reste de 0,003676. Les résultats soutiennent surtout l’intérêt de transformations non linéaires du passé.

Dans 50 simulations indépendantes sans mémoire, le modèle enrichi obtient néanmoins une erreur inférieure dans 17 essais. Un résultat positif isolé est donc compatible avec le hasard. Ce contrôle synthétique ne constitue pas une distribution nulle calibrée pour les études réelles.

[Familles réservées](results/erk_stress_groups.csv) · [Contrôles ERK](results/erk_window_control.csv) · [Poids par suivi](results/erk_track_control.csv) · [Contrôles KIT](results/kit_window_control.csv) · [Poids par cellule](results/kit_track_control.csv) · [Simulations](results/null.csv)

## Sécheresses de Konza

La [série Dryad prévue](https://doi.org/10.25349/D99C85) est restée inaccessible lors du téléchargement. L’API a renvoyé 401 et les liens publics 403. Le [dépôt distinct de S. Pehim Limbu et collègues](https://doi.org/10.5281/zenodo.22899112) étudie la colonisation racinaire par des champignons mycorhiziens et des traits végétaux. Il ne fournit pas la production racinaire recherchée initialement.

Les données comportent 96 observations de colonisation et 1 440 lignes de traits sur 24 parcelles. La hauteur, le nombre de feuilles et la surface foliaire spécifique ont chacun 262 valeurs manquantes. Les moyennes sont calculées par parcelle puis par demi-bloc. Les antécédents de deux sécheresses sont limités aux blocs 2 et 4. Les blocs 1 et 3 permettent de comparer zéro et une sécheresse antérieure, avec un seul demi-bloc par traitement et par bloc.

Pour la colonisation, la différence entre une et zéro sécheresse antérieure passe de +20 et +18,5 points en 2019 à −10,25 et −15 points en 2022 dans ces deux blocs. Les demi-blocs, les années et les conditions du milieu limitent l’interprétation. Cette inversion descriptive ne démontre ni causalité ni mémoire biologique.

[Plan](results/konza_design.csv) · [Demi-blocs](results/konza_halfblocks.csv) · [Contrastes](results/konza_pairs.csv)

## Vérification indépendante des régressions

À partir des fenêtres extraites, [direct.py](direct.py) recalcule les indicateurs, centre et réduit les variables sur les seuls groupes d’apprentissage et résout les équations normales de Ridge avec NumPy. L’écart absolu maximal entre les erreurs moyennes ainsi obtenues et les tables publiées est inférieur à 5 × 10⁻¹³ pour les 67 programmes et les 81 fichiers. Ce contrôle vérifie les ajustements à partir des mêmes fenêtres. Il ne valide pas indépendamment le choix du signal. Une seconde extraction KIT a reproduit les quatre tableaux principaux octet pour octet.

## Questions ouvertes

Les tests examinent la prévision d’une variation. L’expérience de restauration, la comparaison à un modèle mécaniste complet et le pouvoir prédictif sur un ensemble d’interventions futures restent ouverts. Pour l’[actine](https://pmc.ncbi.nlm.nih.gov/articles/PMC6398476/) et les [intégrines](https://pmc.ncbi.nlm.nih.gov/articles/PMC3615084/), la recherche n’a pas identifié de table individuelle exploitable comprenant les unités initiales, les pertes et les ruptures. Le [critère de sélection](../15_Enzymes/selection.py) reste à confronter à ces données. Aucun nouveau parcours enzymatique indépendant n’a été validé dans cette extension.

## Reproduire les calculs

Depuis ce dossier, utiliser Python 3.12 et un dossier de données extérieur au dépôt. Le manifeste donne les URL et les empreintes des cinq fichiers. Le SHA-256 KIT identifie la copie utilisée, les MD5 Zenodo sont ceux des notices. Prévoir environ 5,6 Go de téléchargements et de la place supplémentaire pour les fichiers intermédiaires. Le contrôle automatique GitHub porte sur les tests locaux et les tableaux publiés. Le recalcul intégral nécessite les archives.

~~~sh
python -m pip install -r requirements.txt
python -m unittest -v
python sources.py ../../donnees_vdt
python validation.py kit ../../donnees_vdt/cells recalcul
python validation.py erk ../../donnees_vdt/7808385.zip recalcul
python konza.py ../../donnees_vdt recalcul
python controls.py ../../donnees_vdt recalcul
python ablation.py ../../donnees_vdt recalcul
python transfert.py ../../donnees_vdt recalcul
python direct.py ../../donnees_vdt recalcul
python compare.py recalcul
~~~

Le graphique reprend les tableaux publiés. Sa génération facultative utilise graphique.py et Matplotlib 3.11.1. Les scripts ne redistribuent aucune archive brute.
