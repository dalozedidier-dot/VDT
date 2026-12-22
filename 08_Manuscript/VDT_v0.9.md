# Viabilité dynamique et transformabilité
## Les possibilités d’évolution après récupération
Didier Daloze · Manuscrit de travail 0.9 · 22 décembre 2026

### La continuité et ses conditions

Deux récifs présentent aujourd’hui la même couverture corallienne. Le premier a retrouvé ce niveau après une chute brutale. La couverture du second a peu varié. Pour évaluer leur capacité à supporter une nouvelle perturbation, il faudrait connaître leur réponse à une exposition comparable. Les relevés permettent de suivre la couverture au fil des années. Ils laissent ouverte la question de l’intensité des perturbations auxquelles chacun a été soumis.

Cette difficulté traverse les travaux réunis ici. La [version 0.8](../VDT_v0.8.pdf) définit la viabilité relativement aux conditions de continuité retenues, la transformabilité relativement aux configurations accessibles et la méta-viabilité relativement au maintien ou au renouvellement de ces capacités. La présente version reprend ces définitions et développe les conditions expérimentales nécessaires pour distinguer ces propriétés.

Pour une observation donnée, plusieurs états internes peuvent rester compatibles avec la mesure. À horizon, ressources et interventions fixés, chaque état interne détermine une distribution de réponses. La restauration de la mesure laisse subsister une incertitude sur cette distribution. À l’inverse, si le système retrouve son état dynamique complet sous la même loi et dans le même environnement, le modèle attribue les mêmes probabilités aux évolutions futures. Une différence persistante invite à rechercher les informations manquantes ou les conditions qui ont changé.

La distinction importe aussi lorsque l’on compte les possibilités accessibles. Dans les [contacts professionnels](../11_Accessibilite/README.md), l’inversion calculée de l’ordre des rencontres conserve le nombre total de couples accessibles par symétrie des liens. Sur 108 fenêtres horaires, 50 comportent au moins une destination dont le nombre d’origines possibles reste identique alors que leur identité change. La mesure d’une couverture globale peut ainsi masquer un renouvellement de ses composantes.

### Le retour de la couverture corallienne

Les relevés d’Emslie permettent de comparer plusieurs prévisions de reprise sur les mêmes épisodes. Après une perte annuelle d’au moins 30 %, 92 épisodes concernant 44 récifs disposent des observations nécessaires aux trois échéances. La reprise correspond à une couverture atteignant 80 % du niveau précédant la perte. Ajouter une année d’histoire au modèle de référence réduit le score de Brier médian de 0,00856 à un an, 0,00618 à deux ans et 0,00375 à trois ans. Les vingt répartitions réutilisent les mêmes récifs. Les résultats deviennent moins réguliers aux seuils de perte de 20 et 40 %. La sélection des suivis complets peut favoriser certains récifs.

Pour étudier la période qui suit la reprise, j’ai retenu les récifs ayant regagné en un an au moins 80 % de leur couverture antérieure après une chute de 30 % ou davantage. Chaque témoin présente deux mesures antérieures situées à 10 % près de son niveau actuel. L’appariement privilégie les couvertures les plus proches la même année et dans la même région. Chaque récif intervient au plus une fois par analyse.

Avec une tolérance de cinq points de couverture, sept paires subsistent. Deux récifs ayant récupéré et un témoin perdent au moins 30 % de leur couverture l’année suivante. À deux points près, il reste deux paires. Lorsque la récupération doit atteindre 100 % du niveau antérieur, il reste également deux paires à cinq points près. Ces effectifs et l’absence de mesure du second choc empêchent d’attribuer les nouvelles pertes à une fragilité acquise. Pour tester cette explication, il faudrait relier les sites à une mesure indépendante de l’exposition thermique ou mécanique et comparer leurs réponses à intensité comparable.

### La trajectoire électrique et thermique

