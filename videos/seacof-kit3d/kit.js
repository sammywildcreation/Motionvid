// Shared 3D packaging kit for the Seacof films. Units: 1 = about 10 cm.
import * as THREE from 'three';
import { RoundedBoxGeometry } from './lib/RoundedBoxGeometry.js';
export { THREE, RoundedBoxGeometry };
export const C = { navy: '#0b2550', teal: '#087c74', yellow: '#f7c744', cream: '#f4f1ea', kraft: '#cda67c', white: '#fbfaf7' };
export const rng = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const ease = {
  io: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2), o: (x) => 1 - Math.pow(1 - x, 3), o5: (x) => 1 - Math.pow(1 - x, 5), i: (x) => x * x * x,
  sine: (x) => 0.5 - 0.5 * Math.cos(Math.PI * x), back: (x) => 1 + 2.7 * Math.pow(x - 1, 3) + 1.7 * Math.pow(x - 1, 2),
};
export const mix = (a, b, k) => a + (b - a) * k;
const S = [
  'M0 7.43511L15.3982 0.355469L28.8496 9.55901L16.9204 14.5148L0 7.43511Z', 'M18.4071 1.06343L19.6106 0.355469L35.0089 7.54131L30.0177 9.38202L18.4071 1.06343Z',
  'M19.2212 15.2193L35.3982 8.84766V21.591C34.3363 19.1131 32.5664 17.8742 29.7345 17.1662L19.2212 15.2193Z',
  'M0 9.09766L25.7699 19.2569C31.9292 20.7791 35.3982 23.08 35.3982 26.9384C35.3982 30.018 33.4867 32.3189 31.1504 33.487L17.3097 39.8587L13.6991 38.4782L25.3805 31.5755C27.3274 30.4074 26.5487 28.4959 24.2478 27.7171L4.24779 20.7791C1.52212 19.6109 0 17.6994 0 14.6198V9.09766Z',
  'M0 20L22.6549 29.2389C23.5398 29.6637 23.7168 30.1593 23.0089 30.6195L11.3274 37.5221L0.778761 32.4956L0 31.5398V20Z'];
// S mark centred on x,y with height h
export function mark(g, x, y, h, col) { const k = h / 40; g.save(); g.translate(x - 17.7 * k, y - 20 * k); g.scale(k, k); g.fillStyle = col; S.forEach((p) => g.fill(new Path2D(p))); g.restore(); }
let logoImg = {};
export async function loadBase(root = '/seacof-kit3d/') {
  const f = [['Archivo', 900, 'archivo-latin-900-normal'], ['Archivo', 800, 'archivo-latin-800-normal'], ['DM Sans', 500, 'dm-sans-latin-500-normal'], ['DM Sans', 600, 'dm-sans-latin-600-normal']];
  for (const [n, w, u] of f) { const ff = new FontFace(n, `url(${root}fonts/${u}.woff2)`, { weight: String(w) }); await ff.load(); document.fonts.add(ff); }
  const svg = await (await fetch(root + 'logo.svg')).text();
  for (const [k, col] of Object.entries({ navy: C.navy, white: '#ffffff' })) { const im = new Image(); im.src = 'data:image/svg+xml;base64,' + btoa(svg.replace('width="145" height="40"', 'width="1450" height="400"').replace('#0b2550', col)); await im.decode(); logoImg[k] = im; }
}
export const loadImg = async (u) => { const i = new Image(); i.src = u; await i.decode(); return i; };
export function logo(g, x, y, w, k = 'navy') { g.drawImage(logoImg[k], x - w / 2, y - w * 0.138, w, w * 0.2759); }
export function tex(w, h, fn, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
export function paperFill(g, w, h, col, seed = 5, amt = 0.07, flutes = false) {
  g.fillStyle = col; g.fillRect(0, 0, w, h); const r = rng(seed);
  if (flutes) for (let y = 0; y < h; y += 6) { g.fillStyle = `rgba(90,55,20,${0.02 + 0.025 * r()})`; g.fillRect(0, y, w, 2); }
  for (let i = 0; i < (w * h) / 260; i++) { const d = r() < 0.6; g.strokeStyle = d ? `rgba(80,48,18,${amt * r()})` : `rgba(255,240,215,${amt * 1.3 * r()})`; g.lineWidth = 0.6 + r(); const x = r() * w, y = r() * h, a = r() * 6.3, l = 3 + r() * 11; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
}
export const text = (g, s, x, y, px, col, o = {}) => { g.font = `${o.w || 900} ${px}px ${o.f || 'Archivo'}`; g.fillStyle = col; g.textAlign = o.a || 'center'; g.textBaseline = 'middle'; if ('letterSpacing' in g) g.letterSpacing = (o.ls || 0) + 'px'; g.fillText(s, x, y); };
export const std = (o) => new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.82, metalness: 0 }, o));

