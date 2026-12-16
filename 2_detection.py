import pycolmap, pathlib, time
out = pathlib.Path("work2"); out.mkdir(exist_ok=True)
db = out / "db.db"
if db.exists(): db.unlink()
t = time.time()
fo = pycolmap.FeatureExtractionOptions()
fo.max_image_size = 4000
fo.sift.max_num_features = 10000
fo.sift.peak_threshold = 0.004
ro = pycolmap.ImageReaderOptions()
ro.camera_model = "OPENCV"
ro.mask_path = "masks"
pycolmap.extract_features(db, "images", camera_mode=pycolmap.CameraMode.SINGLE,
                          reader_options=ro, extraction_options=fo)
print("features", time.time() - t, flush=True)
pycolmap.match_exhaustive(db)
print("matches", time.time() - t)
