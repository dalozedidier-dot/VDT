# Audit des classements et de l'horloge interne

Exécuter `python audit.py` puis `python horloge_interne.py` dans ce dossier. Résultats : [audit.csv](audit.csv) et [horloge_interne.csv](horloge_interne.csv).

Audit : 3 lots de 4096 trajectoires, J=0,6, epsilon=0,2, alpha=1, relaxation de 20 unités et x=0,05 au début de la mesure. La graine des deux premiers lots correspond à des lots précédents, mais le flux de bruit pendant la mesure diffère car les trajectoires s'arrêtent à epsilon=0,2 au lieu de 0,5. Les classements sont : préparation initiale, signe de u+v au début de la mesure, absence ou présence de franchissement discret de la séparatrice et engagement dans le demi-plan opposé au-delà de |u+v|=1. Ce dernier critère ne démontre pas une transition métastable définitive.

Les progressions sont interpolées au dernier pas et le changement de bassin est évalué avant ce pas, d'où une incertitude de discrétisation. IC bootstrap percentile 1000, conditionnels au modèle et au pas. La pure horloge alternative dans audit.py est dtheta=(0,3+exp(u/2))dt.

Horloge interne : deux lots de 4096 trajectoires, même relaxation et dynamique, puis intégration directe du processus changé de temps s=p1, dérive multipliée par exp(-u), bruit par exp(-u/2). Pas ds=0,001 ou 0,0005. Les durées physiques diffèrent entre groupes, donc le conditionnement de survie n'est pas équivalent à un temps physique fixé. Les moyennes conditionnelles sont comparées sans prétendre prouver une nouveauté physique ni une convergence exhaustive.

Les trois scripts d'analyse originaux et celui d'horloge interne conservent leurs graines fixes. Les CSV importés peuvent avoir des différences de représentation textuelle des nombres ou des valeurs manquantes dues à l'export ; la réplication locale génère les tables à nouveau.