Sur quatre cellules de la NASA, 636 décharges permettent de suivre la tension, la température et la charge électrique extraite. Pour chaque seuil de tension, la charge est calculée par intégration du courant mesuré dans le temps physique. La courbe obtenue dans l’espace de ces trois grandeurs peut ensuite être parcourue avec une autre horloge sans modifier les coordonnées aux premiers franchissements. Recalculer la charge en intégrant le même courant sur une durée artificiellement modifiée changerait en revanche le problème physique.

La fraction de durée écoulée à 3,55 V entre 3,80 et 3,30 V diminue de 6,0 à 9,9 points selon la cellule entre les premiers et derniers tiers de sa série. Cette fraction résiste à une dilatation uniforme du temps. Une transformation non linéaire de l’horloge peut la modifier. Les coordonnées de charge et de température à tension fixée offrent un contrôle plus général de la forme de la trajectoire.

La comparaison prédictive conserve 578 cycles disposant des mesures antérieures requises. Une régression linéaire régularisée apprend sur trois cellules et prévoit la quatrième. À 3,55 V, le modèle connaît le rang du cycle, la capacité précédente, les dernières valeurs disponibles de résistance électrolytique et de transfert de charge, la température et la charge extraite. Il utilise aussi une estimation de l’état de charge à 3,80 V obtenue en rapportant la charge extraite à la capacité précédente sous hypothèse de charge initiale complète. Ces indicateurs décrivent imparfaitement le vieillissement et peuvent être anciens. Le modèle enrichi reçoit les variations de charge et de température entre 3,80 et 3,55 V.

| Cellule réservée | Cycles | Gain sur l’échauffement | Gain sur la charge extraite |
|---|---:|---:|---:|
| B0005 | 149 | 37,67 % | 22,05 % |
| B0006 | 149 | −5,18 % | ≈ 0 % |
| B0007 | 149 | 35,52 % | 25,37 % |
| B0018 | 131 | −131,82 % | −54,33 % |

Le gain mesure la réduction relative de l’erreur absolue moyenne entre 3,55 et 3,30 V. Pour B0018, l’erreur thermique passe de 0,098 à 0,227 °C. Cet échec de transfert interdit de conclure à un avantage général de l’histoire récente. La comparaison porte sur quatre unités physiques. Les mesures d’impédance et la capacité antérieure ne garantissent pas l’égalité de l’état électrochimique.

### Le renouvellement de l’activité

Dans le [modèle initial](../11_Temporalisation/TOH6/signature/README.md), une préparation extérieure modifie l’activité avant la restauration des observables. Le facteur proche de 352 entre deux moyennes décrit une configuration simulée. Pour examiner la possibilité d’une alternance entretenue par la dynamique interne, j’ai conservé les contraintes et leurs couplages en ajoutant un renouvellement continu de chaque activité.

Avec les taux respectifs exp(u), exp(v) et exp(−u−v), l’activité varie suivant τ dxᵢ/dt = r(1−xᵢ) − tauxᵢ xᵢ. Pour chaque contrainte zᵢ, la dérivée vaut zᵢ − zᵢ³ + 0,6(zⱼ−zᵢ) + α(xᵢ²−x₃²). Les trois activités démarrent à 0,05. Les contraintes démarrent près de −1 ou de +1, avec un écart de 0,01 entre elles. Aucun signal variable ni remise à zéro n’intervient ensuite.

Entre les instants 50 et 200, la moyenne des contraintes passe 17 fois d’un côté à l’autre de la bande comprise entre −0,5 et +0,5 pour r = 0,5, τ = 10 et α = 5. À α = 10, le nombre atteint 27. Les deux départs et les deux bornes du pas d’intégration donnent les mêmes comptages. Dans les configurations témoins sans rétroaction, sans renouvellement ou avec τ = 1, aucun passage complet ne subsiste sur cette période. La simulation établit une alternance sur un intervalle fini dans un système autonome au sens mathématique. La loi de renouvellement reste imposée et son coût physique demeure à modéliser. La stabilité asymptotique d’un cycle limite reste à établir.

