// The group's logos as solid cut-outs: silver sides, glossy printed face. renderAt(film second) -> PNG with alpha.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const c01 = (x) => Math.min(1, Math.max(0, x)), out = (x) => (x = c01(x), x >= 1 ? 1 : 1 - Math.pow(2, -9 * x)), io = (x) => (x = c01(x), x * x * (3 - 2 * x));
const W = 900, H = 640, R = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true }); R.setPixelRatio(2); R.setSize(W, H); document.body.appendChild(R.domElement);
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, W / H, 1, 100); cam.position.set(0, 0, 13.4);
scene.environment = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .03).texture; scene.environmentIntensity = .5;
const key = new THREE.DirectionalLight(0xffffff, 1.5); key.position.set(-4, 6, 8); scene.add(key); const rim = new THREE.DirectionalLight(0xaebcff, 2.2); rim.position.set(6, 2, 2); scene.add(rim);
const sweep = new THREE.PointLight(0xffffff, 0, 5, 1.2); scene.add(sweep);
const L = [], D = 165; let A, Z;   // timing and grid come from DATA_DIR/conf.json
const load = async () => { const J = await (await fetch('/d/logos.json')).json(), cf = await (await fetch('/d/conf.json')).json(), rows = cf.rows; let n = 0; A = cf.in; Z = cf.out;
  for (let r = 0; r < 3; r++) for (let c = 0; c < rows[r]; c++, n++) { const l = J[n], k = Math.min(cf.w / l.w, cf.h / l.h), g = new THREE.Group(), v = (p) => new THREE.Vector2(p[0] - l.w / 2, l.h / 2 - p[1]);
    const shapes = l.s.map(([o, hs]) => { const s = new THREE.Shape(o.map(v)); s.holes = hs.map((q) => new THREE.Path(q.map(v))); return s; });
    const geo = new THREE.ExtrudeGeometry(shapes, { depth: D, bevelEnabled: true, bevelThickness: 9, bevelSize: 6, bevelOffset: -5, bevelSegments: 4, curveSegments: 4 }); geo.translate(0, 0, -D / 2);
    const mk = (o) => new THREE.MeshPhysicalMaterial({ transparent: true, ...o }), face = mk({ color: 0xd9def2, metalness: .3, roughness: .3, clearcoat: .6 }), side = mk({ color: 0xa3afe6, metalness: .8, roughness: .28 });
    const t = await new THREE.TextureLoader().loadAsync('/d/' + l.f); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16;
    const print = mk({ map: t, color: 0xe4e4e4, metalness: 0, roughness: .5, clearcoat: .55, clearcoatRoughness: .2, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false });
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(l.w, l.h), print); pl.position.z = D / 2 + 10.5; pl.renderOrder = 2;
    g.add(new THREE.Mesh(geo, [face, side]), pl); g.scale.setScalar(k); scene.add(g);
    L.push({ g, k, m: [face, side, print], x: (c - (rows[r] - 1) / 2) * cf.dx, y: cf.y - r * cf.dy, d: (c + r) * .055 }); }
  window.info = L.length; window.ready = 1; };
window.renderAt = (t) => { const s = t - A; sweep.position.set(-6 + s * 7.2, 1.4 - s * .8, 1.7); sweep.intensity = 9 * io(s / .4);
  L.forEach((l) => { const u = s - l.d, e = out(u / 1.05), x = io((t - Z - l.d * .3) / .26); l.g.visible = u > 0 && x < 1; if (!l.g.visible) return;
    l.g.rotation.set(.16 + (1 - e) * .35, -.62 - (1 - e) * 1.5 + Math.max(0, u) * .42 + x * .7, 0); l.g.scale.setScalar(l.k * (.6 + .4 * e) * (1 - .12 * x)); l.g.position.set(l.x, l.y - (1 - e) * .6, (1 - e) * -1.5);
    const a = io(u / .22) * (1 - x); l.m.forEach((m) => { m.opacity = a; }); });
  R.render(scene, cam); return R.domElement.toDataURL('image/png').slice(22); };
load();
