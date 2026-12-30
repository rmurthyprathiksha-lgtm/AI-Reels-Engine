// Reusable 3D props and helpers. Everything here is a pure function of time, so any frame can be rendered alone.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

export const C = { bg: 0x070a14, ice: 0x7fd8ff, amber: 0xffb627, red: 0xff3340, mint: 0x4be3a4, steel: 0x2a3350, dark: 0x10162a, cream: 0xfff1d6 };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const io = k => k * k * (3 - 2 * k);
export const out = k => 1 - Math.pow(1 - k, 3);
export const back = k => 1 + 2.4 * Math.pow(k - 1, 3) + 1.4 * Math.pow(k - 1, 2);
export const rng = s => () => ((s = Math.imul(s ^ (s >>> 15), 1 | s), s ^= s + Math.imul(s ^ (s >>> 7), 61 | s), (s ^ (s >>> 14)) >>> 0) / 4294967296);
export const v3 = (x, y, z) => new THREE.Vector3(x, y, z);

export const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .45, metalness: .35, ...o });
export const glow = (color, k = 2, o = {}) => new THREE.MeshStandardMaterial({ color: 0x000000, emissive: color, emissiveIntensity: k, ...o });
export const mesh = (g, m, x = 0, y = 0, z = 0) => { const r = new THREE.Mesh(g, m); r.position.set(x, y, z); r.castShadow = r.receiveShadow = true; return r; };
export const box = (w, h, d, m, x, y, z, r = .05) => mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2)), m, x, y, z);
export const group = (...c) => { const g = new THREE.Group(); if (c.length) g.add(...c); return g; };

export function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

const CODE = ['def forward(self, x):', '  h = self.norm(x)', '  q, k, v = split(h)', '  a = softmax(q @ k.T)', '  return x + a @ v', 'for block in layers:', '  x = block(x, mask)', 'loss = ce(y, target)', 'cfg.heads = 64', 'if step % 100 == 0:', '  save(state)', 'logits = head(x)'];
export function codeTex(hex, seed = 1, bg = null) {
  const r = rng(seed);
  return canvasTex(1024, 512, (g, w, h) => {
    if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
    g.font = '600 25px "JetBrains Mono"'; g.fillStyle = hex;
    for (let y = 26; y < h; y += 32) for (let x = 0; x < w; x += 345) { g.globalAlpha = .45 + r() * .55; g.fillText(CODE[Math.floor(r() * CODE.length)].slice(0, 21), x + r() * 14, y); }
  });
}

// A model "core": nucleus, code shell and real electron counts (hydrogen 1, carbon 2 + 4).
export function core(kind, hex) {
  const col = new THREE.Color(hex), g = group(), r = rng(kind === 'carbon' ? 7 : 3);
  const n = kind === 'carbon' ? 12 : 1, nuc = group();
  for (let i = 0; i < n; i++) {
    const p = n === 1 ? v3(0, 0, 0) : v3(r() - .5, r() - .5, r() - .5).normalize().multiplyScalar(.2 + r() * .08);
    nuc.add(mesh(new THREE.SphereGeometry(n === 1 ? .27 : .165, 28, 20), new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: i % 2 ? .3 : .62, roughness: .35 }), p.x, p.y, p.z));
  }
  const shell = new THREE.Mesh(new THREE.SphereGeometry(.72, 48, 32), new THREE.MeshBasicMaterial({ map: codeTex('#' + col.getHexString(), n), transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .85 }));
  g.add(nuc, shell);
  const rings = (kind === 'carbon' ? [[.95, 2, .5], [1.2, 4, -.7]] : [[1.05, 1, .5]]).map(([R, e, tilt]) => {
    const q = group(new THREE.Mesh(new THREE.TorusGeometry(R, .011, 8, 120), glow(hex, .8)));
    for (let i = 0; i < e; i++) { const a = i / e * Math.PI * 2; q.add(mesh(new THREE.SphereGeometry(.06, 16, 12), glow(hex, 1.6), Math.cos(a) * R, Math.sin(a) * R, 0)); }
    const hold = group(q); hold.rotation.set(Math.PI / 2 + tilt, tilt * .6, 0); g.add(hold); return q;
  });
  g.userData.tick = t => { shell.rotation.y = t * .5; nuc.rotation.set(t * .4, t * .7, 0); rings.forEach((q, i) => q.rotation.z = t * (i ? -1.1 : 1.5)); };
  g.userData.fade = k => g.traverse(o => { if (o.material) { o.material.transparent = true; o.material.opacity = (o === shell ? .85 : 1) * k; } });
  return g;
}

