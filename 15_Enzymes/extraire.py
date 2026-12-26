# Extraction ciblée pour la version 1 du dépôt 4TU. Usage : python extraire.py chemin.opju
import hashlib
import struct
import sys
from pathlib import Path

import numpy as np
import pandas as pd

d = Path(sys.argv[1]).read_bytes()
if (
    hashlib.sha256(d).hexdigest()
    != "64a93568e89c5bd5c34e6cddf636f277c13172672c4948c20364b442ccdaefa5"
):
    raise ValueError("Fichier OPJU inattendu")


def dec(p, n, F=6, G=48, H=2, J=40):
    prev = h = j = 0
    f = {}
    g = {}
    a = []
    mask = 4095
    M = 2**64 - 1
    for i in range(n):
        if i % 2 == 0:
            c = d[p]
            p += 1
        t = (c >> ((i % 2) * 4)) & 15
        l = (t & 7) + int((t & 7) >= 4)
        v = int.from_bytes(d[p : p + l], "little")
        p += l
        x = ((prev + g.get(j, 0)) & M if t >= 8 else f.get(h, 0)) ^ v
        f[h] = x
        h = ((h << F) ^ (x >> G)) & mask
        diff = (x - prev) & M
        g[j] = diff
        j = ((j << H) ^ (diff >> J)) & mask
        prev = x
        a.append(x)
    return np.array(a, dtype="uint64").view("float64"), p


def var(p):
    t = 0
    s = 0
    while True:
        v = d[p]
        p += 1
        t += (v & 127) << s
        s += 7
        if v < 128:
            return t, p


def raw(pos):
    p = pos + 2
    length, p = var(p)
    a = []
    while len(a) < length:
        if d[p : p + 2] != b"\xff\xff":
            if d[p : p + 3] == b"\x01\0\0":
                a.append(np.nan)
                p += 3
                continue
            if d[p : p + 3] == bytes([0, 0, 80]):
                a.append(struct.unpack("<d", d[p + 3 : p + 11])[0])
                p += 11
                continue
            print("strange", p, d[p : p + 24].hex())
            break
        m, p = var(p + 2)
        tag = d[p]
        p += 1
        if tag == 1:
            v, p = var(p)
            assert d[p] == 0 and v == 2 * m
            p += 1
            a.extend([np.nan] * m)
            continue
        assert tag == 0
        target = len(a) + m
        while len(a) < target:
            v, p = var(p)
            t = d[p]
            p += 1
            n = (v + 1) // 2
            if t == 12:
                x, p = dec(p, n)
            elif t in (100, 101):
                x = [0 if t == 100 else np.nan] * n
            elif t == 80:
                x = [struct.unpack("<d", d[p : p + 8])[0]] * n
                p += 8
            elif t == 26:
                x = [0.5] * n
                p += 2
            else:
                raise ValueError((p, t))
            a.extend(x)
        assert len(a) == target
    assert length == len(a) and d[p : p + 2] == bytes([206, 250])
    x = np.array(a)
    x[x == -1.23456789e-300] = np.nan
    return x


for tag, pos in [
    ("montee", [403234, 420932, 421140, 452049]),
    ("descente", [483539, 501239, 501461, 534042]),
    ("aller_retour", [714818, 739035, 739311, 781500]),
]:
    a, b, c, z = map(raw, pos)
    n = len(z)
    assert np.isnan(a[n:]).all() and np.isnan(b[n:]).all() and np.isnan(c[n:]).all()
    assert np.all(np.diff(a[:n]) > 0)
    df = pd.DataFrame({"t_min": a[:n], "Nd_mM": b[:n], "Tr_uM": c[:n], "lissage_uM": z})
    print(tag, df.isna().sum(), df.Tr_uM.corr(df.lissage_uM))
    df.to_csv(Path(__file__).with_name(tag + ".csv"), index=False)
    if tag == "aller_retour":
        levels = b[:n][np.r_[True, np.diff(b[:n]) != 0]]
        up = [0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
        np.testing.assert_allclose(levels, up + up[-2::-1], atol=1e-10, rtol=0)
