import numpy as np
import matplotlib.colors as mc
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ENTREE = "work2/eponge_masquee.ply"
SORTIE = "work2/eponge_finale.ply"

# 1. Lecture du nuage (x, y, z, rouge, vert, bleu)
d = open(ENTREE, "rb").read()
h = d.index(b"end_header\n") + len(b"end_header\n")
a = np.frombuffer(d[h:], dtype=[("x","<f4"),("y","<f4"),("z","<f4"),
                                ("r","u1"),("g","u1"),("b","u1")])
P = np.c_[a["x"], a["y"], a["z"]].astype(float)
C = np.c_[a["r"], a["g"], a["b"]]
print("points au total :", len(P))

# 2. Filtre couleur : garder le jaune-orange (teinte, saturation, luminosite)
hsv = mc.rgb_to_hsv(C / 255)
jaune = (hsv[:,0] > 0.06) & (hsv[:,0] < 0.18) & (hsv[:,1] > 0.4) & (hsv[:,2] > 0.4)
print("points jaunes :", jaune.sum())
Q, QC = P[jaune], C[jaune]

# 3. Garder le plus gros groupe de points proches (enleve les points isoles)
paires = cKDTree(Q).query_pairs(0.5, output_type="ndarray")
graphe = coo_matrix((np.ones(len(paires)), (paires[:,0], paires[:,1])), shape=(len(Q), len(Q)))
_, groupe = connected_components(graphe, directed=False)
gros = np.bincount(groupe).argmax()
S, SC = Q[groupe == gros], QC[groupe == gros]
print("points de l'eponge :", len(S))
print("taille (unites COLMAP) :", S.max(0) - S.min(0))

# 4. Enregistrer en .ply avec les couleurs
with open(SORTIE, "w") as f:
    f.write("ply\nformat ascii 1.0\nelement vertex %d\n" % len(S))
    f.write("property float x\nproperty float y\nproperty float z\n")
    f.write("property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n")
    np.savetxt(f, np.c_[S, SC], fmt="%f %f %f %d %d %d")
print("ecrit :", SORTIE)
