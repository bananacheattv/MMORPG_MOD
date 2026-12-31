#!/usr/bin/env python3
"""Voix des personnages : modele libre Qwen3-TTS (licence Apache 2.0), en local, gratuit.

  voix.py casting [voix...]      cree la voix de reference de chaque personnage (casting.json -> references/<voix>.flac)
  voix.py generer [voix...]      dit les repliques du catalogue (reprend ou il s'est arrete ; --limite N, --prises N)
  voix.py index                  ecrit assets/mmorpg/voix/index.json et retire les fichiers orphelins

Catalogue : ./gradlew voiceCatalog. Texte dit different du texte affiche : dit.json. Installation :
  python3 -m venv ~/tts && ~/tts/bin/pip install torch torchaudio qwen-tts faster-whisper soundfile pyloudnorm
Modeles attendus dans $VOIX_MODELES (Qwen3-TTS-12Hz-1.7B-VoiceDesign, Qwen3-TTS-12Hz-1.7B-Base, faster-whisper-small).
Chaque prise est relue par une reconnaissance vocale ; la plus fidele au texte est gardee, et rien n'est garde sous le seuil.
"""
import argparse, difflib, json, os, re, subprocess, sys, tempfile, time, unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
ASSETS = RACINE / "src/main/resources/assets/mmorpg"
SONS = ASSETS / "sounds/voix"
REFS = ICI / "references"
MODELES = Path(os.environ.get("VOIX_MODELES", str(Path.home() / "models" if (Path.home() / "models").is_dir() else "/home/user/models")))
SEUIL = 0.86
CASTING = json.loads((ICI / "casting.json").read_text("utf-8"))
QUI = {p: v for v, c in CASTING.items() for p in c["personnages"]}


def ffmpeg():
    import shutil
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def voix(qui):
    return QUI.get(qui) or QUI.get(qui.split(" ·")[0])


def lignes():
    """(voix, empreinte) -> texte dit."""
    dit = json.loads((ICI / "dit.json").read_text("utf-8"))
    out = {}
    for e in json.loads((ICI / "catalogue.json").read_text("utf-8")):
        v = voix(e["who"])
        if v:
            t = dit.get(e["text"], e["text"])
            out[(v, e["key"])] = re.sub(r"\s+—\s+", ". ", t).replace("« ", "").replace(" »", "")
    return out


def simple(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c)).replace("œ", "oe")
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


class Oreille:
    def __init__(self):
        from faster_whisper import WhisperModel
        self.m = WhisperModel(str(MODELES / "faster-whisper-small"), device="cpu", compute_type="int8", cpu_threads=4)

    def note(self, wav, sr, texte):
        import torch, torchaudio
        a = torchaudio.functional.resample(torch.tensor(wav, dtype=torch.float32), sr, 16000).numpy()
        segs, _ = self.m.transcribe(a, language="fr", beam_size=2, condition_on_previous_text=False)
        lu = " ".join(s.text for s in segs)
        return difflib.SequenceMatcher(None, simple(texte).replace(" ", ""), simple(lu).replace(" ", "")).ratio(), lu


def modele(nom, fin=False):
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count())
    return Qwen3TTSModel.from_pretrained(str(MODELES / nom), device_map="cpu", dtype=torch.float32 if fin else torch.bfloat16, attn_implementation="sdpa")


def casting(ids, prises):
    import numpy as np, soundfile as sf, torch
    m, o = modele("Qwen3-TTS-12Hz-1.7B-VoiceDesign", fin=True), Oreille()
    REFS.mkdir(exist_ok=True)
    for v in ids:
        c = CASTING[v]
        best = None
        for p in range(prises):
            torch.manual_seed(1000 + p)
            w, sr = m.generate_voice_design(text=c["essai"], language="French", instruct=c["voix"])
            n, lu = o.note(w[0], sr, c["essai"])
            print(f"{v} prise {p}: {n:.2f} {len(w[0]) / sr:.1f}s « {lu.strip()} »", flush=True)
            if best is None or n > best[0]:
                best = (n, w[0], sr)
        sf.write(REFS / f"{v}.flac", np.asarray(best[1]), best[2])


