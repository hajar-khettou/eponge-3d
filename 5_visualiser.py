"""Affiche les nuages de points cote a cote (sans masque / avec masque).

Usage :
    python 5_visualiser.py              -> les 4 nuages dans une fenetre
    python 5_visualiser.py fichier.ply  -> un seul nuage
Clic gauche + glisser pour tourner, molette / clic droit pour zoomer.
"""
import sys
import numpy as np
import matplotlib.pyplot as plt

NUAGES = [
    ("work/nuage_epars_0.ply",   "1. SANS masque - nuage complet (sfm.py)"),
    ("work/eponge_isolee.ply",   "2. SANS masque - eponge isolee (isoler_eponge.py)"),
    ("work2/eponge_masquee.ply", "3. AVEC masque - triangulation (3_triangulation.py)"),
    ("work2/eponge_finale.ply",  "4. AVEC masque - filtre (4_filtre.py)"),
]
MAX_POINTS = 30000  # au-dela, on sous-echantillonne pour que ca reste fluide


def lire_ply(chemin):
    """Lit un .ply binaire ou ascii (x y z r g b)."""
    d = open(chemin, "rb").read()
    fin = d.index(b"end_header") + len(b"end_header")
    fin = d.index(b"\n", fin) + 1
    entete = d[:fin].decode("ascii", "replace")
    n = int(next(l.split()[2] for l in entete.splitlines() if l.startswith("element vertex")))
    if "format ascii" in entete:
        a = np.loadtxt(d[fin:].decode().splitlines()[:n])
        return a[:, :3], a[:, 3:6] / 255
    a = np.frombuffer(d[fin:], count=n, dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"),
                                                ("r", "u1"), ("g", "u1"), ("b", "u1")])
    P = np.c_[a["x"], a["y"], a["z"]].astype(float)
    C = np.c_[a["r"], a["g"], a["b"]] / 255
    return P, C


def dessiner(ax, chemin, titre):
    P, C = lire_ply(chemin)
    n = len(P)
    # Enleve les points tres eloignes (1 % de chaque cote) pour bien cadrer
    lo, hi = np.percentile(P, 1, axis=0), np.percentile(P, 99, axis=0)
    garde = np.all((P >= lo) & (P <= hi), axis=1)
    P, C = P[garde], C[garde]
    if len(P) > MAX_POINTS:
        i = np.random.default_rng(0).choice(len(P), MAX_POINTS, replace=False)
        P, C = P[i], C[i]
    ax.scatter(P[:, 0], P[:, 1], P[:, 2], c=C, s=1.5, depthshade=False)
    ax.set_title(f"{titre}\n{n} points", fontsize=9)
    ax.set_box_aspect(np.ptp(P, axis=0))
    ax.set_axis_off()
    print(f"{chemin:28s} {n:7d} points")


if len(sys.argv) > 1:
    fig = plt.figure(figsize=(9, 8))
    dessiner(fig.add_subplot(projection="3d"), sys.argv[1], sys.argv[1])
else:
    fig = plt.figure(figsize=(14, 10))
    for k, (chemin, titre) in enumerate(NUAGES):
        dessiner(fig.add_subplot(2, 2, k + 1, projection="3d"), chemin, titre)
fig.tight_layout()
plt.show()
