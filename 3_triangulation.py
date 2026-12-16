import pycolmap, pathlib, shutil, sys

DB = "work2/db.db"
MODELE = "work/sparse/0"
IMAGES = "images"
SORTIE = pathlib.Path("work2")

# 1. Numeros d'images de la NOUVELLE base (par nom de fichier)
db = pycolmap.Database.open(DB) if hasattr(pycolmap.Database, "open") else pycolmap.Database(DB)
nouveau = {im.name: im.image_id for im in db.read_all_images()}
print("images dans la base :", len(nouveau))

# 2. Export du modele en texte, puis renumerotation des images
tmp = SORTIE / "modele_txt"
if tmp.exists(): shutil.rmtree(tmp)
tmp.mkdir(parents=True)
pycolmap.Reconstruction(MODELE).write_text(str(tmp))

lignes = open(tmp / "images.txt").read().split("\n")
sortie, ancien2nouveau, i = [], {}, 0
while i < len(lignes):
    l = lignes[i]
    if l.startswith("#") or not l.strip():
        sortie.append(l); i += 1; continue
    p = l.split()
    ancien, nom = int(p[0]), p[9]
    if nom not in nouveau:
        sys.exit("image absente de la base : " + nom)
    ancien2nouveau[ancien] = nouveau[nom]
    p[0] = str(nouveau[nom])
    sortie.append(" ".join(p)); sortie.append("")
    i += 2
open(tmp / "images.txt", "w").write("\n".join(sortie) + "\n")

fr = []
for l in open(tmp / "frames.txt").read().split("\n"):
    if l.startswith("#") or not l.strip():
        fr.append(l); continue
    p = l.split()
    p[-1] = str(ancien2nouveau[int(p[-1])])
    p[0] = p[-1]
    fr.append(" ".join(p))
open(tmp / "frames.txt", "w").write("\n".join(fr) + "\n")
open(tmp / "points3D.txt", "w").write("")

# 3. Triangulation avec les positions de camera fixes
rec = pycolmap.Reconstruction()
rec.read_text(str(tmp))
out = SORTIE / "tri"; out.mkdir(exist_ok=True)
res = pycolmap.triangulate_points(rec, DB, IMAGES, str(out))
print(res.summary())
res.export_PLY(str(SORTIE / "eponge_masquee.ply"))
print("ecrit work2/eponge_masquee.ply")