export function thief() {
  const cloth = mat(0x1a2036, { roughness: .82, metalness: .05, side: THREE.DoubleSide });
  const pts = [[0, 1.98], [.3, 1.95], [.52, 1.82], [.66, 1.55], [.7, 1.1], [.68, .6], [.74, 0]].map(p => new THREE.Vector2(...p));
  const body = mesh(new THREE.LatheGeometry(pts, 40), cloth); body.scale.z = .72;
  const hood = mesh(new THREE.SphereGeometry(.44, 36, 28), cloth, 0, 2.2, 0); hood.scale.set(1, 1.14, 1.05);
  const rim = mesh(new THREE.TorusGeometry(.32, .05, 14, 40), cloth, 0, 2.2, .3); rim.scale.y = 1.2;
  const face = mesh(new THREE.SphereGeometry(.33, 28, 20), new THREE.MeshBasicMaterial({ color: 0x020308 }), 0, 2.2, .17); face.scale.y = 1.15;
  const arm = s => { const a = mesh(new THREE.CapsuleGeometry(.14, .8, 8, 16), cloth, .62 * s, 1.28, .1); a.rotation.z = .2 * s; return a; };
  const g = group(body, hood, rim, face, arm(1), arm(-1)); g.userData.face = face; return g;
}

export function glove() {
  const m = mat(0x141a2c, { roughness: .75, metalness: .05 }), g = group();
  g.add(box(.5, .22, .56, m, 0, 0, 0, .1));
  for (let i = 0; i < 4; i++) {
    const f = group(mesh(new THREE.CapsuleGeometry(.058, .26, 6, 12), m, 0, 0, .16)); f.children[0].rotation.x = Math.PI / 2;
    const tip = mesh(new THREE.CapsuleGeometry(.052, .2, 6, 12), m, 0, -.1, .38); tip.rotation.x = 2.3; f.add(tip);
    f.position.set(-.18 + i * .12, .02, .26); g.add(f);
  }
  const th = mesh(new THREE.CapsuleGeometry(.065, .26, 6, 12), m, -.3, -.06, .2); th.rotation.set(1.3, 0, .5);
  const sleeve = mesh(new THREE.CylinderGeometry(.24, .34, 2.6, 28), mat(0x1a2036, { roughness: .85, metalness: 0 }), 0, .02, -1.5); sleeve.rotation.x = Math.PI / 2;
  g.add(th, sleeve, mesh(new THREE.TorusGeometry(.25, .04, 10, 32), m, 0, .02, -.26)); return g;
}

// Server rack with hinged front doors.
export function rack(hex = C.ice, seed = 1, doors = true) {
  const g = group(), r = rng(seed), body = mat(0x1b2238, { metalness: .7, roughness: .35 });
  g.add(box(1.5, .1, 1.2, body, 0, 2.95, 0), box(1.5, .1, 1.2, body, 0, .05, 0), box(.09, 2.9, 1.2, body, -.71, 1.5, 0), box(.09, 2.9, 1.2, body, .71, 1.5, 0), box(1.4, 2.9, .06, body, 0, 1.5, -.57));
  const leds = [];
  for (let i = 0; i < 9; i++) {
    g.add(box(1.28, .23, .9, mat(0x0c1120, { metalness: .6, roughness: .4 }), 0, .32 + i * .3, -.05, .02));
    for (let j = 0; j < 7; j++) { const l = mesh(new THREE.BoxGeometry(.055, .055, .02), glow(r() > .8 ? C.amber : hex, 2.4), -.5 + j * .11, .32 + i * .3, .41); l.userData.p = r() * 6; leds.push(l); g.add(l); }
    g.add(mesh(new THREE.BoxGeometry(.36, .02, .02), glow(hex, .8), .38, .32 + i * .3, .41));
  }
  let L, R;
  if (doors) {
    const door = s => { const h = group(), d = box(.7, 2.8, .06, mat(0x232c48, { metalness: .75, roughness: .3 }), -.35 * s, 0, 0, .03); h.add(d); for (let i = 0; i < 13; i++) h.add(box(.5, .035, .02, mat(0x0b1020), -.35 * s, -1.15 + i * .19, .035, .01)); h.add(box(.05, .5, .06, glow(hex, .9), -.62 * s, 0, .05, .02)); h.position.set(.7 * s, 1.5, .6); g.add(h); return h; };
    L = door(-1); R = door(1);
  }
  g.userData.tick = (t, open = 0) => { leds.forEach(l => l.material.emissiveIntensity = Math.sin(t * 5 + l.userData.p * 3) > -.2 ? 2.4 : .2); if (L) { L.rotation.y = -open * 2; R.rotation.y = open * 2; } };
  return g;
}

