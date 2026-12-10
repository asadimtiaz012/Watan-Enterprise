"""Remove plain studio backgrounds from the product photos (edge-seeded flood fill + GrabCut refine).
Usage: python3 tools/cutout.py  (run from repo root). Writes assets/cutouts/*.png"""
import cv2, numpy as np, sys
from scipy import ndimage as ndi

def cutout(src, dst, diff=2, thresh=None):
    img = cv2.imread(src)
    h, w = img.shape[:2]
    blur = cv2.GaussianBlur(img, (3, 3), 0)
    mask = np.zeros((h + 2, w + 2), np.uint8)
    seeds = [(x, 0) for x in range(0, w, 15)] + [(x, h - 1) for x in range(0, w, 15)] + \
            [(0, y) for y in range(0, h, 15)] + [(w - 1, y) for y in range(0, h, 15)]
    flags = 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8)
    for s in seeds:
        if mask[s[1] + 1, s[0] + 1] == 0:
            cv2.floodFill(blur, mask, s, 0, (diff,) * 3, (diff,) * 3, flags)
    bg = mask[1:-1, 1:-1] > 0
    if thresh is not None:  # white-on-white product: background = near-white region touching the border
        light = img.min(2) >= thresh
        lab, _ = ndi.label(light)
        border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        bg = np.isin(lab, border[border > 0])
    fg = ~bg
    fg = ndi.binary_opening(fg, iterations=2)
    lab, n = ndi.label(fg)
    sizes = ndi.sum(fg, lab, range(1, n + 1))
    fg = lab == (np.argmax(sizes) + 1)
    fg = ndi.binary_fill_holes(fg)
    # GrabCut refine around the boundary
    gc = np.full((h, w), cv2.GC_BGD, np.uint8)
    gc[ndi.binary_dilation(fg, iterations=6)] = cv2.GC_PR_BGD
    gc[fg] = cv2.GC_PR_FGD
    gc[ndi.binary_erosion(fg, iterations=6)] = cv2.GC_FGD
    bgm = np.zeros((1, 65), np.float64); fgm = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, gc, None, bgm, fgm, 3, cv2.GC_INIT_WITH_MASK)
    fg2 = (gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)
    fg2 = ndi.binary_fill_holes(fg2)
    lab, n = ndi.label(fg2)
    sizes = ndi.sum(fg2, lab, range(1, n + 1))
    fg2 = lab == (np.argmax(sizes) + 1)
    alpha = cv2.GaussianBlur(fg2.astype(np.float32), (3, 3), 0.8)
    alpha = (alpha * 255).astype(np.uint8)
    rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = alpha
    ys, xs = np.where(alpha > 0)
    rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(dst, rgba)
    print(dst, rgba.shape)

if __name__ == '__main__':
    import os
    os.makedirs('assets/cutouts', exist_ok=True)
    jobs = {'3-door-display-freezer': ('assets/original', {}),
            'chest-freezer': ('assets/clean', {'thresh': 246}),
            'display-freezer': ('assets/clean', {})}
    for name in sys.argv[1:] or jobs:
        d, kw = jobs[name]
        cutout(f'{d}/{name}.png', f'assets/cutouts/{name}.png', **kw)
