"""Genere des GIF qui tournent (360 degres) pour chaque nuage de points.

Usage :
    python3 6_gifs.py
Resultat : dossier gifs/
"""
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

SORTIE = pathlib.Path("gifs"); SORTIE.mkdir(exist_ok=True)
NB_IMAGES = 72        # 72 images x 5 degres = un tour complet
DUREE_MS = 70         # duree d'une image du GIF
ELEVATION = 25        # angle de vue au-dessus de l'objet (degres)
FOND = "#1b1b1f"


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
    return (np.c_[a["x"], a["y"], a["z"]].astype(float),
            np.c_[a["r"], a["g"], a["b"]] / 255)


# --- Lecture des 4 nuages (tous dans le meme repere COLMAP) ---
complet, c_complet = lire_ply("work/nuage_epars_0.ply")
isolee, c_isolee = lire_ply("work/eponge_isolee.ply")
masquee, c_masquee = lire_ply("work2/eponge_masquee.ply")
finale, c_finale = lire_ply("work2/eponge_finale.ply")

# --- Redresser la scene : le fond marin devient horizontal ---
# Le nuage complet est surtout le fond marin : sa direction de plus faible
# dispersion (ACP) est la normale du fond -> on en fait l'axe vertical.
lo, hi = np.percentile(complet, 2, axis=0), np.percentile(complet, 98, axis=0)
coeur = complet[np.all((complet >= lo) & (complet <= hi), axis=1)]
centre_fond = np.median(coeur, axis=0)
_, vecs = np.linalg.eigh(np.cov((coeur - centre_fond).T))
haut = vecs[:, 0]
if (finale.mean(0) - centre_fond) @ haut < 0:   # l'eponge doit etre au-dessus du fond
    haut = -haut
R = np.c_[vecs[:, 2], np.cross(haut, vecs[:, 2]), haut]   # colonnes = nouveaux axes


def redresser(P):
    return (P - centre_fond) @ R


complet, isolee, masquee, finale = map(redresser, (complet, isolee, masquee, finale))

# Points supprimes par le filtre = points de eponge_masquee absents de eponge_finale
dist = np.linalg.norm(masquee[:, None, :] - finale[None, :, :], axis=2).min(1)
supprimes = dist > 1e-3
print(f"filtre : {supprimes.sum()} points supprimes sur {len(masquee)}")

# Cadre commun a toutes les vues de l'eponge (meme echelle pour comparer)
ref = np.r_[isolee, finale]
c_eponge = (np.percentile(ref, 1, axis=0) + np.percentile(ref, 99, axis=0)) / 2
r_eponge = (np.percentile(ref, 99, axis=0) - np.percentile(ref, 1, axis=0)).max() / 2 * 1.25


def regler_axes(ax, centre, rayon, titre):
    ax.set_facecolor(FOND)
    for f, c in zip((ax.set_xlim, ax.set_ylim, ax.set_zlim), centre):
        f(c - rayon, c + rayon)
    ax.set_box_aspect((1, 1, 1))
    ax.set_axis_off()
    ax.set_title(titre, color="white", fontsize=11, pad=0)


def faire_gif(nom, panneaux, taille):
    """panneaux = liste de (P, couleurs, taille_points, centre, rayon, titre, legende)."""
    fig = plt.figure(figsize=taille, dpi=100, facecolor=FOND)
    axes = []
    for k, (P, C, s, centre, rayon, titre, legende) in enumerate(panneaux):
        ax = fig.add_subplot(1, len(panneaux), k + 1, projection="3d")
        regler_axes(ax, centre, rayon, titre)
        ax.scatter(*P.T, c=C, s=s, depthshade=False, linewidths=0, axlim_clip=True)
        if legende:
            ax.text2D(0.5, 0.02, legende, transform=ax.transAxes, ha="center",
                      color="#cccccc", fontsize=9)
        axes.append(ax)
    fig.subplots_adjust(0, 0, 1, 0.93, wspace=0)
    images = []
    for i in range(NB_IMAGES):
        for ax in axes:
            ax.view_init(elev=ELEVATION, azim=i * 360 / NB_IMAGES)
        fig.canvas.draw()
        images.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[..., :3]))
    plt.close(fig)
    images = [im.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for im in images]
    images[0].save(SORTIE / nom, save_all=True, append_images=images[1:],
                   duration=DUREE_MS, loop=0, optimize=True)
    print("ecrit :", SORTIE / nom)


def melange(*groupes):
    """Concatene (P, C) et melange l'ordre pour qu'aucun groupe ne masque l'autre."""
    P = np.concatenate([g[0] for g in groupes]); C = np.concatenate([g[1] for g in groupes])
    i = np.random.default_rng(0).permutation(len(P))
    return P[i], C[i]


def couleur(hexa, n):
    return np.tile(matplotlib.colors.to_rgb(hexa), (n, 1))


# --- 1. Nuage complet sans masque (sous-echantillonne pour rester fluide) ---
i = np.random.default_rng(0).choice(len(complet), min(40000, len(complet)), replace=False)
lo, hi = np.percentile(complet, 2, axis=0), np.percentile(complet, 98, axis=0)
faire_gif("1_sans_masque_nuage_complet.gif",
          [(complet[i], c_complet[i], 1.2, (lo + hi) / 2, (hi - lo).max() / 2 * 1.1,
            "SANS masque - nuage complet", f"{len(complet)} points")], (6, 6))

E = (c_eponge, r_eponge)
# --- 2 a 4. Chaque eponge seule, meme cadre et meme echelle ---
faire_gif("2_sans_masque_eponge_isolee.gif",
          [(isolee, c_isolee, 4, *E, "SANS masque - eponge isolee", f"{len(isolee)} points")], (6, 6))
faire_gif("3_avec_masque_avant_filtre.gif",
          [(masquee, c_masquee, 4, *E, "AVEC masque - avant filtre", f"{len(masquee)} points")], (6, 6))
faire_gif("4_avec_masque_apres_filtre.gif",
          [(finale, c_finale, 4, *E, "AVEC masque - apres filtre", f"{len(finale)} points")], (6, 6))

# --- 5. Effet du filtre : points supprimes en rouge ---
P, C = melange((finale, c_finale), (masquee[supprimes], couleur("#ff3b30", supprimes.sum())))
faire_gif("5_effet_du_filtre.gif",
          [(P, C, 4, *E, "Effet du filtre",
            f"rouge = {supprimes.sum()} points supprimes / {len(finale)} gardes")], (6, 6))

# --- 6. Superposition sans masque (bleu) / avec masque (orange) ---
P, C = melange((isolee, couleur("#3fa7ff", len(isolee))), (finale, couleur("#ff9f1c", len(finale))))
faire_gif("6_superposition_sans_vs_avec_masque.gif",
          [(P, C, 4, *E, "Superposition des deux methodes",
            f"bleu = sans masque ({len(isolee)})   orange = avec masque ({len(finale)})")], (6, 6))

# --- 7. Les 3 eponges cote a cote, rotation synchronisee ---
faire_gif("7_comparaison_cote_a_cote.gif",
          [(isolee, c_isolee, 3, *E, "SANS masque - isolee", f"{len(isolee)} points"),
           (masquee, c_masquee, 3, *E, "AVEC masque - avant filtre", f"{len(masquee)} points"),
           (finale, c_finale, 3, *E, "AVEC masque - apres filtre", f"{len(finale)} points")],
          (13.5, 5))
