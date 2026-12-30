// One Tap: a tap on the real store tips the phone into a growing chain of packaging. 2D rigid topple sim, baked at load.
import * as K from '/seacof-kit3d/kit.js';
export const TAP = 1.75;
export default async (W, H) => {
  await K.loadBase(); const { THREE, C, ease, seg, mix, clamp } = K, U = '/seacof-onetap/ui/';
  const [full, btn, added] = await Promise.all(['prod-full.jpg', 'prod-btn.jpg', 'prod-added.jpg'].map((f) => K.loadImg(U + f)));
  const { r, s, cam, aim } = K.studio(W, H, { sm: 2048 }); s.background = new THREE.Color(C.cream);
  // ---- prints (all on the broad faces)
  const lab = (x, y, w) => (g, W, H, sd) => sd === 'front' && K.shipLabel(g, W * x, H * y, W * w);
  const big = (col, h = 0.42, y = 0.5) => (g, W, H, sd) => sd === 'front' && K.mark(g, W / 2, H * y, Math.min(H, W * 1.15) * h, col);
  const word = (col) => (g, W, H, sd) => { if (sd === 'front') K.mark(g, W / 2, H * 0.36, H * 0.26, col), K.text(g, 'FRAGILE', W / 2, H * 0.66, W * 0.13, col); };
  const patt = (bg, a, b) => (g, W, H, sd) => { if (sd !== 'front') return; const n = 4, q = W / n; for (let j = 0; j * q < H; j++) for (let i = 0; i < n; i++) { g.fillStyle = [bg, a, b][(i * 2 + j) % 3]; g.beginPath(); const x = i * q, y = j * q; if ((i + j) % 2) { g.moveTo(x, y); g.arc(x, y, q, 0, Math.PI / 2); } else { g.moveTo(x + q, y + q); g.arc(x + q, y + q, q, Math.PI, 1.5 * Math.PI); } g.fill(); } };
  const c = (h, d, w, o) => ({ h, d, w, m: () => K.carton(w, h, d, { tape: o.tape, ...o }) });
  const L = [
    { h: 1.6, d: 0.075, w: 0.78, phone: 1 },
    c(1.35, 0.26, 1.1, { k: 'a1', face: lab(0.42, 0.12, 0.5) }), { h: 1.55, d: 0.3, w: 1.2, m: () => K.mailer(1.2, 1.55, 0.34) }, c(1.7, 0.36, 1.35, { k: 'a2', col: C.white, tape: C.teal, face: big(C.teal) }),
    { h: 1.8, d: 0.34, w: 1.4, m: () => K.mailer(1.4, 1.8, 0.4, { col: C.white, k: 'mw', seed: 5, ink: C.navy, face: (g, W, H) => K.mark(g, W / 2, H * 0.55, H * 0.3, C.navy) }) }, c(1.95, 0.42, 1.5, { k: 'a3', face: lab(0.1, 0.1, 0.46) }),
    // kitchens
    { h: 1.9, d: 0.95, w: 1.0, cup: 1, m: () => K.cup(0.5, 1.9, { sleeve: 1 }) }, c(2.2, 0.34, 2.1, { k: 'p1', tape: null, face: (g, W, H, sd) => { if (sd === 'front') { g.strokeStyle = C.navy; g.lineWidth = W * 0.018; g.strokeRect(W * 0.06, H * 0.06, W * 0.88, H * 0.88); K.text(g, 'HOT', W / 2, H * 0.42, W * 0.27, C.navy); K.text(g, '& FRESH', W / 2, H * 0.63, W * 0.15, C.navy); } } }),
    { h: 2.35, d: 0.95, w: 1.75, m: () => K.bag(1.75, 2.35, 0.95, { handles: false, k: 'sos', face: big(C.navy, 0.36) }) }, { h: 2.3, d: 1.1, w: 1.2, cup: 1, m: () => K.cup(0.6, 2.3, { col: C.teal, k: 'ct', lid: '#fbfaf7', face: (g, W, H) => { for (let i = 0; i < 4; i++) K.mark(g, W * (0.125 + i * 0.25), H * 0.52, H * 0.34, '#fff'); } }) }, c(2.6, 0.38, 2.4, { k: 'p2', col: C.white, tape: null, face: patt(C.white, C.yellow, C.navy) }),
    // shops
    { h: 2.7, d: 1.0, w: 2.1, m: () => K.bag(2.1, 2.7, 1.0, { k: 'cb', face: big(C.teal, 0.4) }) }, { h: 2.9, d: 1.05, w: 2.2, m: () => K.bag(2.2, 2.9, 1.05, { col: C.white, k: 'cw', face: (g, W, H) => patt(C.white, C.teal, C.yellow)(g, W, H, 'front') }) }, { h: 3.1, d: 1.05, w: 2.4, m: () => K.bag(2.4, 3.1, 1.05, { col: C.navy, handle: '#f4f1ea', k: 'cn', face: big('#ffffff', 0.4) }) },
    // warehouse
    c(3.5, 0.9, 2.9, { k: 'w1', face: lab(0.5, 0.1, 0.42) }), c(4.0, 1.0, 3.2, { k: 'w2', face: word(C.navy) }), c(4.7, 1.1, 3.6, { k: 'w3', face: lab(0.08, 0.08, 0.44) }), c(5.6, 1.3, 4.2, { k: 'w4', col: C.white, tape: C.teal, face: big(C.teal, 0.5) }), c(6.8, 1.5, 4.9, { k: 'w5', face: word(C.navy) }),
    c(9.4, 1.7, 5.6, { k: 'giant', col: C.yellow, tape: null, face: (g, W, H, sd) => { if (sd === 'front') K.mark(g, W / 2, H * 0.47, W * 0.52, C.navy); } }),
  ];
  let x = 0; L.forEach((o, i) => { o.x = x + o.d; const n = L[i + 1]; if (n) x = o.x + 0.42 * Math.min(o.h, n.h) + (i === 0 ? 0.15 : 0); }); // o.x = front pivot
  // ---- sim
  const G = 14, dt = 1 / 480, N = Math.round(19 / dt), th = L.map(() => 0), om = L.map(() => 0), tr = L.map(() => new Float32Array(Math.round(19 * 60) + 2)), rest = L.map(() => 0), hit = [];
  const gap = (i) => { // penetration of i's leading edge into the back face of i+1 (rects in xy, pivots at front-bottom)
    const a = L[i], b = L[i + 1], ca = Math.cos(th[i]), sa = Math.sin(th[i]), cb = Math.cos(th[i + 1]), sb = Math.sin(th[i + 1]); let worst = -9;
    for (const f of [1, 0.75, 0.5, 0.25]) { const px = a.x + sa * a.h * f, py = ca * a.h * f, rx = px - b.x, ry = py, u = rx * cb - ry * sb, v = rx * sb + ry * cb; if (v < b.h && v > 0) worst = Math.max(worst, u + b.d); }
    { const qx = b.x - cb * b.d + sb * b.h, qy = sb * b.d + cb * b.h, rx = qx - a.x, u = rx * ca - qy * sa, v = rx * sa + qy * ca; if (v < a.h && v > 0) worst = Math.max(worst, -u); }
    return worst; };
  om[0] = 0;
  for (let k = 0, f = 0; k < N; k++) {
    const t = k * dt; if (Math.abs(t - TAP) < dt / 2) { om[0] = 1.5; }
    for (let i = 0; i < L.length; i++) if (om[i] > 0 || th[i] > 0) { const tip = Math.atan(L[i].d / L[i].h) * 0.35; om[i] += ((1.5 * G) / L[i].h) * Math.sin(Math.max(0.05, th[i] - tip)) * dt; om[i] *= 0.9996; th[i] += om[i] * dt; if (th[i] > Math.PI / 2) { th[i] = Math.PI / 2; if (om[i] > 0.3 && i === L.length - 1 && !hit.end) hit.end = t; om[i] *= -0.12; } }
    for (let q = 0; q < 3; q++) for (let i = 0; i < L.length - 1; i++) if (gap(i) > 0) { if (!hit[i + 1]) { hit[i + 1] = t; om[i + 1] = Math.max(om[i + 1], om[i] * (L[i].h / L[i + 1].h) * 0.62, 0.55); } const v = om[i + 1]; if (om[i + 1] < 0.02) om[i + 1] = Math.max(om[i + 1], 0.02); om[i] = Math.min(om[i], v * 0.9); let n = 0; while (gap(i) > 0 && n++ < 60) th[i] = Math.max(0, th[i] - 0.0015); }
    if (k % 8 === 0) { L.forEach((_, i) => (tr[i][f] = th[i])); f++; }
  }
  console.log('hits', JSON.stringify(hit.map((v) => +v.toFixed(2))), 'end', hit.end, 'x', L.map((o) => o.x.toFixed(1)).join(' '));
  const ang = (i, t) => { const f = clamp(t * 60, 0, tr[i].length - 3), a = Math.floor(f); return mix(tr[i][a], tr[i][a + 1], f - a); };
  // ---- build
  let ph; L.forEach((o) => { const p = new THREE.Group(), inn = o.phone ? (ph = K.phone(1.6)) : o.m(); inn.rotation.y = -Math.PI / 2; inn.position.x = -o.d / 2; p.position.x = o.x; p.add(inn); s.add(p); o.p = p; if (!o.phone) { const ct = K.contact(o.d * 2.1, o.w * 1.35, 0.5); ct.position.x = o.x - o.d / 2; s.add(ct); o.ct = ct; } });
  const last = L[L.length - 1], bx = [-60, (L[5].x + L[6].x - 1) / 2, (L[10].x + L[11].x - 1) / 2, (L[13].x + L[14].x - 0.9) / 2, last.x + 90], zc = [C.cream, C.yellow, C.teal, C.navy];
  const floorCol = { [C.cream]: '#f1ede4' };
  zc.forEach((col, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(bx[i + 1] - bx[i], 160), K.std({ color: floorCol[col] || col, roughness: 0.93 })); m.rotation.x = -Math.PI / 2; m.position.x = (bx[i] + bx[i + 1]) / 2; m.receiveShadow = true; s.add(m); });
  // set dressing behind the run
  const dress = (o, x, z, ry, w) => { o.position.x = x; o.position.z = z; o.rotation.y = ry; s.add(o); const ct = K.contact(w * 1.5, w * 1.5, 0.45); ct.position.x = x; ct.position.z = z; s.add(ct); };
  dress(K.tape(0.42, 0.4), 2.2, -1.9, 0.5, 0.9); dress(K.bubbleRoll(0.55, 1.7), 3.6, -2.4, 0, 1.1); dress(K.carton(1.5, 1.1, 1.1, { k: 'd1' }), 0.6, -2.6, 0.4, 1.6); dress(K.tape(0.36, 0.35, { col: C.teal }), 1.5, -1.5, -0.4, 0.8);
  const zx = (i, k) => mix(bx[i], bx[i + 1], k); dress(K.foodbox(1.7, 1, 1.4), zx(1, 0.2), -2.7, 0.3, 1.8); const fb = K.foodbox(1.5, 0.9, 1.2, { col: C.white, k: 'fw' }); dress(fb, zx(1, 0.5), -3, -0.3, 1.6); dress(K.cup(0.45, 1.5, { sleeve: 1 }), zx(1, 0.74), -2.5, 0, 0.9); dress(K.cup(0.45, 1.5, { col: C.navy, k: 'cn', lid: '#fbfaf7' }), zx(1, 0.9), -2.9, 0, 0.9);
  dress(K.bag(1.6, 2.1, 0.8), zx(2, 0.2), -3.4, 0.4, 1.7); dress(K.bag(1.9, 2.4, 0.9, { col: C.yellow, k: 'by', handle: C.navy }), zx(2, 0.62), -3.8, -0.25, 1.9);
  for (let i = 0; i < 3; i++) { const g = K.wrap(K.pallet(4.4, 4.4, 0.6)); for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) for (let q = 0; q < 3; q++) { const m = K.carton(2.1, 1.7, 2.1, { k: 'pl' + (q % 2), face: q % 2 ? lab(0.45, 0.2, 0.42) : null }); m.position.set((a - 0.5) * 2.16, 0.6 + q * 1.72, (b - 0.5) * 2.16); g.add(m); } dress(g, L[14].x + 1 + i * 7.5, -9.5, 0.12 * (i - 1), 5.2); }
  // ---- phone UI
  const u = ph.userData, ui = (t) => { const g = u.g, q = seg(t, 0.15, 1.15), y = mix(930, 2688, ease.io(q)); // page scrolls down to the button at y=2688 (896 css px)
    if (q < 1) { g.drawImage(full, 0, y, 1170, 2532, 0, 0, 1170, 2532); g.drawImage(btn, 0, 0, 1170, 165, 0, 0, 1170, 165); } else g.drawImage(t > TAP + 0.12 ? added : btn, 0, 0);
    const by = 1278 + (q < 1 ? 2688 - y : 0), pr = t > TAP - 0.05 && t < TAP + 0.12; if (by < 2600) { g.fillStyle = pr ? '#1b3d7c' : C.navy; g.beginPath(); g.roundRect(48, by, 1074, 144, 24); g.fill(); K.text(g, 'Add to basket', 585, by + 75, 52, '#fff', { f: 'DM Sans', w: 600 }); }
    const a = seg(t, 1.2, TAP - 0.02), z = t < TAP + 0.3; if (a > 0 && z) { const k = ease.io(a), px = mix(1010, 640, k), py = mix(2050, 1352, k), sc = pr ? 0.78 : 1; g.fillStyle = 'rgba(11,37,80,.30)'; g.beginPath(); g.arc(px, py, 92 * sc, 0, 7); g.fill(); g.lineWidth = 8; g.strokeStyle = 'rgba(255,255,255,.95)'; g.stroke(); }
    const rp = seg(t, TAP, TAP + 0.4); if (rp > 0 && rp < 1) { g.strokeStyle = `rgba(247,199,68,${1 - rp})`; g.lineWidth = 26 * (1 - rp) + 4; g.beginPath(); g.arc(640, 1352, 90 + 460 * ease.o(rp), 0, 7); g.stroke(); }
    u.tex.needsUpdate = true; };
  // ---- hero set for the end card, far away
  const HX = 600, hero = new THREE.Group(); hero.position.x = HX; s.add(hero); { const f = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), K.std({ color: C.navy, roughness: 0.9 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; hero.add(f); }
  const H2 = (o, x, y, z, ry, w) => { o.position.set(x, y, z); o.rotation.y = ry; hero.add(o); if (w) { const ct = K.contact(w * 1.5, w * 1.4, 0.6); ct.position.x = x; ct.position.z = z; hero.add(ct); } return o; };
  const HI = [H2(K.carton(3.4, 2.2, 2.4, { k: 'h1', face: lab(0.56, 0.3, 0.34) }), -0.5, 0, -1.6, 0.12, 3.4), H2(K.carton(2.4, 1.5, 1.9, { k: 'h2' }), -0.7, 2.2, -1.6, -0.1), H2(K.foodbox(1.5, 0.85, 1.2), -0.9, 3.7, -1.5, 0.25), H2(K.bag(1.7, 2.2, 0.9, { col: C.white, k: 'hb', face: big(C.teal, 0.42) }), 2.15, 0, -0.9, -0.3, 1.8), H2(K.mailer(1.3, 1.75, 0.45, { col: C.teal, k: 'ht' }), -2.75, 0, -0.5, 0.35, 1.4), H2(K.cup(0.42, 1.35, { sleeve: 1 }), 1.15, 0, 0.75, 0, 0.9), H2(K.tape(0.48, 0.42, { col: C.yellow }), -1.55, 0, 0.85, 0.5, 1)];
  const ph2 = K.phone(1.75); { const g = ph2.userData.g; g.drawImage(added, 0, 0); g.fillStyle = C.navy; g.beginPath(); g.roundRect(48, 1278, 1074, 144, 24); g.fill(); K.text(g, 'Add to basket', 585, 1353, 52, '#fff', { f: 'DM Sans', w: 600 }); } H2(ph2, -0.1, 0.02, 1.25, 0.08, 1); ph2.children[0].rotation.x = -0.12;
  // ---- camera path keyed on wavefront
  const front = (t) => { let f = 0; for (let i = 0; i < L.length; i++) { const a = hit[i] ?? TAP, b = hit[i + 1] ?? hit.end; if (t >= b) f = i + 1; else if (t >= a) { f = i + ease.sine(seg(t, a, b)); break; } } return Math.min(f, L.length - 1); };
  const smooth = (t) => { let a = 0; for (let k = -6; k <= 6; k++) a += front(t + k * 0.07); return a / 13; };
  const at = (f) => { const i = Math.min(Math.floor(f), L.length - 2), q = f - i; return [mix(L[i].x, L[i + 1].x, q), mix(L[i].h, L[i + 1].h, q)]; };
  const END = hit.end - 0.24, dur = Math.ceil((END + 6.6) * 10) / 10, v3 = (a) => new THREE.Vector3(...a);
  const meta = { hits: hit.map((v) => v), slam: END, dur }; window.meta = meta;
  const giantT = hit[L.length - 1], KF = (t) => {
    const [fx, fh] = at(Math.max(0, smooth(t) - 1.25)), k = fh / 1.6, ox = mix(-3.4, 4.6, ease.sine(seg(t, 4.2, 8.4))) + 0.35 * Math.sin(t * 0.9), a = seg(t, TAP + 0.15, TAP + 1.5), sw = 0;
    let P = v3([fx + ox * k, mix(3.6, 2.4, seg(t, 5, 9)) * k, (9.2 - 0.12 * ox * ox) * k + 0.8]), T = v3([fx + 0.42 * fh, 0.44 * fh, 0]);
    const p0 = v3([L[0].x - 0.075 - mix(5.1, 4.25, ease.o(seg(t, 0, TAP))), 1.02, 0.12]), t0 = v3([L[0].x, 0.95, 0]), e = ease.io(a); P = p0.lerp(P, e); T = t0.lerp(T, e);
    const e2 = ease.io(seg(t, giantT - 1.5, giantT + 0.5)); P.lerp(v3([last.x + 7.4, 1.15, 1.2]), e2); T.lerp(v3([last.x, mix(5.2, 4.2, seg(t, giantT, END)), 0]), e2);
    if (e2 > 0 && e2 < 1) P.z += Math.sin(e2 * Math.PI) * 9; return [P, T, mix(30, 52, e2)]; };
  const draw = (t) => {
    const end = t >= END + 0.12; hero.visible = end; L.forEach((o, i) => { o.p.visible = !end; const a = ang(i, t); o.p.rotation.z = -a; if (o.ct) o.ct.visible = a < 0.03; });
    if (!end) { ui(t); const j = seg(t, TAP, TAP + 0.12); ph.position.y = 0; const [P, T, fov] = KF(t); cam.fov = fov; cam.position.copy(P); cam.lookAt(T);
      let sh = 0; hit.forEach((h, i) => { if (i > 13 && t > h) sh += Math.exp(-(t - h) * 9) * 0.012 * L[i].h; }); cam.position.y += sh * Math.sin(t * 70); const [fx, fh] = at(smooth(t)); const e3 = ease.io(seg(t, giantT - 1.5, giantT + 0.3)); aim(fx + fh * 0.4, 0, 0, Math.max(4, fh * 3.1), [mix(-0.5, 1.1, e3), 1, mix(0.55, 0.7, e3)]); s.background.set(fx > bx[3] ? C.navy : fx > bx[2] ? C.teal : fx > bx[1] ? C.yellow : C.cream); }
    else { const q = t - END - 0.12; s.background.set(C.navy); HI.forEach((o, i) => { const d = [0, 0.16, 0.34, 0.24, 0.3, 0.44, 0.52][i], y0 = (o.userData.y0 ??= o.position.y), k = seg(q, d, d + 0.3), b = q - d - 0.3; o.position.y = y0 + 7 * (1 - k * k) + (b > 0 ? Math.abs(Math.sin(b * 11)) * 0.16 * Math.exp(-b * 9) : 0); o.visible = q > d - 0.02; }); { const k = seg(q, 0.62, 0.95); ph2.position.y = 0.02 + 5 * (1 - k * k); } cam.fov = 30; const a = 0.28 - 0.42 * ease.sine(seg(q, 0, 7)); const R = mix(24.5, 22.5, ease.o(seg(q, 0, 6))); cam.position.set(HX + Math.sin(a) * R, 5.4, Math.cos(a) * R); cam.lookAt(HX, 2.55, 0); aim(HX, 0, 0, 7, [-0.6, 1, 0.65]); }
    cam.updateProjectionMatrix(); r.render(s, cam); };
  return { dur, canvas: r.domElement, draw, meta };
};
