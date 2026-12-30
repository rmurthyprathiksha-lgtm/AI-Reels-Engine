// Fast local renderer: native Chrome, graphics chip, several workers.   node render.mjs ID [workers=3]  -> out/ID/video.mp4 + cover.jpg
// Fails if any text leaves the safe area or overlaps. Sound is added by make.py.
import fs from 'node:fs'; import path from 'node:path'; import { spawn, spawnSync } from 'node:child_process'; import { serve, open } from './browser.mjs';
const [, , id, w = '3'] = process.argv, O = `out/${id}`, FPS = 30, N = +w, t0 = Date.now(), dur = +fs.readFileSync(`${O}/index.html`, 'utf8').match(/data-duration="([\d.]+)"/)[1], total = Math.round(dur * FPS), tmp = path.resolve(`work/seg-${id}`), bad = new Set(); fs.mkdirSync(tmp, { recursive: true });
const srv = await serve(O);
async function worker(i) {
  const a = Math.round(total * i / N), b = Math.round(total * (i + 1) / N), seg = path.join(tmp, `seg${i}.mp4`), { b: br, p, errs } = await open(srv.url);
  try {
    if (!i) { await p.addStyleTag({ content: '.nocap #cap{display:none!important}' }); const c = await p.evaluate(() => { const [, a, b] = window.__shots[0]; document.body.classList.add('nocap'); window.__draw(a + (b - a) * .75); return window.__gpu; }); console.log('gpu:', c); await p.screenshot({ path: `${O}/cover.jpg`, type: 'jpeg', quality: 94 }); await p.evaluate(() => document.body.classList.remove('nocap')); }
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '20M', '-bufsize', '30M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', seg], { stdio: ['pipe', 'inherit', 'inherit'] }), done = new Promise((ok, no) => ff.on('close', c => c ? no(new Error('ffmpeg ' + c)) : ok()));
    for (let f = a; f < b; f++) { const q = await p.evaluate((t, chk) => { window.__draw(t); return chk ? window.__layout(t) : []; }, f / FPS, f % 6 === 0); q.forEach(x => bad.add(x)); const buf = await p.screenshot({ type: 'jpeg', quality: 96, optimizeForSpeed: true }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); await done; if (errs.length) throw new Error(errs[0]); return seg;
  } finally { await br.close(); }
}
try {
  const segs = await Promise.all(Array.from({ length: N }, (_, i) => worker(i))); fs.writeFileSync(`${tmp}/list.txt`, segs.map(s => `file '${s.replace(/\\/g, '/')}'`).join('\n'));
  if (spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${tmp}/list.txt`, '-c', 'copy', `${O}/video.mp4`], { stdio: 'inherit' }).status) throw new Error('join failed');
  fs.writeFileSync(`${O}/layout.json`, JSON.stringify({ problems: [...bad] })); console.log(`rendered ${total} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`); if (bad.size) { console.log('LAYOUT PROBLEMS\n  ' + [...bad].join('\n  ')); process.exitCode = 4; }
} finally { srv.close(); }