### Expansion et croissance des structures

La cohérence entre expansion et croissance fournit un contrôle indépendant des expériences précédentes. Dans le régime linéaire sous l’horizon, pour une matière sans pression en relativité générale, une composante sombre lisse et une croissance indépendante de l’échelle, posons x = ln a, E = H/H₀, S = σ₈ et F = dS/dx = fσ₈. La prime désigne une dérivée par rapport à x. L’équation de croissance s’écrit

$$F' + (2 + E'/E) F = 3 Ω_{m0} S/(2a^3 E^2).$$

En multipliant par a²E et en écrivant J(x) comme l’intégrale de F depuis le premier point, on obtient sur chaque intervalle

$$\Delta(a^2 E F) = A \int \frac{dx}{aE} + B \int \frac{J(x)}{aE} dx.$$

Les constantes sont B = 3Ωₘ₀/2 et A = B S(x initial). Deux intervalles permettent de les ajuster quand les deux colonnes sont indépendantes. Les deux suivants servent à comparer les variations prévues et simulées. Cette formulation évite de dériver les observations de croissance. Elle partage des données aux frontières et dans J, ce qui impose de propager leurs covariances.

Sur quatre intervalles égaux de x entre −1 et 0, le modèle de référence donne des résidus relatifs inférieurs à 2 × 10⁻⁸ au maillage le plus fin. Une augmentation locale de 10 % du terme gravitationnel, centrée en x = −0,2 avec une largeur de 0,08 dans l’exponentielle gaussienne, produit des résidus de 1,11 % et 4,36 %. Une augmentation constante de 10 % est absorbée par les coefficients. Ce défaut d’identification limite le test aux écarts dont la forme échappe à cet ajustement.

Ce calcul prolonge les tests de cohérence de la croissance. Une prédiction propre à VDT exigerait de déduire la forme de la perturbation d’un mécanisme physique indépendant. Les résidus actuels proviennent entièrement de simulations. Le test sur observations nécessitera des mesures conjointes d’expansion et de croissance, leur covariance et une vérification des hypothèses de reconstruction.

### Ce que permet de conclure une récupération

La question de la restauration se précise lorsque l’on distingue la fonction retrouvée de la réponse à une nouvelle sollicitation. La couverture d’un récif renseigne sur son rétablissement à une date donnée. Sa vulnérabilité future exige une mesure de l’exposition suivante. Dans les batteries, une trajectoire antérieure peut améliorer une prévision sur certaines cellules et la détériorer sur d’autres. L’histoire conserve un intérêt explicatif à condition de préciser quelles traces persistent, comment elles sont mesurées et sur quelles unités leur influence se retrouve.

La démonstration la plus exigeante consisterait à retrouver une même fonction, à imposer une sollicitation comparable et à identifier une transformation devenue réalisable ou inaccessible dans un horizon et un budget définis. Les observations réunies ici documentent plusieurs étapes de cette démarche. La question de la perte effective d’une possibilité après récupération demeure ouverte.

### Données, programmes et références

- Daloze, D. [Fondements de VDT, version 0.8](../VDT_v0.8.pdf) et [protocole de reproduction](../07_Replication/V09.md).
- Emslie, M. J. (2024). [Increasing disturbance frequency undermines coral reef recovery](https://doi.org/10.5281/zenodo.11375985). [Analyses](../13_Recifs/).
- NASA Ames. [Li-ion Battery Aging Datasets](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets). [Conversion utilisée et limites](../14_Batteries/README.md).
- [Dynamique autonome](../11_Temporalisation/autonome.py) et [contrôle expansion-croissance](../09_Cosmologie/scripts/croissance.py).
- [Travaux antérieurs sur les tests de croissance](https://arxiv.org/abs/1409.3697) et [application aux observations](https://arxiv.org/abs/1410.0338).
