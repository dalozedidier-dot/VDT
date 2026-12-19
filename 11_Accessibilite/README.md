# L’ordre des contacts et les parcours possibles

Les [contacts observés en milieu professionnel par Génois et ses collègues](https://sociopatterns.org/datasets/contacts-in-a-workplace/) comprennent 9 827 enregistrements à pas de vingt secondes et 92 identifiants. Le programme ne publie que des agrégats. Dans une fenêtre, chaque origine peut attendre ou franchir un lien actif par pas de temps. Deux liens simultanés ne peuvent pas être enchaînés immédiatement.

L’inversion de la chronologie conserve les contacts et transpose la relation d’accessibilité puisque les liens sont symétriques. La conservation du nombre total de couples accessibles découle de cette construction. Le nombre de couples qui changent dépend des observations.

Sur 108 fenêtres horaires non vides, 97 changent de relation. Sur 8 065 couples orientés accessibles cumulés hors diagonale, 2 709 sont remplacés. Dans 50 fenêtres, au moins une destination conserve le même nombre d’origines possibles tout en changeant leur identité. Les [résultats](fenetres.csv) comparent cinq horizons. Les fenêtres sont alignées sur minuit et une même paire peut revenir dans plusieurs fenêtres.

Ce contrôle opérationnalise une partie de M0, M2 et M3. L’ordre inversé est un scénario calculé sur un enregistrement réel. Les données ne renseignent pas sur une transmission effective ou sur une transformation des règles d’accès.

Depuis la racine, lancer « python 11_Accessibilite/contacts.py contacts.zip --check » avec NumPy. Le programme vérifie l’empreinte de l’archive publique de SocioPatterns avant le calcul.