export function gift() {
  const red = mat(0xc4162a, { roughness: .35, metalness: .15 }), gold = mat(0xffc24a, { roughness: .22, metalness: .8 });
  const g = group(box(2, 1.6, 2, red, 0, .8, 0, .06), box(.34, 1.62, 2.03, gold, 0, .8, 0, .02), box(2.03, 1.62, .34, gold, 0, .8, 0, .02));
  const lid = group(box(2.2, .36, 2.2, red, 0, .18, 0, .06), box(.36, .38, 2.23, gold, 0, .18, 0, .02), box(2.23, .38, .36, gold, 0, .18, 0, .02));
  for (const s of [-1, 1]) { const b = mesh(new THREE.TorusGeometry(.32, .085, 14, 36), gold, .3 * s, .6, 0); b.rotation.z = .5 * s; b.scale.y = .72; lid.add(b); }
  lid.add(mesh(new THREE.SphereGeometry(.13, 20, 16), gold, 0, .5, 0)); lid.position.y = 1.6; g.add(lid); g.userData.lid = lid; return g;
}

// Points that fall, rise or burst. pos(i, r1, r2, r3, t) returns [x, y, z].
export function points(n, size, hex, pos, seed = 5, opacity = .9) {
  const r = rng(seed), R = Array.from({ length: n }, () => [r(), r(), r()]), a = new Float32Array(n * 3), geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(a, 3));
  const dot = canvasTex(64, 64, g => { const q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, '#fff'); q.addColorStop(.35, 'rgba(255,255,255,.75)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); });
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ size, map: dot, color: hex, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending })); p.frustumCulled = false;
  p.userData.tick = t => { for (let i = 0; i < n; i++) { const q = pos(i, ...R[i], t); a[i * 3] = q[0]; a[i * 3 + 1] = q[1]; a[i * 3 + 2] = q[2]; } geo.attributes.position.needsUpdate = true; };
  return p;
}
export const snow = (n = 420, seed = 5) => points(n, .075, 0xdfefff, (i, a, b, c, t) => [(a - .5) * 14 + Math.sin(t * .6 + i) * .3, ((b * 9 - t * (.5 + c * .5)) % 9 + 9) % 9 - .5, (c - .5) * 12], seed);

// Glyphs flying along a curve: the "code being copied" effect.
const G = '{}[]();=<>01/*+#&'.split('');
let glyphMaps;
export function stream(n, hex, path, seed = 9, size = .2) {
  glyphMaps ||= G.map(ch => canvasTex(64, 64, g => { g.font = '700 50px "JetBrains Mono"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.fillText(ch, 32, 34); }));
  const r = rng(seed), g = group(), it = [];
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glyphMaps[Math.floor(r() * G.length)], color: new THREE.Color(hex).multiplyScalar(1.7), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); s.scale.setScalar(size * (.6 + r() * .8)); it.push([s, r(), r() - .5, r() - .5, .8 + r() * .5]); g.add(s); }
  g.userData.tick = (t, amount = 1, speed = .55) => it.forEach(([s, o, dx, dy, sp]) => { const k = (o + t * speed * sp) % 1, p = path(k), w = Math.sin(k * Math.PI); s.position.set(p.x + dx * w * .8, p.y + dy * w * .8, p.z + dx * .4); s.material.opacity = w * amount; });
  return g;
}

export function floor(hex = 0x0c1224, rough = .32) { const f = new THREE.Mesh(new THREE.CircleGeometry(30, 64), mat(hex, { roughness: rough, metalness: .55 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; return f; }
export function light(hex, k, x, y, z, dist = 14) { const l = new THREE.PointLight(hex, k * .34, dist, 1.7); l.position.set(x, y, z); return l; }
export function spot(hex, k, from, to, angle = .5, shadow = true) { const l = new THREE.SpotLight(hex, k * .5, 30, angle, .6, 1.4); l.position.copy(from); l.target.position.copy(to); if (shadow) { l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -.0006; l.shadow.normalBias = .03; } return group(l, l.target); }
export function cone(hex, len, rad, o = .16) { const g = new THREE.ConeGeometry(rad, len, 48, 1, true); g.translate(0, -len / 2, 0); return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: hex, transparent: true, opacity: o, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending })); }
export function plate(w, h, tex, o = {}) { return mesh(new RoundedBoxGeometry(w, h, .06, 3, .03), [0, 1, 2, 3].map(() => mat(0xcfd6e6)).concat([new THREE.MeshStandardMaterial({ map: tex, color: 0x9a9a9a, roughness: .6, metalness: 0, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: o.self ?? .35 }), mat(0x9aa3b8)])); }
