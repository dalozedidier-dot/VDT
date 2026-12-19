#!/usr/bin/env python3
"""
Elementary geometric consistency test on DESI DR2 anisotropic BAO measurements.

Compares observed variation in transverse comoving distance DM/rd
with the variation reconstructed by integrating Hubble distances DH/rd
under the assumption of a flat FLRW geometry.

This is a simplified check (sparse points, basic interpolation).
For more advanced tests see Koksbang & Heinesen (2026).

Data source: https://github.com/CobayaSampler/bao_data/tree/master/desi_bao_dr2
"""

import numpy as np
from scipy.interpolate import interp1d
from scipy.integrate import cumulative_trapezoid

# Approximate DESI DR2 anisotropic measurements (z, DM/rd, err_DM, DH/rd, err_DH)
# Values from public Cobaya files / DESI Collaboration 2025
DATA = np.array([
    [0.510, 13.588, 0.167, 21.863, 0.425],
    [0.706, 17.351, 0.177, 19.455, 0.330],
    [0.934, 21.576, 0.152, 17.641, 0.193],
    [1.321, 27.601, 0.318, 14.176, 0.221],
    [1.484, 30.512, 0.760, 12.817, 0.516],
    [2.330, 38.988, 0.531,  8.632, 0.101],
])

def main():
    z = DATA[:, 0]
    dm = DATA[:, 1]
    dh = DATA[:, 3]

    # Simple pairwise differences
    print("Interval | delta_DM_obs | delta_DM_recon (trap) | relative | approx sigma")
    print("-" * 60)

    for i in range(len(z) - 1):
        dz = z[i+1] - z[i]
        dm_obs = dm[i+1] - dm[i]
        # Trapezoidal integration of c/H ~ DH (in units of rd)
        dm_recon = 0.5 * (dh[i] + dh[i+1]) * dz
        rel = (dm_obs - dm_recon) / dm_recon if dm_recon != 0 else np.nan
        # Very rough uncertainty (not full covariance)
        err = np.sqrt(DATA[i, 2]**2 + DATA[i+1, 2]**2)
        sigma = abs(dm_obs - dm_recon) / err if err > 0 else np.nan
        print(f"{z[i]:.3f}-{z[i+1]:.3f} | {dm_obs:7.3f} | {dm_recon:7.3f} | {rel*100:6.2f}% | {sigma:.2f}")

    print("\nNote: This is an elementary check. Full covariance and better reconstruction needed for rigorous tests.")
    print("Download exact files from CobayaSampler/bao_data for production use.")

if __name__ == "__main__":
    main()
