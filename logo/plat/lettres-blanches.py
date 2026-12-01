"""Logo plat (fond blanc, lettres noires, gouttes bleu clair) : lettres en blanc, fond transparent.
Chaque pixel est un mélange de trois encres : blanc du fond, noir des lettres, bleu des gouttes.
On retrouve la part de chacune, puis le noir devient blanc et le fond devient transparent.
Usage : python3 lettres-blanches.py <source> <sortie.png>
"""
import sys
import numpy as np
from PIL import Image

x = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float64)
W = np.array([255.0, 255, 255]); K = np.zeros(3); C = np.array([187.0, 236, 252])  # bleu relevé sur l'image
# x = W + b(K - W) + c(C - W) : moindres carrés sur b (noir) et c (bleu)
A = np.stack([K - W, C - W], axis=1)
sol = (x - W).reshape(-1, 3) @ np.linalg.pinv(A).T
b, c = np.clip(sol[:, 0], 0, 1), np.clip(sol[:, 1], 0, 1)
s = b + c
over = s > 1
b[over] /= s[over]; c[over] /= s[over]
a = np.clip(b + c, 0, 1)
rgb = (b[:, None] * W + c[:, None] * C) / np.maximum(a, 1e-6)[:, None]
h, w = x.shape[:2]
out = np.dstack([rgb.reshape(h, w, 3), a.reshape(h, w) * 255])
out[a.reshape(h, w) < 0.03] = 0  # bruit du JPEG dans le fond
ys, xs = np.nonzero(out[..., 3] > 8)
m = 16
img = Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').crop((max(xs.min() - m, 0), max(ys.min() - m, 0), min(xs.max() + m + 1, w), min(ys.max() + m + 1, h)))
img.save(sys.argv[2], optimize=True)
print(img.size)
