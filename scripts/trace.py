"""Trace a flat one-colour logo raster into an SVG path (outer shapes and holes).

usage: python3 trace.py SRC.png OUT.svg [--mask alpha|red] [--crop X0,Y0,X1,Y1]

The logos in logo/svg/ were made with:
  python3 scripts/trace.py source/chronos-logo-original.png logo/svg/chronos-wordmark-red.svg
  python3 scripts/trace.py source/chronos-logo-original.png logo/svg/chronos-mark-red.svg --crop 824,89,1341,620
then given a <title> and role="img". Needs opencv-python, numpy and Pillow.
"""
import argparse

import cv2
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--mask", default="alpha")
ap.add_argument("--upscale", type=int, default=4)
ap.add_argument("--eps", type=float, default=0.35)
ap.add_argument("--fill", default="#b12129")
ap.add_argument("--crop", default="")  # x0,y0,x1,y1 in source pixels
args = ap.parse_args()

im = np.array(Image.open(args.src).convert("RGBA")).astype(np.float32)
if args.crop:
    x0, y0, x1, y1 = map(int, args.crop.split(","))
    im = im[y0:y1, x0:x1]
if args.mask == "alpha":
    m = im[..., 3] / 255.0
else:  # red on a dark background: how red a pixel is
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    m = np.clip((r - (g + b) / 2 - 20) / 120.0, 0, 1)

# Upscale the soft mask smoothly before thresholding, so edges come out smooth.
u = args.upscale
big = cv2.resize(m, None, fx=u, fy=u, interpolation=cv2.INTER_CUBIC)
big = cv2.GaussianBlur(big, (0, 0), u * 0.6)
binary = (big > 0.5).astype(np.uint8) * 255

contours, _ = cv2.findContours(binary, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
ys, xs = np.where(binary > 0)
x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
pad = 0
w, h = (x1 - x0) / u, (y1 - y0) / u

parts = []
for c in contours:
    if cv2.contourArea(c) < (2 * u) ** 2:
        continue
    c = cv2.approxPolyDP(c, args.eps * u, True).reshape(-1, 2)
    pts = [f"{(x - x0) / u:.2f} {(y - y0) / u:.2f}" for x, y in c]
    parts.append("M" + " L".join(pts) + "Z")

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}">'
    f'<path fill="{args.fill}" fill-rule="evenodd" d="{" ".join(parts)}"/></svg>\n'
)
open(args.out, "w").write(svg)
print(args.out, f"{w:.0f}x{h:.0f}", len(parts), "shapes", len(svg), "bytes")
