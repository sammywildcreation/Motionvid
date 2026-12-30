import * as K from '/seacof-kit3d/kit.js';
export default async (W, H) => { await K.loadBase(); const { THREE, C } = K, { r, s, cam, aim } = K.studio(W, H); s.background = new THREE.Color(C.cream);
  const f = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), K.std({ color: C.cream, roughness: 0.95 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; s.add(f);
  const put = (o, x, z, ry = 0) => { o.position.x += x; o.position.z += z; o.rotation.y = ry; s.add(o); };
  put(K.carton(3, 2.4, 2.2, { k: 'a', face: (g, w, h, sd) => { if (sd === 'front') K.shipLabel(g, w * 0.55, h * 0.28, w * 0.34); } }), -1.9, -2, 0.3); put(K.mailer(1.7, 2.3, 0.5), 1.4, -1.6, -0.2); put(K.bag(1.8, 2.3, 1), -2.2, 1.1, 0.25); put(K.bag(1.5, 2, 0.9, { col: C.white, k: 'w', face: (g, w, h) => K.mark(g, w / 2, h * 0.5, h * 0.3, C.teal) }), 2.9, 0.2, -0.3);
  put(K.cup(0.5, 1.5, { sleeve: 1 }), 0.1, 1.4); put(K.foodbox(1.6, 0.9, 1.3), 1.5, 1.6, -0.35); put(K.tape(0.55, 0.5), -0.3, 2.9, 0.6); put(K.bubbleRoll(0.7, 2.2), 0.2, -0.3);
  const ph = K.phone(1.6); ph.userData.g.fillStyle = '#fff'; ph.userData.g.fillRect(0, 0, 1170, 2532); K.logo(ph.userData.g, 585, 500, 800); put(ph, 2.6, 2.9, -0.3);
  return { dur: 1, canvas: r.domElement, draw(t) { cam.position.set(3, 7.5, 16); cam.lookAt(0.3, 0.9, 0); aim(0, 0, 0, 6); r.render(s, cam); } }; };
