"""Conceal third-party brand names/logos/stickers on the product photos by inpainting
from the surrounding cabinet surface. Physical product shape is untouched.
Run from repo root: python3 tools/remove_brand_marks.py  -> assets/clean/*.png"""
import cv2, numpy as np, os
os.makedirs('assets/clean', exist_ok=True)

def clean(name, boxes, color_boxes=()):
    img = cv2.imread(f'assets/original/{name}.png')
    m = np.zeros(img.shape[:2], np.uint8)
    for x0, y0, x1, y1 in boxes:
        m[y0:y1, x0:x1] = 255
    for x0, y0, x1, y1 in color_boxes:  # only reddish pixels (printed label inside glass)
        roi = img[y0:y1, x0:x1].astype(int)
        red = (roi[:, :, 2] - roi[:, :, 1] > 35)
        dark = roi.min(2) < 150
        sub = ((red | dark) * 255).astype(np.uint8)
        m[y0:y1, x0:x1] |= cv2.dilate(sub, np.ones((5, 5), np.uint8), iterations=2)
    out = cv2.inpaint(img, m, 9, cv2.INPAINT_TELEA)
    # smooth the filled area slightly so it matches the soft cabinet surface
    blur = cv2.GaussianBlur(out, (0, 0), 3)
    mm = cv2.GaussianBlur(m, (0, 0), 2)[:, :, None] / 255.0
    out = (out * (1 - mm) + blur * mm).astype(np.uint8)
    cv2.imwrite(f'assets/clean/{name}.png', out)

clean('chest-freezer', [(1356, 352, 1422, 382),   # manufacturer logo
                        (1325, 390, 1413, 473)])  # manufacturer warranty sticker
clean('display-freezer', [(166, 472, 353, 507),   # manufacturer logo
                          (1150, 451, 1389, 586)],  # manufacturer promo sticker
      color_boxes=[(700, 232, 842, 254),            # printed brand strip inside cabinet
                   (1360, 451, 1390, 510)])         # sticker edge remnant
print('done')
