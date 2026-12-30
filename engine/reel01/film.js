// Reel 01: The Christmas code heist. Every shot is cut to the narration in words.json.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import T from '../work/voice/words.json';
import * as K from '../lib/kit.js';
const { C, seg, io, out, back, lerp, v3, group, box, mesh, mat, glow, light, spot, plate, canvasTex } = K;

const W = 1080, H = 1920, beat = i => T.beats[i], START = i => i ? beat(i).start - .08 : 0;
const at = (b, re) => (T.words.find(w => w.beat === b && re.test(w.w)) || beat(b)).start;
export const DURATION = T.duration + .5;

function build() {
  const shots = [], add = (from, to, make) => { const g = group(); g.visible = false; const s = make(g); shots.push({ g, ...s, a: START(from), b: to + 1 < T.beats.length ? START(to + 1) : DURATION }); return shots.at(-1); };
  const cam = (p, l) => ({ p, l });
  const mix = (A, B, k) => cam(v3(...A[0]).lerp(v3(...B[0]), k), v3(...A[1]).lerp(v3(...B[1]), k));
  const room = (g, key, pos = v3(3, 8, 6), look = v3(0, 1.5, 0), k = 160) => g.add(K.floor(), spot(key, k, pos, look, .55), light(0x3f5fff, 14, -5, 4, -4), light(C.ice, 5, 4, 1.5, 5));

  // ---- A: the display case. Also used for the last shot so the reel loops.
  const heist = g => {
    room(g, 0xbfd4ff); const c = K.core('carbon', C.ice), r = K.core('carbon', C.red), hand = K.glove(), snow = K.snow();
    c.position.y = 2.3; c.scale.setScalar(.8); r.scale.setScalar(.8);
    const base = mesh(new THREE.CylinderGeometry(1.15, 1.3, 1.1, 64), mat(0x1c2440, { metalness: .7, roughness: .28 }), 0, .55, 0);
    const ring = mesh(new THREE.TorusGeometry(1.16, .03, 12, 90), glow(C.amber, 2), 0, 1.11, 0); ring.rotation.x = Math.PI / 2;
    const dome = new THREE.Mesh(new THREE.SphereGeometry(1.22, 64, 40, 0, Math.PI * 2, 0, Math.PI * .72), new THREE.MeshStandardMaterial({ color: 0xaad4ff, transparent: true, opacity: .1, roughness: .05, metalness: .3, side: THREE.DoubleSide, depthWrite: false })); dome.position.y = 2.05; dome.scale.y = 1.15;
    const bulbs = Array.from({ length: 22 }, (_, i) => { const q = i / 22 * Math.PI * 2, b = mesh(new THREE.SphereGeometry(.06, 14, 10), glow([C.red, C.amber, C.mint, C.ice][i % 4], 3), Math.cos(q) * 1.27, .55 + Math.sin(q * 5) * .13, Math.sin(q) * 1.27); return b; });
    const redL = light(C.red, 16, 1.6, 2.6, 1.6, 7); hand.rotation.y = -Math.PI / 2; hand.scale.setScalar(1.3); g.add(light(0xdfe8ff, 26, 2.6, 4.4, 3, 6));
    const trail = K.stream(46, C.red, k => v3(lerp(0, r.position.x, k), 2.3 + Math.sin(k * 3.1) * .3, .4), 4, .17);
    g.add(base, ring, dome, c, r, hand, snow, redL, light(C.ice, 12, 0, 2.3, 1.4, 6), trail, ...bulbs);
    return (t, k) => {
      c.userData.tick(t); r.userData.tick(t + .3); snow.userData.tick(t + 3); const e = io(k);
      r.position.set(lerp(.28, 1.12, e), 2.3 + e * .3, .55 + e * .5); r.rotation.z = -e * .35; r.userData.fade(.8);
      hand.position.set(r.position.x + .82, r.position.y + .3, r.position.z + .35); hand.rotation.z = Math.sin(t * 3) * .03;
      redL.position.x = r.position.x; trail.userData.tick(t, .4 + e * .6);
      bulbs.forEach((b, i) => b.material.emissiveIntensity = Math.sin(t * 4 + i * 1.7) > 0 ? 3.4 : .7);
    };
  };
  const A0 = [[-.9, 3.0, 10.4], [.5, 2.75, 0]], A1 = [[.9, 2.7, 9.2], [.72, 2.72, 0]];
  add(0, 0, g => { const u = heist(g); return { u: (t, l, k) => { u(t, .12 + k * .88); return mix(A0, A1, io(k)); } }; });

  // ---- B: Google's own post
  add(1, 1, g => {
    room(g, 0xffe2b0, v3(-3, 8, 7), v3(0, 2.5, 0), 120);
    const doc = plate(3.1, 3.9, canvasTex(930, 1170, (x, w, h) => {
      x.fillStyle = '#f7f8fc'; x.fillRect(0, 0, w, h); x.fillStyle = '#5b6478'; x.font = '600 34px Sora'; x.fillText('blog.google', 70, 110); x.fillText('Dec 29, 2026', 620, 110);
      x.fillStyle = '#c4162a'; x.fillRect(70, 150, 790, 6); x.fillStyle = '#10162a'; x.font = '800 74px Sora';
      ['Unauthorized', 'exfiltration from', 'a testing', 'environment'].forEach((s, i) => x.fillText(s, 70, 270 + i * 92));
      x.fillStyle = '#c9cfdd'; for (let i = 0; i < 9; i++) x.fillRect(70, 640 + i * 50, i % 4 === 3 ? 430 : 790, 18);
    }), { self: .42 });
    const st = plate(2.5, .74, canvasTex(1000, 296, (x, w, h) => { x.fillStyle = '#e01f35'; x.fillRect(0, 0, w, h); x.fillStyle = '#fff'; x.font = '800 128px Sora'; x.textAlign = 'center'; x.fillText('CONFIRMED', w / 2, 194); }), { self: .7 });
    const hold = group(doc, st); hold.position.y = 2.5; st.rotation.z = .16; g.add(hold); const tc = at(1, /confirm/i), snow = K.snow(200, 8); g.add(snow);
    return { u: (t, l, k) => { const e = out(seg(l, 0, .6)), s = seg(t, tc, tc + .16); hold.rotation.y = lerp(-1.3, -.2 + k * .22, e); hold.position.x = lerp(-3, 0, e); st.visible = s > 0; st.position.set(.15, -1.05, lerp(3, .1, s * s)); snow.userData.tick(t); const sh = Math.exp(-Math.max(0, t - tc - .16) * 14) * (s >= 1) * .07; return cam(v3(sh * Math.sin(t * 90), 3 + sh, lerp(11.6, 10.4, k)), v3(0, 3.05, 0)); } };
  });

  // ---- C: the present
  add(2, 2, g => {
    room(g, 0xffd9a0); const b = K.gift(), L = light(C.amber, 0, 0, 1.7, 0, 9), snow = K.snow(300, 3); b.scale.setScalar(.92);
    const day = n => plate(1.35, 1.5, canvasTex(540, 600, (x, w, h) => { x.fillStyle = '#fff6e6'; x.fillRect(0, 0, w, h); x.fillStyle = '#c4162a'; x.fillRect(0, 0, w, 160); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = '800 96px Sora'; x.fillText('DEC', w / 2, 116); x.fillStyle = '#10162a'; x.font = '800 310px Sora'; x.fillText(n, w / 2, 480); }), { self: .3 });
    const d = [day('24'), day('25')], td = [at(2, /24/), at(2, /25/)], to = at(2, /opening/i);
    const sparks = K.points(170, .11, C.amber, (i, p, q, r, t) => { const s = Math.max(0, t - to), a = p * 6.283; return [Math.cos(a) * q * 1.6 * out(Math.min(1, s)), 1.5 + s * (2 + r * 3) - 1.7 * s * s, Math.sin(a) * q * 1.6 * out(Math.min(1, s))]; }, 6);
    g.add(b, L, snow, sparks, ...d);
    return { u: (t, l, k) => { const o = out(seg(t, to, to + .55)), lid = b.userData.lid; lid.position.set(o * 1.0, 1.6 + o * .72, -o * .3); lid.rotation.z = -o * 1.05; b.rotation.y = .5 + l * .16; L.intensity = o * 20; L.position.y = 1.7 + o * .6; sparks.visible = t > to; sparks.userData.tick(t); snow.userData.tick(t); d.forEach((p, i) => { const s = back(seg(t, td[i], td[i] + .35)); p.visible = t >= td[i]; p.scale.setScalar(Math.max(.001, s)); p.position.set(i ? .82 : -.82, 4.08 + o * .1 + Math.sin(t * 2 + i) * .05, -.6 - o * .6); p.rotation.set(0, i ? -.2 : .2, i ? -.05 : .05); }); return mix([[0, 4.1, 12], [0, 2.9, 0]], [[.6, 3.7, 10.8], [0, 2.95, 0]], io(k)); } };
  });

  // ---- D: the other box being opened
  add(3, 3, g => {
    room(g, 0x9fb6ff, v3(-4, 8, 6), v3(0, 1.5, 0), 90); const r = K.rack(C.ice, 4), th = K.thief(), R = light(C.red, 0, 0, 1.7, 1, 9), to = at(3, /opening/i), c = K.core('carbon', C.ice);
    r.scale.setScalar(1.12); th.position.set(1.05, 0, 3.1); th.rotation.y = Math.PI + .35; th.scale.setScalar(.92); c.scale.setScalar(.5); c.position.set(0, 1.75, .75); g.add(r, th, R, c, light(C.red, 10, 2.5, 3, 4.5, 6));
    return { u: (t, l, k) => { const o = io(seg(t, to, to + .8)); r.userData.tick(t, o); c.userData.tick(t); c.scale.setScalar(.001 + .5 * o); R.intensity = 3 + o * 20; th.position.y = Math.sin(t * 2.2) * .02; return mix([[-.6, 2.4, 11.4], [.1, 2.55, 0]], [[-.25, 2.2, 9.7], [.12, 2.45, 0]], io(k)); } };
  });

  // ---- E: main systems and the separate test environment
  const shotE = add(4, 4, g => {
    g.add(K.floor(0x080d1c, .4), spot(0xbfd4ff, 420, v3(4, 15, 6), v3(0, 0, -4), .7), light(0x3f5fff, 60, -5, 7, -8, 26));
    const tex = canvasTex(256, 512, (x, w, h) => { const q = K.rng(12); x.fillStyle = '#060a16'; x.fillRect(0, 0, w, h); for (let y = 20; y < h; y += 34) for (let i = 0; i < 7; i++) { x.fillStyle = q() > .85 ? '#ffb627' : '#7fd8ff'; x.globalAlpha = .3 + q() * .7; x.fillRect(22 + i * 22, y, 12, 9); } });
    const side = mat(0x161e36, { metalness: .6 }), front = new THREE.MeshStandardMaterial({ map: tex, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 2.3 });
    const n = 40, m = new THREE.InstancedMesh(new THREE.BoxGeometry(.78, 1.7, .7), [side, side, side, side, front, side], n), o = new THREE.Object3D(); m.castShadow = true;
    for (let i = 0; i < n; i++) { o.position.set((i % 8 - 3.5) * .98, 1.05, -4 - Math.floor(i / 8) * 1.75); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }
    const pad = box(8.6, .2, 9.6, mat(0x1a2442, { metalness: .6 }), 0, .1, -7.4), isle = mesh(new THREE.CylinderGeometry(1.35, 1.45, .2, 64), mat(0x2a1c30, { metalness: .5 }), 0, .1, 1.7), ring = mesh(new THREE.TorusGeometry(1.4, .035, 12, 90), glow(C.red, 2.6), 0, .22, 1.7); ring.rotation.x = Math.PI / 2;
    const r = K.rack(C.red, 6, false); r.scale.setScalar(.86); g.add(spot(0xffc9c9, 170, v3(2.5, 8, 7), v3(0, 1.4, 1.7), .3), light(0xffffff, 16, -1.6, 2.2, 4.4, 6)); r.position.set(0, .2, 1.7); const gap = Array.from({ length: 5 }, (_, i) => mesh(new THREE.BoxGeometry(.12, .03, .3), glow(C.ice, 1.5), 0, .03, -2.2 + i * .52)); g.add(m, pad, isle, ring, r, ...gap, light(C.red, 26, 0, 2.5, 4, 8));
    const ts = at(4, /separate/i);
    return { ts, u: (t, l, k) => { const e = io(seg(t, ts - .35, ts + .7)); r.userData.tick(t); ring.material.emissiveIntensity = 1 + e * 2.5; front.emissiveIntensity = lerp(2.3, .5, e); gap.forEach((q, i) => q.material.emissiveIntensity = (1 - e) * 1.6 * (Math.sin(t * 9 - i) > 0)); const m = mix([[1.2, 9.4, 13.5], [0, 2.7, -4.4]], [[.9, 3.6, 11.2], [0, 1.75, 1.6]], e); m.p.x -= l * .3; m.p.z -= l * .22; return m; } };
  });

  // ---- F: one employee credential
  add(5, 5, g => {
    room(g, 0xcfdcff); const card = plate(1.95, 2.75, canvasTex(780, 1100, (x, w, h) => {
      x.fillStyle = '#f5f7fc'; x.fillRect(0, 0, w, h); x.fillStyle = '#17203c'; x.fillRect(0, 0, w, 170); x.fillStyle = '#fff'; x.font = '800 66px Sora'; x.textAlign = 'center'; x.fillText('EMPLOYEE', w / 2, 108);
      x.fillStyle = '#d5dbea'; x.beginPath(); x.roundRect(200, 235, 380, 400, 36); x.fill(); x.fillStyle = '#8b96b3'; x.beginPath(); x.arc(390, 390, 84, 0, 7); x.fill(); x.beginPath(); x.ellipse(390, 625, 150, 128, 0, Math.PI, 0); x.fill();
      x.fillStyle = '#17203c'; x.font = '700 48px Sora'; x.fillText('ACCESS CREDENTIAL', w / 2, 735); const q = K.rng(4); for (let i = 95; i < 685; i += 15) x.fillRect(i, 810, 4 + q() * 8, 170);
    }), { self: .3 });
    const top = box(3, .5, 1.5, mat(0x1b2440, { metalness: .7, roughness: .3 }), 0, 1.35, 0, .1), body = box(2.8, 1.2, 1.35, mat(0x141b32, { metalness: .6 }), 0, .6, 0, .1), slot = box(2.2, .06, .22, new THREE.MeshBasicMaterial({ color: 0x000000 }), 0, 1.6, 0, .02), led = glow(C.red, 3), bar = box(2.1, .1, .05, led, 0, 1.33, .76, .03), L = light(C.red, 20, 0, 1.7, 2.2, 7), tc = at(5, /credential/i);
    g.add(card, top, body, slot, bar, L); const burst = K.stream(60, C.red, k => v3(Math.sin(k * 7) * 1.1, 1.6 + k * 3.4, .5), 5, .22); g.add(burst);
    return { u: (t, l, k) => { const e = io(seg(t, tc - .5, tc + .1)), y = back(seg(l, 0, .5)), on = t > tc + .12; card.position.set(0, lerp(6.5, 3.55, y) - e * 1.15, 0); card.rotation.y = lerp(.9, 0, e) * Math.cos(l * 1.1); led.emissive.setHex(on ? C.mint : C.red); L.color.setHex(on ? C.mint : C.red); L.intensity = on ? 14 : 7; burst.userData.tick(t, on ? 1 : 0, .8); return mix([[-1.3, 3.6, 10.8], [0, 3.05, 0]], [[.7, 2.9, 9.3], [0, 2.85, 0]], io(k)); } };
  });

  // ---- G: two models copied
  const shotG = add(6, 7, g => {
    room(g, 0xbfd4ff, v3(2, 9, 6), v3(0, 2, 0), 70); const P = [v3(-.62, 3.75, 0), v3(.42, 1.35, 0)], col = [C.ice, C.amber], cs = ['hydrogen', 'carbon'].map((n, i) => { const c = K.core(n, col[i]), r = K.core(n, C.red); c.position.copy(P[i]); g.add(c, r, light(col[i], 14, P[i].x, P[i].y, 1.8, 5)); return [c, r]; });
    const tc = at(6, /copied/i), th = at(7, /hydrogen/i), tk = at(7, /carbon/i), dest = i => v3(P[i].x + (i ? .55 : 1.25), P[i].y + .12, 1.5);
    const st = P.map((p, i) => K.stream(60, C.red, k => p.clone().lerp(dest(i), k), 11 + i, .2)), dust = K.points(160, .05, C.ice, (i, a, b, c, t) => [(a - .5) * 8, (b * 7 + t * .15) % 7, (c - .5) * 6], 2, .5); g.add(...st, dust);
    return { th, tk, u: (t, l, k) => { const e = io(seg(t, tc, tc + 1.1)); cs.forEach(([c, r], i) => { c.userData.tick(t); r.userData.tick(t + .5); c.scale.setScalar(.92); r.scale.setScalar(.92 * lerp(.96, .62, e)); r.position.copy(P[i]).lerp(dest(i), e); r.visible = e > .01; r.userData.fade(.85 * e); st[i].userData.tick(t, e * .9, .9); }); dust.userData.tick(t); const a = io(seg(t, th - .75, th - .1)), b = io(seg(t, tk - .75, tk - .1)); const m = mix([[.4, 3, 11.8], [.12, 3.05, 0]], [[.1, 4.0, 8.4], [.05, 3.82, 0]], a); const n = v3(1, 1.7, 8.6), nl = v3(.66, 1.42, 0); m.p.lerp(n, b); m.l.lerp(nl, b); m.p.x += Math.sin(t * .8) * .12; return m; } };
  });

  // ---- H: access cut
  const shotH = add(8, 8, g => {
    g.add(K.floor(), spot(0xbfd4ff, 120, v3(2, 8, 8), v3(0, 2, 0), .6), light(C.ice, 10, -3, 3, 5)); const tc = at(8, /^cut/i), th = K.thief(), steel = mat(0x33405f, { metalness: .8, roughness: .3 });
    const half = s => { const q = group(box(2.4, 5.2, .4, steel, 1.2 * s, 2.6, 0, .05)); for (let i = 0; i < 6; i++) q.add(box(2.1, .08, .06, mat(0x1b2440), 1.2 * s, .55 + i * .82, .22, .02)); for (let i = 0; i < 5; i++) { const y = box(.2, .55, .05, glow(C.amber, .9), .16 * s, .75 + i * .95, .22, .02); y.rotation.z = .5 * s; q.add(y); } g.add(q); return q; };
    const L = half(-1), R = half(1), frame = [box(.5, 5.6, .8, mat(0x1a2442, { metalness: .7 }), -2.5, 2.8, 0), box(.5, 5.6, .8, mat(0x1a2442, { metalness: .7 }), 2.5, 2.8, 0), box(5.5, .5, .8, mat(0x1a2442, { metalness: .7 }), 0, 5.45, 0)];
    th.position.set(0, 0, -2.4); const back1 = light(C.red, 70, 0, 3, -4.5, 11), front = light(C.red, 24, 0, 2.4, 1.6, 7), st = K.stream(90, C.red, k => v3(Math.sin(k * 5) * .5, 1.7 + k * .5, lerp(-2, 6, k)), 21, .26), blue = light(C.ice, 0, 0, 3, 3, 10);
    const seam = box(.05, 5, .1, glow(C.ice, 4), 0, 2.6, .2, .02), tl = light(0xbfd4ff, 60, 1.6, 3.4, .2, 7), tr = light(C.red, 60, -1.7, 2.8, -.6, 6), spark = K.points(140, .1, 0xffe0a0, (i, a, b, c, t) => { const s = Math.max(0, t - tc - .2); return [(a - .5) * 5 * s, b * 5 + (c - .3) * 3 * s - 4 * s * s, .3 + c * 5 * s]; }, 14); g.add(tl, tr, th, back1, front, st, blue, seam, spark, ...frame);
    return { tc, u: (t, l, k) => { const e = Math.pow(seg(t, tc - .02, tc + .2), 3), shut = e >= 1, s = t - tc - .2, o = (1 - e) * 1.75; L.position.x = -o; R.position.x = o; st.userData.tick(t, 1 - e, 1); front.intensity = 9 * (1 - e); back1.intensity = 26 * (1 - e * .8); seam.visible = shut; tl.visible = tr.visible = !shut; spark.visible = shut && s < 1.1; spark.userData.tick(t); blue.intensity = shut ? 9 + 22 * Math.exp(-s * 5) : 0; const sh = shut ? Math.exp(-s * 8) * .12 : 0; return cam(v3(Math.sin(t * 80) * sh, 2.9 + Math.cos(t * 70) * sh, lerp(11.6, 10.2, io(k))), v3(0, 3.15, 0)); } };
  });

  // ---- I: what Google says was not touched
  const shotI = add(9, 10, g => {
    room(g, 0xcfdcff, v3(4, 9, 7), v3(-.6, 2.5, 0), 110); const tt = [at(9, /customer/i), at(9, /^user/i), at(10, /unreleased/i)], Y = [4.25, 2.95, 1.65];
    const cubes = Y.map((y, i) => { const q = group(), c = i === 2 ? C.amber : C.ice; q.add(new THREE.Mesh(new THREE.BoxGeometry(1.15, 1.15, 1.15), new THREE.MeshStandardMaterial({ color: 0xaad4ff, transparent: true, opacity: .13, roughness: .05, depthWrite: false })), new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1.15, 1.15, 1.15)), new THREE.LineBasicMaterial({ color: c })));
      if (i === 2) { const n = K.core('hydrogen', C.amber); n.scale.setScalar(.42); q.add(n); q.userData.n = n; } else for (let j = 0; j < 3; j++) q.add(mesh(new THREE.CylinderGeometry(.33, .33, .17, 36), mat(0x3d5688, { metalness: .5, emissive: C.ice, emissiveIntensity: .12 }), 0, -.25 + j * .24, 0));
      const ck = group(box(.13, .36, .1, glow(C.mint, 2.4), -.16, -.07, 0, .03), box(.13, .66, .1, glow(C.mint, 2.4), .1, .06, 0, .03)); ck.children[0].rotation.z = .8; ck.children[1].rotation.z = -.62; ck.position.set(.5, -.42, .72); q.add(ck); q.userData.ck = ck; q.position.set(-1.05, y, 0); q.scale.setScalar(.86); g.add(q, light(c, 5, -1.05, y, 1.6, 3.5)); return q; });
    const scan = box(1.5, .025, 1.5, glow(C.mint, 3), -1.05, 0, 0, .01); g.add(scan);
    return { tt, u: (t, l, k) => { cubes.forEach((q, i) => { q.rotation.y = -.35 + Math.sin(t * .7 + i) * .25; q.userData.n?.userData.tick(t); const s = back(seg(t, tt[i] + .1, tt[i] + .45)); q.userData.ck.visible = t > tt[i] + .1; q.userData.ck.scale.setScalar(Math.max(.001, s)); }); const j = t < tt[1] ? 0 : t < tt[2] ? 1 : 2; scan.position.y = lerp(Y[j] + .62, Y[j] - .6, seg(t, tt[j] - .3, tt[j] + .5)); return mix([[1.2, 3.7, 12.4], [.05, 3.1, 0]], [[.3, 3.1, 11.4], [.05, 3.1, 0]], io(k)); } };
  });

  // ---- J: three open questions
  const shotJ = add(11, 14, g => {
    const fl = K.floor(); fl.position.x = 13.5; fl.scale.setScalar(1.6); g.add(fl); const X = [0, 9, 18, 27], q3 = (x, y, z, s, m) => { const q = group(), a = new THREE.Mesh(new THREE.TorusGeometry(.62, .17, 20, 60, Math.PI * 1.42), m); a.rotation.z = -Math.PI * .5; a.position.y = 2.1; q.add(a, mesh(new THREE.CapsuleGeometry(.17, .42, 8, 20), m, 0, 1.2, 0), mesh(new THREE.SphereGeometry(.21, 24, 18), m, 0, .38, 0)); q.position.set(x, y, z); q.scale.setScalar(s); g.add(q); return q; };
    const qs = [-1.25, 0, 1.25].map((x, i) => q3(x, .9 + (i === 1 ? .3 : 0), i === 1 ? .5 : -.4, .78, mat(C.amber, { emissive: C.amber, emissiveIntensity: .16, roughness: .3, metalness: .25 }))); g.add(spot(0xfff0d8, 210, v3(3, 8, 7), v3(0, 1.8, 0)), light(C.ice, 26, -3, 3, -2, 9));
    const blocks = Array.from({ length: 12 }, (_, i) => { const b = mesh(new THREE.BoxGeometry(1.15, .42, 1.15), [0, 1, 2, 3, 4, 5].map(() => new THREE.MeshStandardMaterial({ color: 0x2a0d16, emissive: 0xffffff, emissiveMap: K.codeTex('#ff5a66', 30 + i, '#1c0810'), emissiveIntensity: 1 })), X[1] + (i % 2 ? .62 : -.62), .22 + Math.floor(i / 2) * .47, Math.sin(i) * .1); g.add(b); return b; }); g.add(spot(0xffb0b0, 80, v3(X[1] + 2, 9, 6), v3(X[1], 1.5, 0)));
    const globe = group(new THREE.Mesh(new THREE.SphereGeometry(1.45, 40, 28), mat(0x0d1a3a, { metalness: .4 })), new THREE.LineSegments(new THREE.WireframeGeometry(new THREE.SphereGeometry(1.47, 24, 16)), new THREE.LineBasicMaterial({ color: 0x2f5fa8, transparent: true, opacity: .55 }))), r = K.rng(77), pins = Array.from({ length: 16 }, () => { const p = v3(r() - .5, r() - .5, r() - .5).normalize().multiplyScalar(1.5), m = mesh(new THREE.SphereGeometry(.055, 12, 10), glow(C.red, 3), p.x, p.y, p.z); globe.add(m); return m; }); globe.position.set(X[2], 2.35, 0); g.add(globe, spot(0xbfd4ff, 110, v3(X[2] - 3, 8, 6), v3(X[2], 2, 0)), light(C.red, 14, X[2] + 2, 2, 3));
    const th = K.thief(); th.position.set(X[3], 0, 0); th.scale.setScalar(1.25); const mark = new THREE.Sprite(new THREE.SpriteMaterial({ map: canvasTex(256, 256, x => { x.font = '800 220px Sora'; x.textAlign = 'center'; x.fillStyle = '#ff4655'; x.fillText('?', 128, 208); }), transparent: true })); mark.scale.setScalar(.62); mark.position.set(X[3], 2.74, .75); g.add(th, mark, light(C.red, 80, X[3] - 2.3, 3, .4, 8), light(C.ice, 60, X[3] + 2.3, 3.2, .4, 8), spot(0xbfd4ff, 130, v3(X[3] + 1, 9, 5), v3(X[3], 1.5, 0)));
    const ts = [11, 12, 13, 14].map(i => beat(i).start - .1);
    return { ts, u: (t, l) => { qs.forEach((q, i) => { const s = back(seg(l, i * .22, i * .22 + .4)); q.scale.setScalar(Math.max(.001, .78 * s)); q.rotation.y = Math.sin(t * 1.6 + i) * .4; }); blocks.forEach((b, i) => { const k = out(seg(t, ts[1] + i * .07, ts[1] + i * .07 + .25)); b.visible = k > 0; b.position.y = .22 + Math.floor(i / 2) * .47 + (1 - k) * 3; }); globe.rotation.y = t * .8; pins.forEach((p, i) => p.scale.setScalar(.7 + Math.abs(Math.sin(t * 4 + i)) * 1.1)); mark.material.opacity = seg(t, ts[3] + .15, ts[3] + .4); const e = [1, 2, 3].reduce((s, i) => s + io(seg(t, ts[i] - .12, ts[i] + .24)), 0), n = Math.floor(e), x = lerp(X[Math.min(3, n)], X[Math.min(3, n + 1)], e - n), dz = seg(t, ts[Math.min(3, Math.round(e))], ts[Math.min(3, Math.round(e))] + 2) * .9; return cam(v3(x + .5, 2.9, 10.6 - dz), v3(x, 2.75, 0)); } };
  });

  // ---- K: the search
  add(15, 15, g => {
    g.add(K.floor(0x0b1122, .2), light(0x3f5fff, 16, -4, 5, -5)); const th = K.thief(), snow = K.snow(520, 9), S = [[C.red, -2.6, 0], [0x3f7bff, 2.6, Math.PI]].map(([c, x, ph]) => { const p = group(K.cone(c, 11, 1.7, .05)); p.position.set(x, 9, -1.5); const s = spot(c, 420, v3(x, 9, -1.5), v3(0, 0, 0), .24, false); g.add(p, s); return { p, s, ph, x }; }); th.rotation.y = Math.PI - .5; g.add(th, snow, light(0xbfd4ff, 34, 2.5, 3.4, 5), light(C.red, 30, -2.4, 2.6, 1.5, 6), light(0x3f7bff, 40, 2.6, 2.6, 1, 6));
    return { u: (t, l, k) => { snow.userData.tick(t); S.forEach(({ p, s, ph, x }) => { const tx = Math.sin(t * 1.5 + ph) * 1.9 * (1 - k * .8), tz = Math.cos(t * 1.1 + ph) * .8; s.children[0].target.position.set(tx, 0, tz); p.quaternion.setFromUnitVectors(v3(0, -1, 0), v3(tx - x, -9, tz + 1.5).normalize()); }); const a = -.5 + k * .8; return cam(v3(Math.sin(a) * 9.8, 2.2, Math.cos(a) * 9.8), v3(0, 2.6, 0)); } };
  });

  // ---- L: back to the start, so the replay is seamless
  add(16, 16, g => { const u = heist(g); return { u: (t, l, k) => { u(t, lerp(.62, .12, io(k))); return mix([[1.6, 3.4, 10.6], [.3, 2.8, 0]], A0, io(k)); } }; });
  return { shots, shotE, shotG, shotH, shotI, shotJ };
}

