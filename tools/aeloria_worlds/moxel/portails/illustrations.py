"""Illustrations des fiches de donjon (836x470) rendues localement depuis le plan de chaque donjon : la plus grande salle, vue depuis son entree.
python3 illustrations.py [id ...]   -> src/main/resources/assets/mmorpg/textures/gui/illustrations/donjon_<id>.png"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageEnhance

H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, *[".."] * 4))
DJ = os.path.join(H, "../donjons"); OUT = os.path.join(ROOT, "src/main/resources/assets/mmorpg/textures/gui/illustrations")
TMP = tempfile.mkdtemp(prefix="illus_")
rgb = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
subprocess.run(["gcc", "-O2", "-o", f"{TMP}/rendu", f"{DJ}/rendu/rendu.c", "-lm", "-lpthread"], check=True)
ids = sys.argv[1:] or sorted(f[:-3] for f in os.listdir(f"{DJ}/styles") if f.endswith(".js"))
VIEW = json.load(open(os.path.join(H, "illustrations_vues.json"))) if os.path.exists(os.path.join(H, "illustrations_vues.json")) else {}
for d in ids:
    subprocess.run(["node", f"{DJ}/build.cjs", d, "--rendu", TMP], check=True, stdout=subprocess.DEVNULL)
    meta = json.load(open(f"{TMP}/{d}.meta.json"))
    rooms = [r for r in meta["rooms"] if r["k"] != "entree"] or meta["rooms"]
    r = max(rooms, key=lambda r: (r["b"][3] - r["b"][0]) * (r["b"][4] - r["b"][1]) * (r["b"][5] - r["b"][2]))
    x1, y1, z1, x2, y2, z2 = r["b"]
    v = VIEW.get(d) or [(x1 + x2) / 2 + .5, y1 + 1 + min(9, (y2 - y1) * .35), z1 + 2.5, 0, 12, 72]
    m = meta["mood"]
    mood = rgb(m.get("ambient", "#202028")) + rgb(m.get("tint", "#ffffff")) + rgb(m.get("fog", "#101018")) + [m.get("start", 20), m.get("end", 160)]
    mood[0:3] = [min(1, c * 1.8 + .06) for c in mood[0:3]]
    subprocess.run(["python3", f"{DJ}/rendu/bake.py", f"{TMP}/{d}.json", f"{TMP}/{d}.bin"], check=True, stdout=subprocess.DEVNULL)
    open(f"{TMP}/{d}.vues", "w").write(f"{d} " + " ".join(map(str, v)) + "\n")
    subprocess.run([f"{TMP}/rendu", f"{TMP}/{d}.bin", "836", "470", f"{TMP}/{d}.vues", TMP], check=True, env={**os.environ, "MOOD": " ".join(map(str, mood))})
    im = ImageEnhance.Brightness(Image.open(f"{TMP}/{d}.ppm")).enhance(1.15)
    im.save(f"{OUT}/donjon_{d}.png", optimize=True)
    print(d, r["n"], [round(c, 1) for c in v])