def ecrire(wav, sr, sortie):
    """Coupe les silences, egalise le niveau (-17 LUFS), encode en OGG mono."""
    import soundfile as sf
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        sf.write(f"{d}/a.wav", wav, sr)
        coupe = "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04"
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", f"{d}/a.wav", "-af",
                        f"highpass=f=60,{coupe},areverse,{coupe.replace('0.04', '0.12')},areverse,loudnorm=I=-17:TP=-1.5:LRA=11",
                        "-ac", "1", "-ar", "24000", "-c:a", "libvorbis", "-q:a", "5", str(sortie)], check=True)


def generer(ids, prises, limite, lot, seulement):
    import soundfile as sf, torch
    tout = [(v, k, t) for (v, k), t in lignes().items() if v in ids and not (SONS / v / f"{k}.ogg").exists() and (not seulement or k in seulement)]
    tout.sort(key=lambda x: (ids.index(x[0]), len(x[2])))
    if limite:
        tout = tout[:limite]
    m, o = modele("Qwen3-TTS-12Hz-1.7B-Base"), Oreille()
    invites = {}
    t0, rates = time.time(), []
    for i in range(0, len(tout), lot):
        groupe = [x for x in tout[i:i + lot] if x[0] == tout[i][0]]
        reste = [x for x in tout[i:i + lot] if x[0] != tout[i][0]]
        for bloc in (groupe, reste):
            while bloc:
                v = bloc[0][0]
                memes, bloc = [x for x in bloc if x[0] == v], [x for x in bloc if x[0] != v]
                if v not in invites:
                    a, sr = sf.read(REFS / f"{v}.flac")
                    invites[v] = m.create_voice_clone_prompt(ref_audio=(a, sr), ref_text=CASTING[v]["essai"])
                best = {}
                for p in range(prises):
                    a_faire = [x for x in memes if best.get(x[1], (0,))[0] < 0.96]
                    if not a_faire:
                        break
                    torch.manual_seed(7 + p)
                    w, sr = m.generate_voice_clone(text=[x[2] for x in a_faire], language=["French"] * len(a_faire), voice_clone_prompt=invites[v] * len(a_faire) if isinstance(invites[v], list) else invites[v])
                    for x, son in zip(a_faire, w):
                        n, lu = o.note(son, sr, x[2])
                        dur = len(son) / sr
                        if dur > 3 + len(x[2]) / 7:          # le modele s'est emballe (silences, repetitions)
                            n *= 0.6
                        if n > best.get(x[1], (0,))[0]:
                            best[x[1]] = (n, son, sr, lu)
                for x in memes:
                    n, son, sr, lu = best.get(x[1], (0, None, 0, ""))
                    ok = n >= SEUIL
                    print(f"{'ok ' if ok else 'RATE'} {n:.2f} {v}/{x[1]} « {x[2][:60]} »" + ("" if ok else f" -> « {lu.strip()} »"), flush=True)
                    if ok:
                        ecrire(son, sr, SONS / v / f"{x[1]}.ogg")
                    else:
                        rates.append(x)
        print(f"-- {min(i + lot, len(tout))}/{len(tout)} en {time.time() - t0:.0f}s", flush=True)
    print("rates :", len(rates))


def index():
    import soundfile as sf
    attendues = lignes()
    rep, vides = {}, 0
    for f in sorted(SONS.glob("*/*.ogg")):
        if (f.parent.name, f.stem) not in attendues:
            f.unlink()
            vides += 1
            continue
        rep[f"{f.parent.name}/{f.stem}"] = round(sf.info(str(f)).duration * 1000)
    (ASSETS / "voix").mkdir(exist_ok=True)
    (ASSETS / "voix/index.json").write_text(json.dumps({"personnages": QUI, "repliques": rep}, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"{len(rep)} / {len(attendues)} repliques doublees, {sum(rep.values()) / 60000:.1f} min, {vides} orphelines retirees")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("action", choices=["casting", "generer", "index"])
    a.add_argument("voix", nargs="*")
    a.add_argument("--prises", type=int, default=2)
    a.add_argument("--limite", type=int, default=0)
    a.add_argument("--lot", type=int, default=6)
    a.add_argument("--seulement", nargs="*")
    o = a.parse_args()
    utiles = {v for v, _ in lignes()}
    ids = o.voix or [v for v in CASTING if v in utiles and (o.action != "casting" or not (REFS / f"{v}.flac").exists())]
    {"casting": lambda: casting(ids, o.prises), "generer": lambda: generer(ids, o.prises, o.limite, o.lot, o.seulement), "index": index}[o.action]()