let noiseT; const bump = () => (noiseT ||= tex(256, 256, (g, w, h) => paperFill(g, w, h, '#808080', 9, 0.5), false));
const cache = {}; const memo = (k, f) => (cache[k] ||= f());
export const kraftMat = (col = C.kraft) => memo('k' + col, () => std({ map: tex(512, 512, (g, w, h) => paperFill(g, w, h, col, 3, 0.09, true)), bumpMap: bump(), bumpScale: 0.35 }));

// ---- carton. face(g,w,h,side) can print on it; side: front, side, top
const TAPE = 'rgba(178,132,82,0.9)';
function cartonMats(o) {
  const key = 'c' + JSON.stringify([o.col, o.tape, o.label, o.k, o.w / o.h, o.d / o.w, o.d / o.h]);
  return memo(key, () => {
    const col = o.col || C.kraft, tape = o.tape || TAPE, R = 640, dim = (a, b) => (a > b ? [R, Math.max(64, Math.round((R * b) / a))] : [Math.max(64, Math.round((R * a) / b)), R]);
    const mk = (a, b, side) => std({ map: tex(...dim(a, b), (g, w, h) => {
      paperFill(g, w, h, col, side.length + 2, col === C.kraft ? 0.09 : 0.03, col === C.kraft);
      const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,.05)'); gr.addColorStop(1, 'rgba(40,20,0,.10)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      const px = w / a; // pixels per unit
      const tw = Math.min(0.5 * (o.tw || 1), a * 0.2, b * 0.3) * px;
      if (side === 'top' && o.tape !== null) { g.fillStyle = 'rgba(50,28,8,.45)'; g.fillRect(0, h / 2 - 1.5, w, 3); g.fillStyle = tape; g.fillRect(0, h / 2 - tw / 2, w, tw); g.fillStyle = 'rgba(255,255,255,.16)'; g.fillRect(0, h / 2 - tw * 0.36, w, tw * 0.13); }
      if (side === 'side' && o.tape !== null) { g.fillStyle = tape; g.fillRect(w / 2 - tw / 2, 0, tw, Math.min(h * 0.22, tw * 1.3)); g.fillStyle = 'rgba(50,28,8,.28)'; g.fillRect(0, 0, w, 1.5); }
      if (o.face) o.face(g, w, h, side);
    }), bumpMap: bump(), bumpScale: 0.35 });
    const s = mk(o.d, o.h, 'side'), t = mk(o.w, o.d, 'top'), f = mk(o.w, o.h, 'front');
    return [s, s, t, t, f, f];
  });
}
export function shipLabel(g, x, y, w) { // white parcel label with mark
  const h = w * 0.68; g.fillStyle = '#fffdf8'; g.fillRect(x, y, w, h); mark(g, x + w * 0.19, y + h * 0.36, h * 0.44, C.navy); g.fillStyle = '#1a2336';
  g.fillRect(x + w * 0.38, y + h * 0.18, w * 0.5, h * 0.07); g.fillRect(x + w * 0.38, y + h * 0.33, w * 0.36, h * 0.07); g.fillRect(x + w * 0.38, y + h * 0.48, w * 0.42, h * 0.07);
  let bx = x + w * 0.07; const r = rng(77); while (bx < x + w * 0.92) { const b = w * (0.006 + 0.014 * r()); g.fillRect(bx, y + h * 0.7, b, h * 0.22); bx += b + w * (0.006 + 0.012 * r()); }
}
export const shadowed = (m) => { m.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } }); return m; };
export function carton(w, h, d, o = {}) { const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 2, Math.min(w, h, d) * 0.025), cartonMats({ ...o, w, h, d, face: o.face, k: o.k })); m.position.y = h / 2; return shadowed(wrap(m)); }
export function wrap(...m) { const g = new THREE.Group(); m.forEach((x) => g.add(x)); return g; }
export const cartonGeoMat = (w, h, d, o = {}) => [new RoundedBoxGeometry(w, h, d, 1, Math.min(w, h, d) * 0.025), cartonMats({ ...o, w, h, d })];

