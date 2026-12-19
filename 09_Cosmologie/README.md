# Hypothèse de transformation organisationnelle cosmologique

Le [test de l’accélération cosmique](acceleration/README.md) confronte la dynamique de deux régions aux distances de Pantheon+ et aux mesures de DESI DR2.

Exploratory quantitative tests of whether progressive gravitational organization of the Universe (voids, filaments, curvature persistence) produces measurable effects on geometric observables or the expansion history beyond standard homogeneous models.

[Résultats et reproduction des tests avec covariance complète et témoins synthétiques](Tests.md). Le script du démarrage rapide conserve le calcul préliminaire.

[Croisement Pantheon+ et DESIVAST sur les données observées](Supernovae.md)

## Hypotheses

- **H1** — Spatial organization: at comparable mean density, different configurations (voids vs dense regions, cosmic web morphology) produce systematically different cosmological observables beyond λCDM simulation predictions.
- **H2** — Historical persistence: geometric consequences of prior transformations remain incompletely captured by instantaneous macroscopic variables.
- **H3** — Cumulative dynamical transformation: these effects contribute significantly to the global expansion history (most constrained by growth measurements).

## Data sources

- DESI DR2 BAO measurements and covariances: https://github.com/CobayaSampler/bao_data/tree/master/desi_bao_dr2
- Pantheon+ supernovae: https://github.com/PantheonPlusSH0ES/DataRelease
- DESIVAST voids (DESI DR1): https://data.desi.lbl.gov/doc/releases/dr1/vac/desivast/
- ASTRA cosmic web catalog (DESI EDR): arXiv:2604.01456 and associated Zenodo release
- Growth rate measurements from DESI peculiar velocities (2026)

## Quick start

```bash
git clone https://github.com/dalozedidier-dot/VDT.git
cd VDT/09_Cosmologie
pip install -r requirements.txt
python -X utf8 scripts/geometric_consistency_desi_dr2.py
```

## Structure

- `scripts/` — analysis scripts
- `data/` — place downloaded public data here (not committed if large)
- `notebooks/` — exploratory Jupyter notebooks
- `results/` — outputs and figures

## Next steps for maximum tests

1. Download DESI DR2 BAO mean/covariance files into `data/desi_bao_dr2/`.
2. Extend the integrated consistency test to nonzero spatial curvature.
3. Extend the Pantheon+ and DESIVAST comparison with the angular mask and ASTRA classifications.
4. Control for known effects (lensing, peculiar velocities, selection biases) using public mocks where available.
5. Compare residuals to predictions from standard N-body / relativistic simulations.

[Retour au cadre VDT](../README.md)
