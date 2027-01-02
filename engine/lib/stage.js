// Plays a film.json: shots, word by word captions, labels, camera, bloom. Every frame is a pure function of time.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import * as K from './kit.js';
import { SHOTS } from './shots.js';
import { SHOW, LOOK } from './show.js';

const { seg, out, lerp } = K, W = 1080, H = 1920;
export const THEMES = { night: 0x070a14, ember: 0x140a08, deep: 0x04120f, violet: 0x0e0819, steel: 0x0b0f14, ...Object.fromEntries(Object.entries(LOOK).map(([k, v]) => [k, v[1]])) };

export function run(T, film, custom = {}) {
  const lib = { ...SHOTS, ...SHOW, ...custom }, DUR = T.duration + .5, n = T.beats.length, START = i => i ? T.beats[i].start - .08 : 0;
  // "word" finds the first word that matches inside the shot's own lines. A miss is an error, so a typo can never ship.
  const when = (s, p) => { if (typeof p === 'number') return START(s.from) + p; const [, b, q] = /^(?:(\d+):)?(.*)$/.exec(p), re = new RegExp(q, 'i'), w = T.words.find(w => w.beat >= s.from && w.beat <= s.to && (b === undefined || w.beat === +b) && re.test(w.w)); if (!w) throw new Error(`shot ${s.type} (lines ${s.from} to ${s.to}): no word matches "${p}"`); return w.start; };
  let next = 0; film.shots.forEach(s => { s.to ??= s.from; if (s.from !== next) throw new Error(`shots must cover every line in order: expected line ${next}, got ${s.from}`); next = s.to + 1; if (!lib[s.type]) throw new Error('unknown shot type ' + s.type); }); if (next !== n) throw new Error(`shots stop at line ${next - 1}, script has ${n} lines`);

  const labels = [], addLabel = (o, a, b) => { const e = document.createElement('div'); e.className = `label ${o.style || 'tag'} ${o.color || 'ice'}`; e.innerHTML = o.text; e.style.left = (o.x ?? 90) + 'px'; e.style.top = (o.y ?? ({ title: 270, follow: 455, small: 478 }[o.style] || 1330)) + 'px'; document.getElementById('labels').append(e); labels.push({ e, a, b, hold: a <= 0 }); };
  const build = () => film.shots.map(s => {
    const g = K.group(); g.visible = false; const a = START(s.from), b = s.to + 1 < n ? START(s.to + 1) : DUR, on = [].concat(s.on || []).map(p => when(s, p)), empty = ['calendar', 'words', 'chat', 'bars'].includes(s.type) && on.length && on[0] - a > .9; if (empty) throw new Error(`shot ${s.type} on line ${s.from} would be empty for ${(on[0] - a).toFixed(1)} s: use an earlier word or a number like 0.15 in "on"`); const made = lib[s.type](g, { ...(film.cast || {}), ...s, a, b, on, theme: film.theme, T, label: (o, x = a, y = b) => addLabel(o, x, y) });
    (s.labels || []).forEach(o => addLabel(o, o.on !== undefined ? when(s, o.on) : a === 0 ? 0 : a + .1, o.off !== undefined ? when(s, o.off) : b)); return { g, u: made, a, b };
  });

  const chunks = []; let cur = null;
  for (const w of T.words) { if (!cur || cur.beat !== w.beat || cur.ws.length >= 3 || (cur.ws.map(x => x.w).join(' ') + w.w).length > (film.theme in LOOK ? 15 : 17) || /[.,?!]$/.test(cur.ws.at(-1).w)) chunks.push(cur = { beat: w.beat, ws: [] }); cur.ws.push(w); }
  const box = document.getElementById('cap'), hasTitle = (film.shots[0].labels || []).some(l => l.style === 'title');
  chunks.forEach((c, i) => { c.a = c.ws[0].start - .03; c.b = Math.min(chunks[i + 1]?.ws[0].start - .03 || DUR, c.ws.at(-1).end + .35); c.el = document.createElement('div'); c.el.className = 'chunk'; c.ws.forEach(w => { const s = document.createElement('span'); s.textContent = w.w; w.el = s; c.el.append(s, ' '); }); box.append(c.el); });
  const caps = t => { box.style.top = hasTitle && t < START(film.shots[0].to + 1) ? '590px' : '300px'; for (const c of chunks) { const on = t >= c.a && t < c.b; c.el.style.display = on ? 'block' : 'none'; if (!on) continue; c.el.style.transform = `scale(${lerp(.9, 1, out(seg(t, c.a, c.a + .12)))})`; c.ws.forEach((w, i) => w.el.className = t >= w.start - .03 && (t < w.end || i === c.ws.length - 1) ? 'on' : t < w.start ? 'next' : ''); } };
  const labs = t => labels.forEach(({ e, a, b, hold }) => { const k = hold ? 1 : out(seg(t, a, a + .22)); e.style.display = t >= a && t < b ? 'block' : 'none'; e.style.opacity = k; e.style.transform = `translateX(${(1 - k) * -46}px)`; });

  // Text that leaves Instagram's safe area, or sits on other text, is reported here. render.mjs fails the build on it.
  window.__layout = t => {
    const R = [...document.querySelectorAll('.label, .chunk')].filter(e => e.style.display === 'block' && +(e.style.opacity || 1) > .9).map(e => { const r = document.createRange(); r.selectNodeContents(e); const q = r.getBoundingClientRect(); return { s: e.textContent.trim(), l: q.left, r: q.right, t: q.top, b: q.bottom }; }), bad = [];
    for (const q of R) { if (q.l < 36 || q.r > 1044 || q.t < 228 || q.b > 1440) bad.push(`outside safe area: "${q.s}"`); if (q.t > 1040 && q.r > 900) bad.push(`under the buttons: "${q.s}"`); }
    R.forEach((p, i) => R.slice(i + 1).forEach(q => { if (Math.min(p.r, q.r) - Math.max(p.l, q.l) > 6 && Math.min(p.b, q.b) - Math.max(p.t, q.t) > 14) bad.push(`text overlap: "${p.s}" and "${q.s}"`); })); return bad;
  };

  (async () => {
    await Promise.all(['800 80px Sora', '700 80px Sora', '600 80px Sora', '700 40px "JetBrains Mono"'].map(f => document.fonts.load(f)));
    const bg = THEMES[film.theme || 'night']; if (bg === undefined) throw new Error('unknown theme ' + film.theme); document.getElementById('root').style.setProperty('--hot', { night: '#ffb627', ember: '#ff9d3c', deep: '#5df0b4', violet: '#ffc83d', steel: '#7fd8ff', ...Object.fromEntries(Object.entries(LOOK).map(([k, v]) => [k, v[2]])) }[film.theme || 'night']); document.getElementById('root').classList.toggle('show', film.theme in LOOK);
    const canvas = document.getElementById('gl'), R = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    R.setPixelRatio(1); R.setSize(W, H, false); R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.12; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
    const scene = new THREE.Scene(); scene.background = new THREE.Color(bg); scene.fog = new THREE.FogExp2(bg, .034);
    const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .4;
    const camera = new THREE.PerspectiveCamera(38, W / H, .1, 80), shots = build(); shots.forEach(s => scene.add(s.g));
    const comp = new EffectComposer(R, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 })); comp.setPixelRatio(1); comp.setSize(W, H); comp.addPass(new RenderPass(scene, camera)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .34, .5, .95)); comp.addPass(new OutputPass());
    const dip = document.getElementById('dip'), gl = R.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info'); window.__gpu = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?';
    window.__draw = t => {
      t = Math.min(Math.max(t, 0), DUR - .001); const s = shots.find(x => t < x.b) || shots.at(-1); shots.forEach(x => x.g.visible = x === s); const l = t - s.a, c = s.u(t, l, seg(t, s.a, s.b));
      camera.position.copy(c.p); camera.position.x += Math.sin(t * .9) * .045; camera.position.y += Math.cos(t * .7) * .035; camera.lookAt(c.l); camera.fov = 38 + 5 * Math.pow(1 - seg(l, 0, .25), 3) * (s.a > 0); camera.updateProjectionMatrix();
      dip.style.opacity = s.a > 0 ? .75 * (1 - seg(l, 0, .1)) : 0; caps(t); labs(t); comp.render();
    };
    window.__shots = shots.map((s, i) => [film.shots[i].type, s.a, s.b]); window.__draw(0); window.__filmReady = true;
  })().catch(e => { window.__filmError = String(e.stack || e); });
}
