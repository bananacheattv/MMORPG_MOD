"""PNJ « héros » : volumes effilés (anneaux empilés) et textures peintes à la main dans le repère 3D."""
import json, math, uuid
import numpy as np
from PIL import Image

D, SIZE = 2, 512           # texels par unité (pixel art : le double d'un skin), côté de l'atlas

def uid(*s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "aeloria/" + "/".join(map(str, s))))

def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)

def noise(p, scale=1.0, seed=0):
    """Bruit de valeur lisse en 3D, dans [-1, 1]."""
    q = p * scale
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)
    def h(o):
        v = i + o
        return np.modf(np.abs(np.sin(v @ np.array([127.1, 311.7, 74.7]) + seed) * 43758.5453))[0]
    out = 0
    for o in np.ndindex(2, 2, 2):
        w = np.prod(np.where(np.array(o), f, 1 - f), axis=-1)
        out = out + w * h(np.array(o))
    return out * 2 - 1

class Model:
    def __init__(self, name):
        self.name = name
        self.atlas = np.zeros((SIZE, SIZE, 3))
        self.alpha = np.zeros((SIZE, SIZE))
        self.x = self.y = self.row = 0
        self.bones = {}
        self.tris = []          # (sommets 3D, uv) pour l'aperçu
        self.n = 0
        self.bone("root", (0, 0, 0), None)
        self.bone("body", (0, 16, 0), "root")

    def bone(self, name, origin, parent="body"):
        g = dict(uuid=uid(self.name, name), name=name, origin=list(origin), rotation=[0, 0, 0], children=[])
        self.bones[name] = g
        if parent:
            self.bones[parent]["children"].append(g)

    def alloc(self, w, h):
        if self.x + w + 2 > SIZE:
            self.x, self.y, self.row = 0, self.y + self.row + 2, 0
        if self.y + h + 2 > SIZE:
            raise ValueError("atlas plein")
        u, v = self.x + 1, self.y + 1
        self.x += w + 2
        self.row = max(self.row, h)
        return u, v

    def patch(self, a, b, c, d, paint):
        """Quadrilatère a,b,c,d (sens direct vu de dehors) : réserve sa zone, la peint, renvoie les uv."""
        a, b, c, d = map(lambda p: np.array(p, float), (a, b, c, d))
        w = max(2, int(math.ceil(max(np.linalg.norm(d - a), np.linalg.norm(c - b)) * D)))
        h = max(2, int(math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - d)) * D)))
        u, v = self.alloc(w, h)
        # a = bas gauche, b = haut gauche, c = haut droit, d = bas droit
        s = np.clip((np.arange(-1, w + 1) + .5) / w, 0, 1)
        t = np.clip((np.arange(-1, h + 1) + .5) / h, 0, 1)
        s, t = np.meshgrid(s, t)
        s, t = s[..., None], t[..., None]
        pts = (b * (1 - s) + c * s) * (1 - t) + (a * (1 - s) + d * s) * t
        normal = np.cross(b - a, c - a)
        if np.linalg.norm(normal) < 1e-8:
            normal = np.cross(c - a, d - a)
        normal = normal / (np.linalg.norm(normal) or 1)
        col = np.clip(paint(pts, normal), 0, 255)
        self.atlas[v - 1:v + h + 1, u - 1:u + w + 1] = col
        self.alpha[v - 1:v + h + 1, u - 1:u + w + 1] = 255
        return [(u, v + h), (u, v), (u + w, v), (u + w, v + h)]

    def mesh(self, bone, quads, paint, label):
        verts, faces = {}, {}
        for i, q in enumerate(quads):
            uv = self.patch(*q, paint)
            keys = []
            for j, p in enumerate(q):
                k = f"v{i}_{j}"
                verts[k] = [round(float(x), 4) for x in p]
                keys.append(k)
            faces[f"f{i}"] = dict(vertices=keys, uv={k: list(uv[j]) for j, k in enumerate(keys)}, texture=0)
            for t in ((0, 1, 2), (0, 2, 3)):
                self.tris.append(([q[j] for j in t], [uv[j] for j in t]))
        self.n += 1
        self.bones[bone]["children"].append(dict(uuid=uid(self.name, "mesh", self.n), name=f"{label}_{self.n}", type="mesh",
                                                  origin=[0, 0, 0], vertices=verts, faces=faces))

    def loft(self, bone, rings, paint, sides=12, label="loft", cap_top=True, cap_bot=True, arc=(0, 360), power=.8):
        """rings : (y, demi-largeur, demi-profondeur[, cx, cz]) de bas en haut. power < 1 = section plus carrée."""
        def pt(r, ang):
            y, rx, rz = r[:3]
            cx, cz = (r[3], r[4]) if len(r) > 3 else (0, 0)
            s, c = math.sin(ang), math.cos(ang)
            return (cx + rx * math.copysign(abs(s) ** power, s), y, cz - rz * math.copysign(abs(c) ** power, c))
        a0, a1 = map(math.radians, arc)
        angs = [a0 + (a1 - a0) * i / sides for i in range(sides + 1)]
        quads = []
        for lo, hi in zip(rings, rings[1:]):
            for p, q in zip(angs, angs[1:]):
                quads.append((pt(lo, p), pt(hi, p), pt(hi, q), pt(lo, q)))
        for r, top in ((rings[-1], True), (rings[0], False)):
            if (top and not cap_top) or (not top and not cap_bot):
                continue
            mid = (r[3] if len(r) > 3 else 0, r[0], r[4] if len(r) > 3 else 0)
            for i in range(0, sides, 2):
                p, q, s = pt(r, angs[i]), pt(r, angs[i + 1]), pt(r, angs[min(i + 2, sides)])
                quads.append((mid, s, q, p) if top else (mid, p, q, s))
        self.mesh(bone, quads, paint, label)

    def box(self, bone, c, size, paint, label="box", taper=1.0):
        x, y, z = c
        w, h, d = (s / 2 for s in size)
        def v(i, j, k):
            f = taper if j > 0 else 1
            return (x + i * w * f, y + j * h, z + k * d * f)
        quads = [
            (v(-1, -1, -1), v(-1, 1, -1), v(1, 1, -1), v(1, -1, -1)),
            (v(1, -1, 1), v(1, 1, 1), v(-1, 1, 1), v(-1, -1, 1)),
            (v(-1, -1, 1), v(-1, 1, 1), v(-1, 1, -1), v(-1, -1, -1)),
            (v(1, -1, -1), v(1, 1, -1), v(1, 1, 1), v(1, -1, 1)),
            (v(-1, 1, -1), v(-1, 1, 1), v(1, 1, 1), v(1, 1, -1)),
            (v(-1, -1, 1), v(-1, -1, -1), v(1, -1, -1), v(1, -1, 1))]
        self.mesh(bone, quads, paint, label)

    def save(self, json_path, png_path, texture_id):
        rgba = np.dstack([self.atlas, self.alpha]).astype(np.uint8)
        Image.fromarray(rgba, "RGBA").save(png_path, optimize=True)
        B = lambda n: self.bones[n]["uuid"]
        def track(bone, ch, keys):
            return f"{B(bone)}|{ch}|" + ";".join(",".join(map(str, k)) + ",c" for k in keys)
        def anim(name, length, loop, tracks):
            return dict(name=name, length=length, loop=loop, tracks="\n".join(track(*t) for t in tracks))
        walk = [(n, "r", [(0, 16 * s, 0, 0), (.45, -16 * s, 0, 0), (.9, 16 * s, 0, 0)])
                for n, s in (("leg_-1", -1), ("leg_1", 1), ("arm_-1", 1), ("arm_1", -1))]
        animations = [
            anim("idle", 3, True, [("head", "r", [(0, 0, -5, 0), (1.5, 2, 4, 0), (3, 0, -5, 0)]),
                                   ("body", "p", [(0, 0, 0, 0), (1.5, 0, .14, 0), (3, 0, 0, 0)]),
                                   ("arm_-1", "r", [(0, -2, 0, 1), (1.5, -5, 0, 2), (3, -2, 0, 1)]),
                                   ("arm_1", "r", [(0, 0, 0, -1), (1.5, -3, 0, -3), (3, 0, 0, -1)])]),
            anim("walk", .9, True, walk),
            anim("attack", 1, False, [("body", "r", [(0, 0, 0, 0), (.48, 9, 0, 0), (1, 0, 0, 0)])]),
            anim("cast", 2.4, False, [("body", "p", [(0, 0, 0, 0), (.7, 0, 3, 0), (2.4, 0, 0, 0)])]),
            anim("death", 1, False, [("root", "r", [(0, 0, 0, 0), (1, 0, 0, 75)])])]
        data = dict(resolution=dict(width=SIZE, height=SIZE), texture=texture_id, parts=[self.bones["root"]],
                    animations=animations, author="Aeloria", revision=4, description="Héros fantasy, textures peintes.")
        with open(json_path, "w") as f:
            json.dump(data, f, separators=(",", ":"))

