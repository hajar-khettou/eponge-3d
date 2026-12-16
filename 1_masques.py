import cv2, numpy as np, pathlib
src = pathlib.Path("images"); dst = pathlib.Path("masks"); dst.mkdir(exist_ok=True)
for p in sorted(src.glob("*.JPG")):
    im = cv2.imread(str(p)); H, W = im.shape[:2]
    pe = cv2.resize(im, (2000, int(H * 2000 / W)), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(pe, cv2.COLOR_BGR2HSV_FULL).astype(float)
    h, s, v = hsv[..., 0] / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    m = ((h > 0.05) & (h < 0.19) & (s > 0.35) & (v > 0.3)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0).astype(np.uint8))
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] >= 1500: keep[lab == i] = 255
    keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    keep = cv2.resize(keep, (W, H), interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(str(dst / (p.name + ".png")), keep)
print("masques :", len(list(dst.glob('*.png'))))