// ---------- on-screen words ----------
function captions() {
  const chunks = []; let cur = null;
  for (const w of T.words) { if (!cur || cur.beat !== w.beat || cur.ws.length >= 3 || (cur.ws.map(x => x.w).join(' ') + w.w).length > 17 || /[.,?!]$/.test(cur.ws.at(-1).w)) chunks.push(cur = { beat: w.beat, ws: [] }); cur.ws.push(w); }
  const box = document.getElementById('cap');
  chunks.forEach((c, i) => { c.a = c.ws[0].start - .03; c.b = Math.min(chunks[i + 1]?.ws[0].start - .03 || DURATION, c.ws.at(-1).end + .35); c.el = document.createElement('div'); c.el.className = 'chunk'; c.ws.forEach(w => { const s = document.createElement('span'); s.textContent = w.w; w.el = s; c.el.append(s, ' '); }); box.append(c.el); });
  return t => { box.style.top = t < START(1) ? '590px' : '300px'; for (const c of chunks) { const on = t >= c.a && t < c.b; c.el.style.display = on ? 'block' : 'none'; if (!on) continue; c.el.style.transform = `scale(${lerp(.9, 1, out(seg(t, c.a, c.a + .12)))})`; c.ws.forEach((w, i) => w.el.className = t >= w.start - .03 && (t < w.end || i === c.ws.length - 1) ? 'on' : t < w.start ? 'next' : ''); } };
}
function labels(S) {
  const J = S.shotJ.ts, E = S.shotE, G = S.shotG, HH = S.shotH, I = S.shotI, L = [];
  const add = (html, cls, x, y, a, b) => { const e = document.createElement('div'); e.className = 'label ' + cls; e.innerHTML = html; e.style.left = x + 'px'; e.style.top = y + 'px'; document.getElementById('labels').append(e); L.push({ e, a, b }); };
  add('The Christmas<br><b>code heist</b>', 'title', 90, 270, -1, START(1));
  add('Main systems', 'tag ice', 90, 640, E.a + .15, E.ts - .3); add('Test environment', 'tag red', 90, 1330, E.ts + .25, E.b);
  add('Gemini 4 <b>Hydrogen</b>', 'tag ice', 90, 1330, G.th - .1, G.tk - .75); add('Gemini 4 <b>Carbon</b>', 'tag amber', 90, 1330, G.tk - .1, G.b);
  add('Access blocked', 'tag ice', 90, 1330, HH.tc + .25, HH.b);
  add('Google says: <b>no sign of access</b>', 'small', 90, 478, I.a + .3, I.b);
  add('Customer data', 'side', 500, 668, I.tt[0], I.b); add('User data', 'side', 500, 965, I.tt[1], I.b); add('Unreleased<br>models', 'side', 500, 1232, I.tt[2], I.b);
  add('Follow', 'follow', 90, 455, START(16) + .1, DURATION + 1); add('for what happens next', 'small', 96, 605, START(16) + .3, DURATION + 1);
  return t => L.forEach(({ e, a, b }) => { const k = a < 0 ? 1 : out(seg(t, a, a + .22)); e.style.display = t >= a && t < b ? 'block' : 'none'; e.style.opacity = k; e.style.transform = `translateX(${(1 - k) * -46}px)`; });
}