def preview(model, yaw, W=420, H=640, scale=17.5):
    """Aperçu logiciel orthographique (éclairage proche de celui des entités)."""
    tex = np.dstack([model.atlas, model.alpha])
    img = np.zeros((H, W, 3)) + rgb("2a2340")
    zb = np.full((H, W), 1e9)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for verts, uv in model.tris:
        p = np.array(verts, float) @ R.T
        nrm = np.cross(p[1] - p[0], p[2] - p[0])
        ln = np.linalg.norm(nrm)
        if ln < 1e-8 or nrm[2] >= 0:
            continue
        light = .68 + .32 * max(0, (nrm / ln) @ np.array([.3, .6, -.74]))
        sx = W / 2 - p[:, 0] * scale          # +x du modèle à gauche quand on le regarde de face
        sy = H - 24 - p[:, 1] * scale
        x0, x1 = max(0, int(sx.min())), min(W - 1, int(sx.max()) + 1)
        y0, y1 = max(0, int(sy.min())), min(H - 1, int(sy.max()) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        den = (sy[1] - sy[2]) * (sx[0] - sx[2]) + (sx[2] - sx[1]) * (sy[0] - sy[2])
        if abs(den) < 1e-9:
            continue
        l0 = ((sy[1] - sy[2]) * (X - sx[2]) + (sx[2] - sx[1]) * (Y - sy[2])) / den
        l1 = ((sy[2] - sy[0]) * (X - sx[2]) + (sx[0] - sx[2]) * (Y - sy[2])) / den
        l = np.stack([l0, l1, 1 - l0 - l1], -1)
        inside = (l >= -1e-4).all(-1)
        z = l @ p[:, 2]
        t = l @ np.array(uv, float)
        col = tex[np.clip(t[..., 1].astype(int), 0, SIZE - 1), np.clip(t[..., 0].astype(int), 0, SIZE - 1)]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        m = inside & (z < sub) & (col[..., 3] > 0)
        sub[m] = z[m]
        img[y0:y1 + 1, x0:x1 + 1][m] = col[..., :3][m] * light
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
