# TO-H5 — Valeur prédictive conditionnelle et limites
Didier Daloze — bilan corrigé du 22 décembre 2026.

Cette série complète TO-H4 sans changer la numérotation H1–H7 du socle VDT. Données exclusivement synthétiques ; aucune validation physique ou cosmologique.

| Étape | Résultat principal |
|---|---|
| [Robustesse](robustesse/README.md) | Sous-couverture, sensible notamment à D. Le gain face à la persistance était largement un effet de lissage. |
| [Pilote TO-H5](pilote/README.md) | Six configurations, 64 trajectoires chacune. Aucune supériorité au seuil pratique de 5 % dans le pilote. |
| [Contrôles numériques et confirmation](controles/README.md) | Résolution accrue et poids log-espace ; filtre auxiliaire, calibration encore insuffisante. Confirmation sur 512 nouvelles trajectoires, D=0,05, sigma=0,05, 1536 particules : +10,48 % face à AR et +7,64 % face à ExtraTrees. |
| [Contrôle latent générique](latent/README.md) | Mêmes 512 trajectoires réservées, cinq réalisations par filtre. Gain +2,011 % [1,511 ; 2,594], dans la marge pratique ±5 %. Stress hors famille : -1,083 % [-2,388 ; 0,243], 128 trajectoires et deux réalisations. |

**Conclusion corrigée.** Avantage conditionnel face à certains concurrents, mais pas de supériorité pratique établie face au modèle latent générique. Ce dernier récupère une grande partie du gain sans connaître les équations organisationnelles. Les intervalles sont descriptifs, conditionnels au protocole ; le test latent réutilise le jeu de confirmation et ne constitue pas un nouveau test indépendant de celui-ci. Les coûts d'inférence ne sont pas strictement égalisés. Le stress ne prouve ni infériorité statistique ni robustesse universelle. Les erreurs résiduelles même avec D connu ne démontrent pas de limite informationnelle fondamentale.

TO-H4a (identifier), TO-H4b (détecter), TO-H4c (reconstruire) et TO-H5 (prédire) sont des objectifs distincts. Existence, identifiabilité, reconstructibilité, calibration, prédictivité et utilité ne s'impliquent pas automatiquement. La valeur explicative des contraintes physiques doit être distinguée de leur valeur prédictive. Les défauts de calibration, l'incertitude sur D, les transitions, la convergence numérique et la confrontation à un système physique indépendant restent ouverts.

Les protocoles locaux ont été fixés avant les calculs concernés, sans préenregistrement externe. Les scores du pilote et des contrôles TO-H5 portent sur les niveaux futurs bruités à un pas, non les incréments latents des premiers tests. Le score moyen n'établit pas le gain de 5 % pour chaque canal.

## Reproduction
Les répertoires conservent les étapes historiques. Les fichiers NPZ originaux des archives de conversation ne sont pas inclus dans le dépôt ; les scripts permettent de les régénérer. Les tableaux historiques restent distincts des nouvelles exécutions. Voir les instructions de chaque étape et le [workflow de réplication TO-H5](https://github.com/dalozedidier-dot/VDT/actions/workflows/toh5.yml). L'exécution GitHub intégrale reste à vérifier. Les 13 fichiers Python et 21 CSV (fins de ligne LF) correspondent aux empreintes Git des sources locales. Le workflow vérifie que tous les lots et toutes les graines sont présents avant l'agrégation.
