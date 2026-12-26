#!/usr/bin/env python3
"""Planches et video des animations du joueur a partir des captures de la vitrine « animations ».

Usage : python3 -I tools/screens/anim_sheets.py <dossier des captures> <dossier de sortie> [images par planche]
Captures attendues : showcase_anim_SSS_libelle_TT.png (une par tick). Sortie : une planche par segment
(planche_SSS_libelle.jpg), une planche d'ensemble par groupe, et animations.mp4 (20 images/s, libelle incruste).
"""
import os
import re
import subprocess
import sys
from collections import OrderedDict

from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
per = int(sys.argv[3]) if len(sys.argv) > 3 else 6
os.makedirs(out, exist_ok=True)
pat = re.compile(r"showcase_anim_(\d{3})_(.+)_(\d{2})\.png$")
segs = OrderedDict()
for name in sorted(os.listdir(src)):
    m = pat.match(name)
    if m:
        segs.setdefault((m.group(1), m.group(2)), []).append((int(m.group(3)), os.path.join(src, name)))
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except OSError:
    font = small = ImageFont.load_default()


def crop(im):
    w, h = im.size
    top = int(h * 0.2)  # le titre de zone occupe le haut de l'ecran
    cw = int((h - top) * 0.95)
    return im.crop(((w - cw) // 2, top, (w + cw) // 2, h))


thumb_h = 300
for (idx, label), frames in segs.items():
    frames.sort()
    n = min(per, len(frames))
    picks = [frames[round(i * (len(frames) - 1) / max(1, n - 1))] for i in range(n)]
    thumbs = []
    for t, path in picks:
        im = crop(Image.open(path).convert("RGB"))
        im = im.resize((int(im.width * thumb_h / im.height), thumb_h))
        d = ImageDraw.Draw(im)
        d.text((8, 6), f"t={t}", fill=(255, 255, 255), font=small, stroke_width=2, stroke_fill=(0, 0, 0))
        thumbs.append(im)
    sheet = Image.new("RGB", (sum(t.width for t in thumbs), thumb_h + 34), (24, 22, 30))
    x = 0
    for t in thumbs:
        sheet.paste(t, (x, 34))
        x += t.width
    ImageDraw.Draw(sheet).text((10, 5), label.replace("_", " "), fill=(240, 210, 120), font=font)
    sheet.save(os.path.join(out, f"planche_{idx}_{label}.jpg"), quality=88)

# video : toutes les captures, libelle en haut a gauche
tmp = os.path.join(out, "_frames")
os.makedirs(tmp, exist_ok=True)
k = 0
for (idx, label), frames in segs.items():
    for t, path in sorted(frames):
        im = Image.open(path).convert("RGB")
        w, h = im.size
        im = im.crop((int(w * 0.12), int(h * 0.2), int(w * 0.88), h))
        im = im.resize((im.width - im.width % 2, im.height - im.height % 2))
        d = ImageDraw.Draw(im)
        d.text((14, 10), label.replace("_", " "), fill=(255, 230, 150), font=font, stroke_width=3, stroke_fill=(0, 0, 0))
        im.save(os.path.join(tmp, f"f{k:05d}.jpg"), quality=90)
        k += 1
if k:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", os.path.join(tmp, "f%05d.jpg"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", os.path.join(out, "animations.mp4")], check=True)
for f in os.listdir(tmp):
    os.remove(os.path.join(tmp, f))
os.rmdir(tmp)
print(f"{len(segs)} segments, {k} images")
