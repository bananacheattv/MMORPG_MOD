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
