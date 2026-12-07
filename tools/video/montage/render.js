// node render.js timeline.json out.mp4 [music.ogg] [startFrame endFrame]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
(async () => {
  const [tlPath, out, music] = process.argv.slice(2);
  const tl = JSON.parse(fs.readFileSync(tlPath, 'utf8'));
  for (const s of tl.segments) if (s.clip) s.frames = fs.readdirSync(path.join(__dirname, 'frames', s.clip)).length;
  const total = Math.round(tl.segments.reduce((a, s) => a + s.dur, 0) * 30);
  const from = +(process.argv[5] || 0), to = +(process.argv[6] || total);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: tl.w || 1080, height: tl.h || 1920 } });
  await page.goto('file://' + path.resolve(__dirname, 'index.html'));
  await page.evaluate(tl => window.setTimeline(tl), tl);
  await page.evaluate(() => document.fonts.ready);
  const args = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-i', 'pipe:0'];
  if (music) args.push('-ss', String(tl.musicStart || 0), '-i', music, '-map', '0:v', '-map', '1:a', '-af', `afade=t=in:d=0.3,afade=t=out:st=${(to - from) / 30 - 1.2}:d=1.2`, '-c:a', 'aac', '-b:a', '192k', '-shortest');
  args.push('-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out);
  const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let n = from; n < to; n++) {
    await page.evaluate(n => window.renderFrame(n), n);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (n % 60 === 0) process.stdout.write(`${n}/${to}\n`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
})();