(async () => {
  await Promise.all(['800 80px Sora', '700 80px Sora', '600 80px Sora', '700 40px "JetBrains Mono"'].map(f => document.fonts.load(f)));
  const canvas = document.getElementById('gl'), R = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  R.setPixelRatio(1); R.setSize(W, H, false); R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.05; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(); scene.background = new THREE.Color(C.bg); scene.fog = new THREE.FogExp2(C.bg, .034);
  const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .32;
  const camera = new THREE.PerspectiveCamera(38, W / H, .1, 80), film = build(); film.shots.forEach(s => scene.add(s.g));
  const comp = new EffectComposer(R, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 })); comp.setPixelRatio(1); comp.setSize(W, H); comp.addPass(new RenderPass(scene, camera)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .34, .5, .95)); comp.addPass(new OutputPass());
  const cap = captions(), lab = labels(film), dip = document.getElementById('dip'), gpu = R.getContext(), dbg = gpu.getExtension('WEBGL_debug_renderer_info');
  window.__gpu = dbg ? gpu.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?';
  const draw = t => {
    t = Math.min(Math.max(t, 0), DURATION - .001); const s = film.shots.find(x => t < x.b) || film.shots.at(-1); film.shots.forEach(x => x.g.visible = x === s);
    const l = t - s.a, c = s.u(t, l, seg(t, s.a, s.b)); camera.position.copy(c.p); camera.lookAt(c.l); camera.fov = 38 + 5 * Math.pow(1 - seg(l, 0, .25), 3) * (s.a > 0); camera.updateProjectionMatrix();
    dip.style.opacity = s.a > 0 ? .75 * (1 - seg(l, 0, .1)) : 0; cap(t); lab(t); comp.render();
  };
  window.addEventListener('hf-seek', e => draw(e.detail.time)); window.__draw = draw; draw(window.__hfThreeTime || 0); window.__filmReady = true; window.__timelines = window.__timelines || {};
})();
