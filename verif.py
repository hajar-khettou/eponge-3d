import pycolmap, numpy as np
def stats(chemin):
    db = pycolmap.Database.open(chemin) if hasattr(pycolmap.Database, "open") else pycolmap.Database(chemin)
    n = [len(db.read_keypoints(im.image_id)) for im in db.read_all_images()]
    return np.mean(n), np.min(n), np.max(n)
print("sans masque  (work/db.db)  : moyenne %.0f  min %d  max %d" % stats("work/db.db"))
print("avec masque  (work2/db.db) : moyenne %.0f  min %d  max %d" % stats("work2/db.db"))
