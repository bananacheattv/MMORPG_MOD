#!/usr/bin/env python3
"""Voix des personnages : modele libre Qwen3-TTS (licence Apache 2.0), en local, gratuit.

  voix.py generer [voix...]      joue les repliques du catalogue avec les voix de casting.json (reprend ou il s'est arrete ; --limite N, --prises N)
  voix.py index                  ecrit assets/mmorpg/voix/index.json et retire les fichiers orphelins

Catalogue : ./gradlew voiceCatalog. Texte dit different du texte affiche : dit.json. Installation :
  python3 -m venv ~/tts && ~/tts/bin/pip install torch torchaudio qwen-tts faster-whisper soundfile pyloudnorm
Modeles attendus dans $VOIX_MODELES (Qwen3-TTS-12Hz-1.7B-VoiceDesign, faster-whisper-small).
Chaque prise est relue par une reconnaissance vocale ; la plus fidele au texte est gardee, et rien n'est garde sous le seuil.
"""
import argparse, difflib, json, os, re, subprocess, sys, tempfile, time, unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
ASSETS = RACINE / "src/main/resources/assets/mmorpg"
SONS = ASSETS / "sounds/voix"
MODELES = Path(os.environ.get("VOIX_MODELES", str(Path.home() / "models" if (Path.home() / "models").is_dir() else "/home/user/models")))
SEUIL = 0.83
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
        note = difflib.SequenceMatcher(None, simple(texte).replace(" ", ""), simple(lu).replace(" ", "")).ratio()
        if dict(self.m.detect_language(a)[2]).get("fr", 0) < 0.75:    # prise dite en anglais ou avec un fort accent
            note *= 0.6
        return note, lu


def modele():
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count())
    return Qwen3TTSModel.from_pretrained(str(MODELES / "Qwen3-TTS-12Hz-1.7B-VoiceDesign"), device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")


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


def generer(ids, prises, limite, seulement):
    """Chaque replique est jouee directement depuis la description de la voix (pas de clonage : la lecture devenait plate)."""
    import torch
    tout = [(v, k, t) for (v, k), t in lignes().items() if v in ids and not (SONS / v / f"{k}.ogg").exists() and (not seulement or k in seulement)]
    tout.sort(key=lambda x: (ids.index(x[0]), len(x[2])))
    if limite:
        tout = tout[:limite]
    m, o = modele(), Oreille()
    t0, rates = time.time(), 0
    for i, (v, k, t) in enumerate(tout):
        best = (0, None, 0, "")
        for p in range(prises):
            torch.manual_seed(CASTING[v]["graine"] + p)        # meme graine par voix : le timbre reste le meme d'une replique a l'autre
            w, sr = m.generate_voice_design(text=t, language="French", instruct=CASTING[v]["voix"])
            n, lu = o.note(w[0], sr, t)
            if len(w[0]) / sr > 3 + len(t) / 7:                # le modele s'est emballe (silences, repetitions)
                n *= 0.6
            if n > best[0]:
                best = (n, w[0], sr, lu)
            if n >= 0.95:
                break
        n, son, sr, lu = best
        ok = n >= SEUIL
        print(f"{'ok ' if ok else 'RATE'} {n:.2f} {v}/{k} « {t[:60]} »" + ("" if ok else f" -> « {lu.strip()} »"), flush=True)
        if ok:
            ecrire(son, sr, SONS / v / f"{k}.ogg")
        else:
            rates += 1
        print(f"-- {i + 1}/{len(tout)} en {time.time() - t0:.0f}s", flush=True)
    print("rates :", rates)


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
    a.add_argument("action", choices=["generer", "index"])
    a.add_argument("voix", nargs="*")
    a.add_argument("--prises", type=int, default=3)
    a.add_argument("--limite", type=int, default=0)
    a.add_argument("--seulement", nargs="*")
    o = a.parse_args()
    utiles = {v for v, _ in lignes()}
    ids = o.voix or [v for v in CASTING if v in utiles]
    {"generer": lambda: generer(ids, o.prises, o.limite, o.seulement), "index": index}[o.action]()
