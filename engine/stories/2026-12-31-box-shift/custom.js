// New for this story: a box folding line, a laundry robot and a wall of 96 trial tiles.
import * as THREE from 'three';
import * as K from '../../lib/kit.js';
import { cam, mix, room, text3d, fit, robot } from '../../lib/shots.js';
const { C, seg, io, out, back, lerp, v3, group, box, mesh, mat, glow, light, spot } = K;
const card = () => mat(0xd19a5b, { roughness: .75, metalness: .05 });
// A carton that goes from a flat sheet (f = 0) to a closed box (f = 1).
function carton() {
  const m = card(), tape = mat(0x8a5a2c, { roughness: .6 }), g = group(box(1.2, .07, 1.2, m, 0, .035, 0, .02));
  const sides = [0, 1, 2, 3].map(() => { const h = group(); g.add(h); return h; });
  sides[0].position.set(0, .05, .6); sides[1].position.set(0, .05, -.6); sides[2].position.set(.6, .05, 0); sides[3].position.set(-.6, .05, 0);
  sides[0].add(box(1.2, .06, .9, m, 0, 0, .45, .02)); sides[1].add(box(1.2, .06, .9, m, 0, 0, -.45, .02)); sides[2].add(box(.9, .06, 1.2, m, .45, 0, 0, .02)); sides[3].add(box(.9, .06, 1.2, m, -.45, 0, 0, .02));
  const top = group(box(1.22, .07, 1.22, m, 0, 0, 0, .02), box(.22, .08, 1.24, tape, 0, .005, 0, .01)); g.add(top);
  g.userData.fold = f => { const a = io(seg(f, 0, .7)) * Math.PI / 2; sides[0].rotation.x = -a; sides[1].rotation.x = a; sides[2].rotation.z = a; sides[3].rotation.z = -a; const q = seg(f, .7, 1); top.visible = q > 0; top.position.y = lerp(2.2, .94, out(q)); };
  return g;
}
function arm(color) {
  const shell = mat(0x9fb0d8, { roughness: .3, metalness: .6 }), trim = mat(0x33405f, { metalness: .8, roughness: .3 }), g = group(), A = group(), B = group();
  const seg1 = mesh(new THREE.CapsuleGeometry(.13, 1.3, 8, 18), shell, 0, .75, 0), seg2 = mesh(new THREE.CapsuleGeometry(.1, 1.15, 8, 18), shell, 0, .65, 0), grip = group(mesh(new THREE.SphereGeometry(.17, 20, 16), glow(color, 2)), box(.08, .34, .2, trim, -.14, .2, 0, .02), box(.08, .34, .2, trim, .14, .2, 0, .02));
  B.add(seg2, grip); grip.position.y = 1.35; B.position.y = 1.5; A.add(seg1, B, mesh(new THREE.SphereGeometry(.2, 20, 16), trim, 0, 1.5, 0)); g.add(mesh(new THREE.CylinderGeometry(.3, .4, .3, 30), trim, 0, .15, 0), A);
  g.userData.pose = (a, b) => { A.rotation.z = a; B.rotation.z = b; }; return g;
}
export const SHOTS = {
  boxfold(g, o) {
    room(g, 0xfff0d8, v3(3, 9, 7), v3(0, 1.8, 0), 180);
    const bots = [-1, 1].map(s => { const q = robot(s < 0 ? C.amber : C.ice); q.position.set(s * .95, .75, -1.7); q.scale.setScalar(.92); g.add(q); return q; });
    g.add(box(3.6, .24, 2.6, mat(0x26304f, { metalness: .7, roughness: .3 }), 0, 1.33, .3, .08), box(3.1, 1.2, 2, mat(0x151c33, { metalness: .6 }), 0, .6, .3, .08), box(3.5, .03, .06, glow(C.amber, 2), 0, 1.38, 1.62, .01));
    const c = carton(); c.position.set(0, 1.46, .55); g.add(c);
    const L = arm(C.amber), R = arm(C.amber); L.position.set(-1.75, 1.45, -.1); R.position.set(1.75, 1.45, -.1); R.scale.x = -1; g.add(L, R);
    const piles = [-1, 1].map(s => Array.from({ length: 5 }, (_, i) => { const b = group(box(.62, .56, .62, card(), 0, 0, 0, .03), box(.12, .57, .63, mat(0x8a5a2c), 0, 0, 0, .01)); b.position.set(s * (1.85 + (i % 2) * .08), .3 + i * .58, 1.2 - (i % 2) * .1); b.rotation.y = (i % 3 - 1) * .12; g.add(b); return b; }));
    const flats = Array.from({ length: 12 }, (_, i) => { const f = box(1.3, .07, .9, card(), 0, 1.5 + i * .085, .55, .02); f.rotation.y = Math.sin(i * 9) * .12; g.add(f); return f; });
    g.add(light(C.amber, 22, 0, 4.2, 3, 8));
    return (t, l, k) => {
      const flat = !!o.flat, per = 1.5, ph = flat ? 0 : (l % per) / per, n = flat ? 0 : Math.floor(l / per);
      c.visible = !flat; c.userData.fold(seg(ph, .05, .75)); c.position.x = lerp(0, 2.4, io(seg(ph, .86, 1)));
      flats.forEach((f, i) => f.visible = flat && l > i * .07);
      piles.forEach((p, s) => p.forEach((b, i) => b.visible = !flat && i < 2 + Math.floor((n + 1 - s) / 2)));
      const w = Math.sin(ph * Math.PI * 2); L.userData.pose(-.55 - w * .22, -1.25 - w * .3); R.userData.pose(-.55 - w * .22, -1.25 - w * .3);
      bots.forEach((q, i) => q.userData.tick(t + i * .8, flat && l > 1 ? 'happy' : 'calm'));
      return flat ? mix([[1.2, 4.4, 10.4], [0, 2.5, 0]], [[-.5, 4, 11.2], [0, 2.6, 0]], io(k)) : mix([[-1.2, 4.9, 12.4], [0, 3.25, 0]], [[.8, 4.6, 11.4], [0, 3.15, 0]], io(k));
    };
  },
  laundry(g, o) {
    room(g, 0xffffff, v3(-3, 9, 7), v3(0, 2, 0), 70);
    const white = mat(0x7d8ab0, { roughness: .45, metalness: .3 }), trim = mat(0x8fa0c8, { metalness: .85, roughness: .25 });
    g.add(box(2.3, 2.6, 1.8, white, -.75, 1.3, -.5, .14), box(2.05, .34, .1, mat(0x141a2e), -.75, 2.3, .42, .03), box(.5, .12, .06, glow(C.ice, 2.4), -.35, 2.3, .49, .02));
    const drum = group(mesh(new THREE.CircleGeometry(.72, 40), mat(0x070a14))); const clothes = [C.red, C.mint, C.amber, C.ice, C.cream].map((c, i) => { const s = mesh(new THREE.TorusKnotGeometry(.17, .09, 48, 10, 2 + i % 2, 3), mat(c, { roughness: .9, metalness: 0 })); drum.add(s); return s; }); drum.position.set(-.75, 1.2, .44); g.add(drum, mesh(new THREE.TorusGeometry(.76, .1, 16, 56), trim, -.75, 1.2, .46));
    const bot = robot(C.mint); bot.position.set(1.35, 0, .5); bot.scale.setScalar(1.05); bot.rotation.y = -.5; g.add(bot, box(1.2, .6, 1, mat(0x4a5580), .55, .3, 1.9, .12));
    const fly = [0, 1, 2].map(i => { const s = mesh(new THREE.TorusKnotGeometry(.2, .11, 48, 10, 2 + i % 2, 3), mat([C.red, C.amber, C.ice][i], { roughness: .9, metalness: 0 })); g.add(s); return s; });
    g.add(light(C.mint, 9, 1, 3.6, 3, 8));
    return (t, l, k) => {
      clothes.forEach((s, i) => { const a = t * 3 + i * 1.26; s.position.set(Math.cos(a) * .42, Math.sin(a) * .42, .12); s.rotation.set(a, a * .7, 0); });
      fly.forEach((s, i) => { const q = (l * .7 + i / 3) % 1; s.position.set(lerp(.55, -.75, q), lerp(.8, 1.3, q) + Math.sin(q * Math.PI) * 1.7, lerp(1.9, .6, q)); s.rotation.set(q * 5, q * 3, 0); });
      bot.userData.tick(t, 'calm'); bot.userData.A.rotation.z = -1.3 - Math.sin(l * 4.4) * .5;
      return mix([[-1.4, 3.8, 12.6], [.1, 2.3, 0]], [[.6, 3.4, 11.6], [.1, 2.3, 0]], io(k));
    };
  },
  trials(g, o) {
    room(g, 0xffffff, v3(2, 9, 8), v3(0, 2.5, 0), 120);
    const r = K.rng(21), order = Array.from({ length: 96 }, (_, i) => i).map(i => [r(), i]).sort((a, b) => a[0] - b[0]).map(q => q[1]), win = new Set(order.slice(0, 52));
    const tiles = Array.from({ length: 96 }, (_, i) => { const m = mat(0x26325c, { metalness: .5, roughness: .35, emissive: 0x000000 }), q = box(.3, .3, .16, m, (i % 8 - 3.5) * .37, 3.95 - Math.floor(i / 8) * .33, 0, .05); g.add(q); return q; });
    const num = text3d('54%', C.mint, 1.25, .26); num.position.set(0, 4.75, .2); g.add(num); g.add(light(C.ice, 18, 0, 3, 3, 9));
    const t0 = o.on[0], t1 = o.on[1];
    return (t, l, k) => {
      tiles.forEach((q, i) => { const a = t0 + .15 + order.indexOf(i) * .022, f = seg(t, a, a + .3), ok = win.has(i); q.rotation.y = f * Math.PI * 2; if (f > .5) { q.material.color.setHex(ok ? C.mint : C.red); q.material.emissive.setHex(ok ? C.mint : C.red); q.material.emissiveIntensity = ok ? .75 : .45; } else { q.material.color.setHex(0x26325c); q.material.emissiveIntensity = 0; } });
      num.visible = t >= t1; num.scale.setScalar(Math.max(.001, back(seg(t, t1, t1 + .35)))); num.rotation.y = Math.sin(t) * .14;
      return mix([[-.9, 3.6, 12.6], [0, 3.1, 0]], [[.7, 3.3, 11.8], [0, 3.05, 0]], io(k));
    };
  }
};