// ---- open carton with four flaps; flap angle in radians (0 = upright, + = folded outwards)
export function openCarton(w, h, d, th, flap = 1.9, col = C.kraft) {
  const g = new THREE.Group(), m = kraftMat(col), B = (a, b, c, x, y, z, p = g) => { const q = new THREE.Mesh(new THREE.BoxGeometry(a, b, c), m); q.position.set(x, y, z); p.add(q); return q; };
  B(w, th, d, 0, th / 2, 0); B(w, h, th, 0, h / 2, d / 2); B(w, h, th, 0, h / 2, -d / 2); B(th, h, d, w / 2, h / 2, 0); B(th, h, d, -w / 2, h / 2, 0);
  const fl = (x, z, ax, s, a, b) => { const p = new THREE.Group(); p.position.set(x, h, z); B(a, d * 0.48, b, 0, d * 0.24, 0, p); p.rotation[ax] = s * flap; g.add(p); };
  fl(0, d / 2, 'x', 1, w * 0.99, th); fl(0, -d / 2, 'x', -1, w * 0.99, th); fl(w / 2, 0, 'z', -1, th, d * 0.99); fl(-w / 2, 0, 'z', 1, th, d * 0.99);
  return shadowed(g);
}
// ---- mailing bag: soft pillow
export function mailer(w, h, d, o = {}) {
  const geo = new THREE.BoxGeometry(w, h, 1, 22, 28, 2), p = geo.attributes.position, r = rng(o.seed || 11), ph = [r() * 6, r() * 6, r() * 6];
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) / (w / 2), y = p.getY(i) / (h / 2), z = p.getZ(i) * 2; const e = Math.sqrt(Math.max(0, (1 - x ** 4) * (1 - y ** 6))); const wr = 1 + 0.13 * Math.sin(x * 5 + y * 3 + ph[0]) * Math.sin(y * 7 + ph[1]) + 0.06 * Math.sin(x * 13 + ph[2]); p.setZ(i, z * (0.02 * w + (d / 2) * e * wr)); p.setX(i, (x * w * (1 - 0.02 * Math.sin(y * 9))) / 2); }
  geo.computeVertexNormals();
  const col = o.col || C.navy, dark = o.ink || (col === C.navy || col === C.teal ? '#ffffff' : C.navy);
  const map = memo('m' + col + (o.k || ''), () => tex(512, 680, (g, W, H) => { g.fillStyle = col; g.fillRect(0, 0, W, H); g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(0, H * 0.13, W, 3); g.fillStyle = 'rgba(255,255,255,.07)'; g.fillRect(0, 0, W, H * 0.13); if (o.face) o.face(g, W, H, 'front'); else shipLabel(g, W * 0.2, H * 0.36, W * 0.6); }));
  const m = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ map, roughness: 0.38, clearcoat: 0.35, clearcoatRoughness: 0.35 })); m.position.y = h / 2; return shadowed(wrap(m));
}
// ---- paper bag. handles: true for carrier; false = SOS with folded top
export function bag(w, h, d, o = {}) {
  const col = o.col || C.kraft, g = new THREE.Group(), geo = new THREE.BoxGeometry(w, h, d, 6, 12, 6), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i) / h + 0.5, z = p.getZ(i); const side = Math.abs(Math.abs(x) - w / 2) < 1e-4; const k = clamp((y - 0.35) / 0.65); if (side) p.setX(i, x - Math.sign(x) * (1 - Math.abs(z) / (d / 2)) * 0.13 * w * k); p.setZ(i, z * (1 - 0.18 * k)); if (!side) p.setZ(i, p.getZ(i) + Math.sign(z) * 0.012 * w * Math.sin((x / w) * 9 + y * 7)); }
  geo.computeVertexNormals(); const kr = col === C.kraft;
  const mk = (a, b, s) => memo('b' + col + s + (o.k || '') + (a / b).toFixed(2), () => std({ map: tex(512, Math.round((512 * b) / a), (c, W, H) => { paperFill(c, W, H, col, 7, kr ? 0.07 : 0.02); if (s === 'side') { c.fillStyle = 'rgba(50,25,0,.13)'; c.fillRect(W / 2 - 2, 0, 4, H); } c.fillStyle = 'rgba(60,30,0,.10)'; c.fillRect(0, H * 0.86, W, 2); if (o.face && s === 'front') o.face(c, W, H, 'front'); }), bumpMap: bump(), bumpScale: 0.35 }));
  const s = mk(d, h, 'side'), f = mk(w, h, 'front'), dark = std({ color: '#7d5a35' }); const m = new THREE.Mesh(geo, [s, s, dark, s, f, f]); m.position.y = h / 2; g.add(m);
  if (o.handles !== false) for (const z of [1, -1]) { const zz = z * d * 0.4, c = new THREE.CatmullRomCurve3([[-0.2, -0.06], [-0.19, 0.1], [-0.11, 0.2], [0, 0.225], [0.11, 0.2], [0.19, 0.1], [0.2, -0.06]].map(([a, b]) => new THREE.Vector3(a * w, h + b * w * 1.35, zz))); g.add(new THREE.Mesh(new THREE.TubeGeometry(c, 40, w * 0.017, 8), std({ color: o.handle || (kr ? '#b5854f' : col), roughness: 0.9 }))); }
  return shadowed(g);
}
// ---- paper cup with lid; h includes lid
export function cup(r, h, o = {}) {
  const g = new THREE.Group(), L = (pts, m, n = 56) => { const q = new THREE.Mesh(new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x * r, y * h)), n), m); g.add(q); return q; };
  const map = memo('cup' + (o.col || '') + (o.k || ''), () => tex(1024 * (o.res || 1), 512 * (o.res || 1), (c, W, H) => { paperFill(c, W, H, o.col || C.white, 4, 0.02); if (o.face) o.face(c, W, H, 'front'); }));
  const wall = L([[0.735, 0], [0.98, 0.9]], std({ map, roughness: 0.6 })); wall.rotation.y = -0.6; L([[0, 0.012], [0.7, 0.012], [0.71, 0], [0.735, 0]], std({ color: o.col || C.white }));
  if (o.sleeve) L([[0.81, 0.24], [0.835, 0.24], [0.945, 0.62], [0.92, 0.62]], kraftMat());
  L([[0.98, 0.885], [1.06, 0.885], [1.075, 0.905], [1.06, 0.925], [0.99, 0.93], [0.95, 0.985], [0.92, 1], [0.86, 1], [0.84, 0.975], [0, 0.975]], new THREE.MeshPhysicalMaterial({ color: o.lid || '#17181c', roughness: 0.42, clearcoat: 0.3 }));
  return shadowed(g);
}
// ---- takeaway box: tapered carton with folded lid
export function foodbox(w, h, d, o = {}) {
  const g = new THREE.Group(), geo = new THREE.BoxGeometry(w, h, d, 1, 1, 1), p = geo.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) < 0) { p.setX(i, p.getX(i) * 0.82); p.setZ(i, p.getZ(i) * 0.8); } geo.computeVertexNormals();
  const col = o.col || C.kraft, mk = (a, b, s) => memo('f' + col + s + (o.k || ''), () => std({ map: tex(512, Math.round((512 * b) / a), (c, W, H) => { paperFill(c, W, H, col, 8, col === C.kraft ? 0.08 : 0.02); if (o.face) o.face(c, W, H, s); }), bumpMap: bump(), bumpScale: 0.3 }));
  const s = mk(d, h, 'side'), t = mk(w, d, 'top'), f = mk(w, h, 'front'); const b = new THREE.Mesh(geo, [s, s, t, s, f, f]); b.position.y = h / 2; g.add(b);
  const lid = new THREE.Mesh(new RoundedBoxGeometry(w * 1.03, h * 0.07, d * 1.03, 2, h * 0.03), [s, s, t, t, s, s]); lid.position.y = h; g.add(lid);
  for (const z of [1, -1]) { const tab = new THREE.Mesh(new THREE.BoxGeometry(w * 0.42, h * 0.3, h * 0.03), kraftMat(col)); tab.position.set(0, h * 0.85, z * (d / 2 + h * 0.012)); tab.rotation.x = z * 0.1; g.add(tab); }
  return shadowed(g);
}
// ---- tape roll, axis along z, standing on its rim
export function tape(r, w, o = {}) {
  const g = new THREE.Group(), T = (rr, ri, m, ww) => { const b = ww * 0.03, P = [[ri, -ww / 2], [rr - b, -ww / 2], [rr, -ww / 2 + b], [rr, ww / 2 - b], [rr - b, ww / 2], [ri, ww / 2], [ri, -ww / 2]]; for (let i = 0; i < 6; i++) { const q = new THREE.Mesh(new THREE.LatheGeometry([P[i], P[i + 1]].map(([a, c]) => new THREE.Vector2(a, c)), 64), i === 2 || !m.map ? m : m.side0 || m); q.rotation.x = Math.PI / 2; q.position.y = r; g.add(q); } };
  const map = o.face ? memo('t' + o.k, () => { const t = tex(1024, 128, (c, W, H) => { c.fillStyle = o.col; c.fillRect(0, 0, W, H); o.face(c, W, H, 'front'); }); return t; }) : null;
  const M = (c, mp) => new THREE.MeshPhysicalMaterial({ color: c, map: mp, roughness: 0.32, clearcoat: 0.5, clearcoatRoughness: 0.25, side: 2 }), tm = M(map ? '#ffffff' : o.col || '#b98a55', map); if (map) tm.side0 = M(o.col, null); T(r, r * 0.66, tm, w); T(r * 0.665, r * 0.6, kraftMat('#d3ac78'), w * 1.01); return shadowed(g);
}
export function bubbleRoll(r, h) { // upright
  const map = memo('bub', () => tex(1024, 512, (g, W, H) => { g.fillStyle = '#6a6a6a'; g.fillRect(0, 0, W, H); for (let j = 0; j < 14; j++) for (let i = 0; i < 40; i++) { const x = (i + (j % 2) / 2) * 25.6 + 12, y = j * 36.6 + 18, q = g.createRadialGradient(x, y, 0, x, y, 12); q.addColorStop(0, '#fff'); q.addColorStop(0.7, '#ddd'); q.addColorStop(1, '#6a6a6a'); g.fillStyle = q; g.beginPath(); g.arc(x, y, 12, 0, 7); g.fill(); } }, false));
  const cp = std({ color: '#e6eef2', roughness: 0.5 }), m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 64), [new THREE.MeshPhysicalMaterial({ color: '#dfeaf0', bumpMap: map, bumpScale: 6, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.15 }), cp, cp]); const core = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.3, r * 0.3, 0.01, 40), std({ color: '#5b4226' })); core.position.y = h + 0.004; m.position.y = h / 2; return shadowed(wrap(m, core));
}
// soft contact shadow under an object
export function contact(w, d, a = 0.5) { const t = memo('contact', () => tex(128, 128, (g) => { const q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(20,12,4,1)'); q.addColorStop(0.45, 'rgba(20,12,4,.55)'); q.addColorStop(1, 'rgba(20,12,4,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); })); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: a, depthWrite: false, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.position.y = 0.006; m.renderOrder = 1; return m; }
// ---- phone standing upright, screen faces +z, screen is a live canvas
export function phone(h = 1.6) {
  const w = h * 0.485, g = new THREE.Group(), rr = (W, H, R) => { const s = new THREE.Shape(), x = -W / 2, y = -H / 2; s.moveTo(x + R, y); s.lineTo(x + W - R, y); s.absarc(x + W - R, y + R, R, -Math.PI / 2, 0); s.lineTo(x + W, y + H - R); s.absarc(x + W - R, y + H - R, R, 0, Math.PI / 2); s.lineTo(x + R, y + H); s.absarc(x + R, y + H - R, R, Math.PI / 2, Math.PI); s.lineTo(x, y + R); s.absarc(x + R, y + R, R, Math.PI, 1.5 * Math.PI); return s; };
  const dp = h * 0.045, bv = dp * 0.3, body = new THREE.Mesh(new THREE.ExtrudeGeometry(rr(w - bv * 2, h - bv * 2, h * 0.07), { depth: dp - bv * 2, bevelSize: bv, bevelThickness: bv, bevelSegments: 5, curveSegments: 14 }), new THREE.MeshPhysicalMaterial({ color: '#10141f', roughness: 0.25, metalness: 0.75, clearcoat: 1 }));
  body.position.z = -dp / 2 + bv; g.add(body);
  const cv = document.createElement('canvas'); cv.width = 1170; cv.height = 2532; const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const sw = w * 0.93, sh = h * 0.965, sg = new THREE.ShapeGeometry(rr(sw, sh, h * 0.06), 14), uv = sg.attributes.uv, ps = sg.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, ps.getX(i) / sw + 0.5, ps.getY(i) / sh + 0.5);
  const scr = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); scr.position.z = dp / 2 + 0.002 * h; g.add(scr);
  const out = wrap(g); g.position.y = h / 2; g.children.forEach((m) => (m.castShadow = true)); out.userData = { cv, g: cv.getContext('2d'), tex: t, inner: g, scr, w, h, d: dp }; return out;
}
export function pallet(w, d, t) { // timber base
  const g = new THREE.Group(), m = memo('wood', () => std({ map: tex(512, 128, (c, W, H) => { c.fillStyle = '#c9a676'; c.fillRect(0, 0, W, H); const r = rng(4); for (let i = 0; i < 60; i++) { c.strokeStyle = `rgba(95,60,25,${0.05 + 0.13 * r()})`; c.lineWidth = 1 + r() * 2; const y = r() * H; c.beginPath(); c.moveTo(0, y); c.bezierCurveTo(W * 0.3, y + 8 * r(), W * 0.6, y - 8 * r(), W, y + 4 * r()); c.stroke(); } }) }));
  const B = (a, b, c, x, y, z) => { const q = new THREE.Mesh(new THREE.BoxGeometry(a, b, c), m); q.position.set(x, y, z); g.add(q); };
  for (let i = 0; i < 6; i++) B(w, t * 0.2, d * 0.13, 0, t * 0.9, -d / 2 + d * 0.065 + (i * d * 0.87) / 5); for (const x of [-1, 0, 1]) B(w * 0.09, t * 0.62, d, x * w * 0.45, t * 0.48, 0); return shadowed(g);
}
// ---- studio
export function studio(W, H, o = {}) {
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setPixelRatio(1); r.setSize(W, H, false); document.body.append(r.domElement); r.domElement.style.cssText = 'display:block;width:540px';
  r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = o.exposure || 1;
  const s = new THREE.Scene(), e = new THREE.Scene(), box = (x, y, z, a, b, k, col = '#fff') => { const m = new THREE.Mesh(new THREE.PlaneGeometry(a, b), new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); e.add(m); };
  e.background = new THREE.Color(o.env || '#b9bcc4'); box(0, 9, 0, 9, 9, 5); box(-9, 3, 3, 4, 9, 6, '#fff4e2'); box(9, 2, -2, 3, 9, 3, '#dfe9ff'); box(0, 2, 10, 8, 2, 2);
  { const fl = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({ color: '#8d8a84' })); fl.rotation.x = -Math.PI / 2; fl.position.y = -6; e.add(fl); }
  const p = new THREE.PMREMGenerator(r); s.environment = p.fromScene(e, 0.03).texture; s.environmentIntensity = o.envI ?? 0.34;
  const sun = new THREE.DirectionalLight(o.sun || '#fff0da', o.sunI ?? 2.35); sun.castShadow = true; sun.shadow.mapSize.set(o.sm || 2048, o.sm || 2048); sun.shadow.radius = o.soft || 5; sun.shadow.intensity = o.shI ?? 0.82; s.add(sun, sun.target);
  const aim = (x, y, z, R, dir = [-0.55, 1, 0.5]) => { const d = new THREE.Vector3(...dir).normalize().multiplyScalar(R * 3); sun.target.position.set(x, y, z); sun.position.set(x + d.x, y + d.y, z + d.z); Object.assign(sun.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: R * 0.05, far: R * 7 }); sun.shadow.normalBias = R * 0.0022; sun.shadow.bias = -0.0004; sun.shadow.camera.updateProjectionMatrix(); };
  const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 400);
  return { r, s, cam, sun, aim };
}
