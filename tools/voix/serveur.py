#!/usr/bin/env python3
"""Programme de voix du serveur Minecraft : fabrique la voix des textes ecrits en jeu (memes voix que tools/voix/voix.py).

Lancer voix_serveur.bat (Windows) ou voix_serveur.sh (Linux) : tout s'installe au premier lancement, puis il suffit de le laisser ouvert.
Le mod l'appelle sur http://127.0.0.1:8765 (config/mmorpg/general.json : voiceServer, voiceKey).

  GET  /etat                              etat du programme
  POST /voix {"voix","texte","graine"}    renvoie un fichier OGG (422 : aucune prise assez fidele au texte)
"""
import argparse, hmac, json, os, re, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import voix as V

DEPOTS = {"0.6B": "Qwen/Qwen3-TTS-12Hz-0.6B-Base", "1.7B": "Qwen/Qwen3-TTS-12Hz-1.7B-Base"}
OREILLE = "Systran/faster-whisper-small"
MORCEAU, PAUSE = 220, 0.28          # caracteres par morceau, silence entre deux morceaux (s)
TEXTE_MAX = 4000


def telecharger(depot):
    dossier = V.MODELES / depot.split("/")[1]
    if not (dossier / ".complet").exists():
        from huggingface_hub import snapshot_download
        print(f"Telechargement de {depot} (une seule fois)...", flush=True)
        snapshot_download(depot, local_dir=str(dossier))
        (dossier / ".complet").touch()
    return dossier.name


def morceaux(texte):
    """Phrases regroupees par morceaux courts : le modele reste stable sur les longs textes."""
    texte = re.sub(r"§.", "", texte).replace("’", "'").replace("« ", "").replace(" »", "").replace("«", "").replace("»", "")
    out = []
    for paragraphe in re.split(r"\n+", texte):
        paragraphe = re.sub(r"\s+—\s+", ". ", re.sub(r"\s+", " ", paragraphe)).strip()
        ligne = ""
        for phrase in re.split(r"(?<=[.!?…])\s+", paragraphe):
            while len(phrase) > MORCEAU * 1.5:                     # phrase sans fin : coupe a une virgule ou a un espace
                c = max(phrase.rfind(", ", 40, MORCEAU), phrase.rfind("; ", 40, MORCEAU))
                c = c + 1 if c > 0 else max(phrase.rfind(" ", 40, MORCEAU), 40)
                phrase, avant = phrase[c:].strip(), phrase[:c].strip()
                if ligne:
                    out.append(ligne)
                    ligne = ""
                out.append(avant)
            if ligne and len(ligne) + len(phrase) > MORCEAU:
                out.append(ligne)
                ligne = ""
            ligne = (ligne + " " + phrase).strip()
        if ligne:
            out.append(ligne)
    return [m for m in out if V.simple(m)]


class Studio:
    def __init__(self, taille, prises):
        nom = telecharger(DEPOTS[taille])
        telecharger(OREILLE)
        print("Chargement des modeles...", flush=True)
        self.m, self.o, self.prises, self.invites, self.verrou = V.modele(nom), V.Oreille(), prises, {}, threading.Lock()

    def invite(self, v):
        if v not in self.invites:
            import soundfile as sf
            a, sr = sf.read(V.REFS / f"{v}.flac")
            self.invites[v] = self.m.create_voice_clone_prompt(ref_audio=(a, sr), ref_text=V.CASTING[v]["essai"])
        return self.invites[v]

    def dire(self, v, texte, graine):
        """Octets OGG, ou None si une partie du texte n'est jamais dite correctement."""
        import numpy as np, torch
        with self.verrou:
            t0, sons, sr = time.time(), [], 24000
            for m in morceaux(texte):
                best = (0, None)
                for p in range(self.prises):
                    torch.manual_seed(7 + p + 100 * graine)
                    w, sr = self.m.generate_voice_clone(text=[m], language=["French"], voice_clone_prompt=self.invite(v))
                    n, lu = self.o.note(w[0], sr, m)
                    if len(w[0]) / sr > 3 + len(m) / 7:            # le modele s'est emballe
                        n *= 0.6
                    if n > best[0]:
                        best = (n, w[0])
                    if n >= 0.93:
                        break
                if best[0] < V.SEUIL:
                    print(f"RATE {best[0]:.2f} {v} « {m} »", flush=True)
                    return None
                sons += [np.asarray(best[1], dtype="float32"), np.zeros(int(PAUSE * sr), dtype="float32")]
            if not sons:
                return None
            son = np.concatenate(sons[:-1])
            with tempfile.TemporaryDirectory() as d:
                V.ecrire(son, sr, Path(d) / "s.ogg")
                data = (Path(d) / "s.ogg").read_bytes()
            print(f"ok {v} {len(son) / sr:.1f}s de voix en {time.time() - t0:.0f}s « {texte[:60]!r} »", flush=True)
            return data


def servir(studio, cle):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def rendre(self, code, corps, type_="application/json"):
            corps = corps if isinstance(corps, bytes) else json.dumps(corps, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", type_)
            self.send_header("Content-Length", str(len(corps)))
            self.end_headers()
            self.wfile.write(corps)

        def permis(self):
            if not cle or hmac.compare_digest(self.headers.get("X-Cle", "").encode(), cle.encode()):
                return True
            self.rendre(403, {"erreur": "cle refusee"})
            return False

        def do_GET(self):
            if self.permis():
                self.rendre(200, {"pret": True, "voix": sorted(V.CASTING)}) if self.path == "/etat" else self.rendre(404, {})

        def do_POST(self):
            if not self.permis():
                return
            try:
                n = int(self.headers.get("Content-Length", 0))
                if self.path != "/voix" or not 0 < n <= 40000:
                    return self.rendre(404, {})
                r = json.loads(self.rfile.read(n))
                v, texte = r["voix"], str(r["texte"])
                if v not in V.CASTING or len(texte) > TEXTE_MAX:
                    return self.rendre(400, {"erreur": "voix inconnue ou texte trop long"})
                data = studio.dire(v, texte, int(r.get("graine", 0)))
                self.rendre(200, data, "audio/ogg") if data else self.rendre(422, {"erreur": "texte illisible a voix haute"})
            except (ValueError, KeyError, TypeError) as e:
                self.rendre(400, {"erreur": str(e)})
            except ConnectionError:
                pass
            except Exception as e:
                print("ERREUR", repr(e), flush=True)
                self.rendre(500, {"erreur": "voir la fenetre du programme de voix"})
    return H


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--adresse", default="127.0.0.1")
    a.add_argument("--port", type=int, default=8765)
    a.add_argument("--cle", default=os.environ.get("VOIX_CLE", ""), help="obligatoire si --adresse n'est pas 127.0.0.1")
    a.add_argument("--modele", choices=list(DEPOTS), default="1.7B")
    a.add_argument("--prises", type=int, default=3)
    o = a.parse_args()
    if o.adresse not in ("127.0.0.1", "localhost") and not o.cle:
        sys.exit("Une cle (--cle) est obligatoire quand le programme est ouvert au reseau.")
    V.MODELES.mkdir(parents=True, exist_ok=True)
    s = ThreadingHTTPServer((o.adresse, o.port), servir(Studio(o.modele, o.prises), o.cle))
    print(f"PRET : voix sur http://{o.adresse}:{o.port} (laisser cette fenetre ouverte)", flush=True)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass
