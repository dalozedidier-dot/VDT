"""Synthetic diagnostic for omitted present-state information. No physical units."""
import json
import numpy as np


def gain(x, extra, y):
    def loss(a):
        b = np.linalg.lstsq(a[:800], y[:800], rcond=None)[0]
        return np.mean((y[800:]-a[800:]@b)**2)
    return loss(x)-loss(np.column_stack((x, extra)))


def trial(seed, beta):
    rng = np.random.default_rng(seed)
    state, shear, past, noise = rng.normal(size=(4, 1200))
    history = .8*shear+.6*past
    y = state+shear+beta*history+noise
    reduced = np.column_stack((np.ones(len(y)), state))
    full = np.column_stack((reduced, shear))
    return [gain(reduced, history, y), gain(full, history, y),
            gain(full, rng.permutation(history), y)]


def summary():
    result = {}
    for beta in (0, .1, .25, .5, 1):
        values = np.array([trial(i, beta) for i in range(500)])
        result[str(beta)] = {label: dict(mean=float(v.mean()),
                                         quantiles=np.quantile(v, [.025,.5,.975]).tolist())
                             for label, v in zip(("reduced","full","shuffled"), values.T)}
    return result


if __name__ == "__main__":
    print(json.dumps(summary(), indent=2))
