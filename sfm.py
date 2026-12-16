import pycolmap, pathlib, time

img = pathlib.Path("images")
out = pathlib.Path("work"); out.mkdir(exist_ok=True)
db = out / "db.db"
t = time.time()

fo = pycolmap.FeatureExtractionOptions()
fo.max_image_size = 2000
fo.sift.max_num_features = 6000
ro = pycolmap.ImageReaderOptions()
ro.camera_model = "OPENCV"
pycolmap.extract_features(db, img, camera_mode=pycolmap.CameraMode.SINGLE,
                          reader_options=ro, extraction_options=fo)
print("features", time.time() - t, flush=True)

pycolmap.match_exhaustive(db)
print("matches", time.time() - t, flush=True)

(out / "sparse").mkdir(exist_ok=True)
maps = pycolmap.incremental_mapping(db, img, out / "sparse")
for k, m in maps.items():
    print(k, m.summary(), flush=True)
    m.export_PLY(str(out / f"nuage_epars_{k}.ply"))
print("done", time.time() - t)
