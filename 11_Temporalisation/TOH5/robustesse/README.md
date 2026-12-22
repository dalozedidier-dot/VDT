# Temporalisation organisationnelle — robustesse et prévision (TO-H4)

Extension exploratoire du modèle à contraintes u,v. Données exclusivement synthétiques. Aucun résultat de physique ou de cosmologie.

## Exécution

Python 3, NumPy. Depuis ce dossier : `python robustesse.py` puis `python complement.py`. Les graines sont fixées dans les scripts. Les fichiers CSV sont régénérés. Le complément dépend de reglages.csv produit par robustesse.py.

## Calibration

96 trajectoires par scénario, 40 fenêtres de progression de p1 de 0,05, cinq premières fenêtres exclues. Vérité en temps interne par Euler–Maruyama (ds=0,005), filtre ds=0,01, 192 particules, rééchantillonnage systématique à chaque fenêtre. Relaxation préalable de 20 unités de temps physique. p1 exact, p2 et p3 observés avec erreurs gaussiennes indépendantes sur niveaux logarithmiques cumulés. Priors identiques bimodaux pour tous les scénarios, sans étiquette individuelle. Les trajectoires sont partagées entre filtres nominal et renseigné; les différents scénarios utilisent des graines distinctes. Les couvertures sont marginales et agrégées sur 96 x 35 fenêtres corrélées; il ne s'agit pas de 3360 trajectoires indépendantes. Les intervalles crédibles sont des quantiles pondérés 2,5 et 97,5 %. Le score de Brier concerne le signe de u+v et non une classification à quatre attracteurs. `erreur_si_confiant` est le taux d'erreur de signe sur les fenêtres dont la probabilité postérieure est >0,95 ou <0,05.

Paramètres (J,D,alpha,rho,delta) : nominal (0,6;0,2;1;0;0). Variations une à une J=0,2, D=0,35, rho=0,65, alpha=20, delta=0,35. Pour delta non nul, dp2/ds=exp(v-u+delta*tanh(u+v)), dp3/ds=exp(-2u-v+delta*tanh(u-v)). Le cas nominal_D_filtre_0.05 utilise les mêmes données nominales et un filtre D=0,05. Le faible effet d'alpha ne constitue pas un test sévère car x_i commence à 0,05 et décroît. Le cas J=0,2 ne teste pas la découverte de quatre classes; le prior reste bimodal et le score binaire.

`controle_resolution.csv` compare simultanément un pas divisé par deux et 768 particules, sur les mêmes données nominales. Ce n'est pas une analyse séparée des erreurs de pas et de Monte-Carlo. Le filtre renseigné utilise les paramètres vrais mais reste approximatif; la calibration ne peut donc pas être supposée même lorsque le mécanisme est connu.

## Prévision

Cible : incrément latent non bruité de p2 et p3 à la fenêtre suivante. Prévisions causales. 96 trajectoires nominales de test; 64 trajectoires distinctes pour le réglage des hyperparamètres des témoins, avec accès aux cibles latentes synthétiques pour la validation (avantage accordé aux témoins). Persistance tronquée à zéro, EMA causale, filtre de Kalman à tendance locale [niveau, incrément] et filtre bootstrap à 192 particules sur les log-incréments indépendants en marche aléatoire (sans u,v ni relations organisationnelles imposées). Réglages par canal. Ce dernier contrôle partage l'architecture bootstrap mais pas le prior ni la loi dynamique; il ne constitue pas une égalisation parfaite de toute capacité de lissage. 

Le complément ajoute une régression autorégressive multivariée ridge sur les incréments bruités avec 128 trajectoires d'apprentissage indépendantes, cibles d'apprentissage propres (privilège synthétique), validation sur les 64 trajectoires et test sur les 96 précédentes. Les témoins utilisent les mêmes observables et aucun état interne u,v. Le choix des fenêtres et pénalités est fait avant l'évaluation de test. Les IC bootstrap percentile à 95 % des différences de RMSE (témoin moins filtre organisationnel) rééchantillonnent 2000 fois les trajectoires entières, et non les fenêtres. Ils n'incluent pas l'incertitude d'ajustement des hyperparamètres ni de discrétisation. Un intervalle comprenant zéro ne démontre pas une équivalence. `prediction.csv` utilise le filtre organisationnel à 192 particules; `prediction_resolution.csv` utilise celui à 768 particules et ds=0,005; les autres références sont identiques sauf mention contraire. Le contrôle 768 est exploratoire et ne constitue pas un protocole préenregistré.

La comparaison ne prouve ni l'absence générale de valeur prédictive des contraintes ni une valeur prédictive intrinsèque. Elle limite la revendication aux scénarios, horizons, témoins et conditions numériques testés. Les paramètres incertains ne sont pas inférés conjointement; les mécanismes hors modèle, erreurs non gaussiennes, bruit de p1, prévision sous mauvaise spécification, et détection en ligne d'événements restent à tester.

Contrôle additionnel à nombre de particules égal : `python particules_controle.py` ajuste puis évalue le filtre à log-taux indépendants avec 768 particules ; résultats dans `particules_768.csv`. Pas d'IC appariés pour ce contrôle additionnel. Les deux architectures conservent des transitions, priors et coûts de propagation distincts.
