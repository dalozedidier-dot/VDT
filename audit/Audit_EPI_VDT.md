# EPI-VDT • Audit des phases initiale et 0.2

[Version examinée](https://github.com/dalozedidier-dot/VDT/tree/6bbde06242f110d4eaed8b8645bc813c93aed8ad/experiments/epigenetic_memory) • [Demande de fusion nº 3](https://github.com/dalozedidier-dot/VDT/pull/3)

## Verdict

Les calculs publiés sont reproductibles à partir des entrées contrôlées. La différence de corrélation entre les deux ensembles de gènes est descriptive. Elle ne démontre ni une mémoire fonctionnelle supplémentaire, ni un gain de prévision, ni une transmission clonale mesurée par EPI-VDT. Les annotations et les profils proviennent des auteurs des études. Les calculs de corrélation, les seuils explorés et leur interprétation relèvent de la réanalyse EPI-VDT.

## Provenance et intégrité

Les 75 ressources des deux manifestes ont été téléchargées à nouveau, dans un répertoire distinct. Les 75 empreintes SHA-256 concordent. Les 67 premières portent sur 17 matrices de métadonnées, 19 fichiers de comptage et 31 en-têtes BigWig de 2 048 octets. Les huit autres couvrent six classeurs complémentaires, une table d’attribution et la matrice ARN d’organoïdes. Cette vérification porte sur les entrées utilisées. Elle ne couvre pas les corps des 31 pistes, les séquences brutes ou la collecte en laboratoire.

Les 37 fichiers de l’archive locale concordent avec les contenus préparés pour la publication, après normalisation des fins de ligne et du marqueur UTF-8 pour les textes. Les deux PDF comptent sept et huit pages. Le rapport initial décrit un accès IGVF alors indisponible. Le complément 0.2 actualise cette situation. Il faut lire les deux versions chronologiquement.

Les cinq tables de la première phase ont été reproduites à l’octet près. Les cinq tables suivantes satisfont au contrôle des valeurs par pandas avec tolérances absolue et relative de 10⁻⁷. Les 14 puis 11 tests passent localement et sur [GitHub](https://github.com/dalozedidier-dot/VDT/actions/runs/51980093920). L’étape de réplication sur demande a été ignorée par cette exécution de GitHub. Le [contrôle de l’archive du dépôt](https://github.com/dalozedidier-dot/VDT/actions/runs/51980093929) ne se substitue pas au recalcul local.

## Ce qui est établi

### Peau et dispersion

Dans [GSE92967](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE92967), 16 profils renseignent quatre comparaisons. Sur les 11 597 lignes communes à 1 CPM, la distance passe de 0,98032 à 0,23666 entre J6 et J30, soit une diminution de 75,86 %. Cette variation ne mesure pas un pourcentage de récupération d’un animal. Les prélèvements sont distincts et les appareils changent entre J6 et J30. La correction signée donne −0,07044 à J30. Elle ne fournit ni preuve d’équivalence ni test d’absence d’effet. Le filtrage sur les mêmes observations limite l’interprétation du caractère non biaisé de la correction.

### Domaines et expression

Les tables S2 et S6 de [Cowley et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC13295011/) contiennent respectivement 934 domaines de mémoire et deux groupes de 117 domaines. Les 234 intervalles s’apparient après harmonisation de la coordonnée initiale. La proximité génomique donne des candidats. Elle ne démontre pas une régulation causale. Cinq identifiants sont partagés entre les deux groupes. Leur exclusion laisse 107 et 99 identifiants propres à chaque groupe, avant filtrage.

[GSE300005](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE300005) présente une incohérence de métadonnées. Le résumé du plan mentionne un an et le champ générique de traitement indique « non-treated ». Les huit titres, les deux matrices, les tables S10 et S11 et la figure 2 de la publication étayent les deux échéances et la stimulation de six heures. L’ordre des colonnes a été contrôlé par comparaison des rangs avec les tableaux des auteurs. Le plan indique au moins deux souris regroupées par réplicat. Deux profils par groupe et par âge ne sont pas deux trajectoires individuelles suivies.

| Filtre | Ensemble | Durable | Court | Écart | Cas extrêmes |
|---|---:|---:|---:|---:|---:|
| 0,5 CPM | −0,1283 | 0,3917 | 0,0554 | 0,3363 | 1 sur 9 |
| 1 CPM | −0,1404 | 0,3736 | 0,0416 | 0,3321 | 1 sur 9 |
| 5 CPM | −0,1907 | 0,2949 | −0,0342 | 0,3291 | 3 sur 9 |

Un second programme, sans importer les fonctions du module, a recalculé les rangs par centrage et produit matriciel. À chaque âge, inverser les deux groupes change le signe des contrastes. Les six affectations se ramènent à trois partitions sans orientation. Sur deux âges, les 36 affectations donnent neuf paires de partitions, chacune répétée quatre fois pour la valeur absolue de l’écart. Le minimum bilatéral de cette énumération est 1/9. Aucun résultat de ce test ne peut franchir 5 %.

La permutation des profils évalue l’échangeabilité des étiquettes à chaque âge. Elle ne constitue pas un test spécifique de l’égalité des deux corrélations sous toutes les hypothèses possibles. Les classes ont été choisies notamment sur l’accessibilité à un an. Les trois seuils portent sur les mêmes profils, avec des sous-ensembles différents. La corrélation globale ne représente pas une moyenne pondérée des corrélations de sous-groupes. L’affirmation selon laquelle un signal biologique masqué aurait été démontré doit être retirée.

Les contrastes des tables S9 à S11, calculés sur d’autres ensembles de lignes, donnent 0,311 et −0,037. Ces données partagent les mêmes expériences que les comptages. Ce contrôle de sensibilité ne constitue pas une confirmation externe.

### Côlon et fonctions

La [matrice IGVF](https://api.data.igvf.org/matrix-files/IGVFFI1250KMMT/) est signalée comme non filtrée. Sa taille de 282 446 983 octets et son empreinte MD5 correspondent à celles du dépositaire. Les 77 229 colonnes sont des codes distincts. La [table des auteurs](https://github.com/snagaraja13/colitis_memory/blob/344d7a9a0083cdb87b9139c92244d36b82c9581e/ref/mouse_organoids.cleaned_clone_calls.txt) présente 4 670 entrées, 638 attributions multiples et 440 étiquettes. Le script publié utilise les métadonnées ATAC. Aucune correspondance validée entre les deux modalités n’a été obtenue. Les 52 564 cellules et les 172 clones sont des effectifs rapportés par [Nagaraja et al.](https://www.nature.com/articles/s41586-026-10258-4). Ils n’ont pas été reproduits dans cette analyse.

[Naik et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC5808576/) décrivent une réparation accélérée. Nous n’avons pas recalculé leurs temps de fermeture sur des données individuelles appariées. La méthylation moyenne des pistes du côlon entier ne se substitue pas à une mesure clonale. Les archives humaines ont seulement été inventoriées.

## Contrôles logiciels et limites

Le test de séparation modifie les étiquettes de la série réservée et vérifie que les prévisions y restent inchangées. Ce contrôle porte sur les colonnes testées. La provenance temporelle des variables fournies doit encore être garantie. M3 reçoit une variation antérieure, sans ajustement mécaniste complet. M4 inclut une couverture estimée dans des plis internes. Aucun score biologique comparatif M3 contre M4 n’est disponible. La fonction de retour ne considère que les pertes aux échéances intermédiaires et le retour à l’échéance finale, sans confirmation durable. Elle ne traite pas la censure ni les ruptures comme une analyse de survie.

## Conditions de reproduction

Le dossier contient les manifestes, les résultats du contrôle et les deux scripts supplémentaires. Depuis un dossier contenant le module sous le nom module, utiliser Python 3.12 et les dépendances des deux phases. Le script recheck.py écrit les téléchargements dans fresh. Utiliser un dossier vide pour une nouvelle récupération. Vérifier les 75 statuts avant analyse. Lancer ensuite independent.py fresh. Les contrôles de calcul utilisent les mêmes archives et le même lecteur R que la phase initiale. Ils ne constituent pas une réplication biologique.
