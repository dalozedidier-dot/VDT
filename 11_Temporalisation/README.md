# Temporalisation organisationnelle

*Reconfiguration endogène des contraintes, transformation des échelles temporelles et inéquivalence sous reparamétrisation du temps.*

Didier Daloze — extension exploratoire de VDT — 21 décembre 2026.

Cette extension est distincte du socle VDT et de ses hypothèses H1 à H7. La notation TO-H4 ci-dessous désigne le discriminant orbital du programme de temporalisation, pas H4 du socle.

## Objet et statut

Un système peut retrouver les mêmes observables sans restaurer son organisation interne. On examine si cette reconfiguration persistante modifie les relations de progression de ses processus, indépendamment d'une horloge commune. Il s'agit d'une preuve de possibilité dans un modèle construit à cet effet, pas d'une validation physique ni d'une nouvelle théorie du temps.

## Modèle

Trois observables positives x_i évoluent selon dx1/dt = -exp(u)x1, dx2/dt = -exp(v)x2, dx3/dt = -exp(-u-v)x3. Les contraintes suivent du = [u-u³+J(v-u)+alpha(x1²-x3²)]dt + sqrt(2D)dW_u et dv = [v-v³+J(u-v)+alpha(x2²-x3²)]dt + sqrt(2D)dW_v, avec bruits indépendants. Après relaxation des observables, le potentiel est U=(u²-1)²/4+(v²-1)²/4+J(u-v)²/2.

Pour J>1/2, deux minima A=(-1,-1) et B=(1,1) et une séparatrice u+v=0. Pour J<1/3, quatre attracteurs existent. Ces bifurcations et la métastabilité du potentiel quartique couplé sont connues (Berglund, Fernandez et Gentz, 2007 ; Berglund et Gentz, 2010). Au voisinage de J=1/2 la formule classique d'Eyring–Kramers n'est pas uniforme ; la courbure transverse doit être grande devant sqrt(D).

## TO-H4 : discriminant orbital

Sur des observables fixées, des champs F_A et F_B colinéaires par un facteur positif peuvent décrire les mêmes orbites orientées. Des rapports de durées finies ne sont pas invariants sous un changement non linéaire de temps.

Posons p_i=-log(x_i/x_i(0)). Alors dp3/dp1=exp(-2u-v). Pour epsilon>0, I_epsilon=p3(tau_epsilon)/epsilon, où tau_epsilon est le premier passage de p1 à epsilon. Cette quantité est invariante trajectoire par trajectoire sous une reparamétrisation croissante commune. Au voisinage de A et B, elle tend respectivement vers exp(3) et exp(-3). Les deux organisations partagent les mêmes équations fondamentales dans l'espace joint.

Le changement d'horloge s=p1 conduit au générateur L_s=exp(-u)L_t : dérive multipliée par exp(-u), amplitude de diffusion par exp(-u/2).

## Résultats exploratoires et réplication

Les scripts et tableaux sont rangés en trois séries :
- [Métastabilité et taux à temps fixe](controles/README.md)
- [Discriminant à progression fixée](orbital/README.md)
- [Audit du classement et intégration en horloge interne](audit/README.md)

Python 3, NumPy et pandas. Installer les dépendances avec `python -m pip install -r 11_Temporalisation/requirements.txt` depuis la racine du dépôt, puis exécuter les scripts indiqués dans chaque série. Les fichiers CSV sont des résultats simulés et les intervalles bootstrap ne couvrent que l'incertitude d'échantillonnage.

À J=0,6, D=0,20, epsilon=0,20, l'audit rapporte une moyenne de 14,571 contre 0,162 après classement au début de la mesure. Sans franchissement discret de la séparatrice : 15,285 contre 0,127. Par préparation initiale : 9,368 contre 5,309. Le conditionnement sur la survie n'est pas une comparaison à durée physique identique. Un franchissement discret ne prouve pas une transition engagée et peut manquer des recroisements.

## Limites et prochaines étapes

- Tester la convergence numérique et le bruit direct de mesure ; distinguer la persistance de la capacité individuelle de discrimination.
- Contrôler les préparations et les effets de projection ; ne pas assimiler une différence de lois conditionnelles à un changement de générateur fondamental.
- Positionner le protocole par rapport aux réseaux adaptatifs (Gross et Blasius, 2008 ; Berner et al., 2023) et aux processus quantiques multi-temps (Pollock et al., 2018).
- Physique quantique : étudier une contrainte réellement endogène, en distinguant le self-trapping et la rétroaction déjà connus. Le travail de Barontini sur les atomes froids est un point de comparaison, pas une validation de TO-H4.
- Cosmologie : relier une organisation gravitationnelle définie à des observables telles que d ln G / d ln a. Le [programme cosmologique existant](../09_Cosmologie/README.md) et le [test d'accélération](../09_Cosmologie/acceleration/README.md) restent distincts. Aucune prédiction cosmologique discriminante n'est dérivée ici.

L'originalité du programme doit être établie par comparaison bibliographique et confrontation physique indépendante. Les simulations seules ne démontrent ni une loi générale du réel ni l'origine de l'accélération cosmique.
