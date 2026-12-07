# Bande-annonce verticale (TikTok / Reels)

1. **Tournage** (client Xvfb + Mesa, comme tools/screens) : `NOCLICK=1 tools/video/tournage.sh tiktok x 1080 1920`
   - Les plans sont décrits dans `src/main/java/com/mmorpg/client/DevTikTok.java` (caméra libre, ralenti `/tick rate 2`,
     chaque image rendue placée à sa date exacte sur une grille de 30 i/s). Sortie : `run/tiktok/<plan>.mp4`.
   - Un seul plan : `EXTRA_JVM="-Dmmorpg.tiktok.only=boss,mage"`.
2. **Images** : `tools/video/extraire.sh run/tiktok` (→ `montage/frames/`, non versionné).
3. **Montage** (Playwright + FFmpeg, image par image, rendu identique à chaque export) :
   `node tools/video/montage/render.js tools/video/montage/timeline.json muet.mp4`
   - `timeline.json` : plans (`clip`, `in`, `speed`, `dur`, `zoom`, `shake`…, ou `ui` pour une capture d'interface en carte 3D),
     sous-titres (`*mot*` doré, `_mot_` violet, `chip` = pastille), fin avec logo (`outro`).
4. **Son** : `python3 tools/video/mixage.py muet.mp4 final.mp4` (thème d'Aeloria à partir de 40 s, pic calé sur le boss, bruitages du mod).
5. **Miniature** : `node tools/video/montage/thumb.js miniature.png 0.6`.

## 10 shorts avec voix IA (`shorts/`)
- Voix : edge-tts (voix Microsoft `fr-FR-HenriNeural`, +6 %), un `.mp3` + `.vtt` au mot par short, dans `tools/video/voix/` (textes : project-files `tiktok/shorts/voix.json`).
- `python3 shorts/build.py` → `shorts/tl/NN.json` (sous-titres calés mot à mot sur le `.vtt`, coupes, bruitages), puis `shorts/render_all.sh`.
- Son : `mixage_voix.py` (musique baissée sous la voix par sidechain, -14 LUFS). Miniatures : `cd montage && node thumbs.js ../shorts/miniatures.json`.

## Grande bande-annonce 84 s (`bande_annonce/`)
- Musique : `python3 musique_grande_bande_annonce.py musique_84s.wav` (120 bpm, coupes sur les temps : 14 / 26 / 38 / 52 / 64 / 75 s).
- 16:9 : tourner en `tournage.sh tiktok x 1920 1080` avec `EXTRA_JVM="-Dmmorpg.tiktok.w=1920 -Dmmorpg.tiktok.h=1080 -Dmmorpg.tiktok.rate=1"`,
  copier les plans en `w_<plan>.mp4` puis `extraire.sh` ; `bande_annonce/render.sh h` (ou `v` pour la verticale).
- `-Dmmorpg.tiktok.rate=1` : ralenti plus fort, évite les images dupliquées sur les plans lourds.
