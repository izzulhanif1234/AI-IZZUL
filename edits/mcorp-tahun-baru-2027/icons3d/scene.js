// Glass icons (Phosphor, MIT) for the appreciation list. renderAt(film second) -> PNG with alpha.
import * as THREE from 'three';
import { SVGLoader } from 'three/addons/loaders/SVGLoader.js';
const c01 = (x) => Math.min(1, Math.max(0, x)), out = (x) => (x = c01(x), x >= 1 ? 1 : 1 - Math.pow(2, -9 * x)), io = (x) => (x = c01(x), x * x * (3 - 2 * x));
const W = 900, H = 640, R = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true }); R.setPixelRatio(2); R.setSize(W, H); document.body.appendChild(R.domElement);
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, W / H, 1, 100); cam.position.set(0, .5, 13.4); cam.lookAt(0, -.12, 0);
const glass = (side) => new THREE.ShaderMaterial({ side, transparent: true, depthWrite: false, uniforms: { uS: { value: -9 }, uA: { value: 1 }, uM: { value: 0 }, uB: { value: side === THREE.BackSide ? 1 : 0 } },
  vertexShader: `varying vec3 vN,vV,vL,vP; void main(){ vL=normal; vP=position; vec4 m=modelViewMatrix*vec4(position,1.); vN=normalize(normalMatrix*normal); vV=normalize(-m.xyz); gl_Position=projectionMatrix*m; }`,
  fragmentShader: `varying vec3 vN,vV,vL,vP; uniform float uS,uA,uM,uB;
  float box(vec3 r,vec2 c,vec2 s,float f){ vec2 d=abs(r.xy-c)-s; return (1.-smoothstep(-f,f,d.x))*(1.-smoothstep(-f,f,d.y)); }
  void main(){ vec3 n=normalize(vN)*(uB>.5?-1.:1.),v=normalize(vV),r=reflect(-v,n); float h=clamp(vP.y/3.4+.5,0.,1.), ff=pow(1.-abs(dot(n,v)),2.6), bev=1.-smoothstep(.86,.985,abs(vL.z));
    vec3 body=mix(vec3(.085,.125,.42),vec3(.50,.60,.98),pow(h,1.35)); float a=mix(.62,.80,h);
    float soft=box(r,vec2(-.35,.62),vec2(.42,.16),.13)*.55+box(r,vec2(.72,.1),vec2(.06,.6),.08)*.7;
    float edge=bev*mix(.22,1.,clamp(normalize(vL).y*.6+.45-normalize(vL).x*.18,0.,1.));
    float sw=exp(-pow((vP.x+vP.y*.45-uS)/.34,2.));
    vec3 col=body*(.72+.28*abs(n.z))+vec3(.80,.87,1.)*soft+vec3(.93,.96,1.)*edge*.95+vec3(.62,.72,1.)*ff*.5+vec3(1.)*sw*(.30+.5*bev);
    a=clamp(a+edge*.5+soft*.4+ff*.3+sw*.25,0.,1.); if(uB>.5){ col*=.55; a*=.45; }
    if(uM>.5){ a*=.26*pow(1.-h,2.6); } a*=uA; gl_FragColor=vec4(pow(col,vec3(.92)),a); }` });
const D = 34;
function icon(file, split) {
  const g = new THREE.Group(), up = [], paths = new SVGLoader().parse(file).paths; let shapes = paths.flatMap((p) => SVGLoader.createShapes(p)); const mats = [];
  const bb = new THREE.Box2(); shapes.forEach((s) => s.getPoints(12).forEach((p) => bb.expandByPoint(p))); const c = bb.getCenter(new THREE.Vector2()), k = 3.4 / Math.max(bb.max.y - bb.min.y, (bb.max.x - bb.min.x) / 1.32);
  shapes.forEach((s) => { const geo = new THREE.ExtrudeGeometry(s, { depth: D * .62, bevelEnabled: true, bevelThickness: 3.4, bevelSize: 2.2, bevelOffset: -1.6, bevelSegments: 7, curveSegments: 40 }); geo.translate(-c.x, -c.y, -D * .31); geo.scale(k, -k, k); // y flip turns the winding round
    const ix = geo.index, p = geo.attributes.position; if (!ix) for (let i = 0; i < p.count; i += 3) for (const at of [p, geo.attributes.normal, geo.attributes.uv]) { const a = [], z = at.itemSize; for (let q = 0; q < z; q++) { a[q] = at.array[(i + 1) * z + q]; at.array[(i + 1) * z + q] = at.array[(i + 2) * z + q]; at.array[(i + 2) * z + q] = a[q]; } }
    geo.computeVertexNormals(); geo.computeBoundingBox(); const part = new THREE.Group(); [THREE.BackSide, THREE.FrontSide].forEach((sd, o) => { const m = glass(sd), me = new THREE.Mesh(geo, m); me.renderOrder = o + 1; mats.push(m); part.add(me); });
    part.userData = { x: geo.boundingBox.getCenter(new THREE.Vector3()).x }; g.add(part); up.push(part); });
  const hh = (bb.max.y - bb.min.y) * k / 2; scene.add(g); return { g, up, mats, hh };
}
const T = [['people', 20.5, 23.45], ['buildings', 23.55, 25.3], ['handshake', 25.4, 99]], I = {};
const load = async () => { for (const [n, f] of [['people', 'users-three'], ['buildings', 'buildings'], ['handshake', 'handshake']]) I[n] = icon(await (await fetch(`/${f}-fill.svg`)).text()); window.info = Object.entries(I).map(([n, i]) => [n, i.up.length, i.hh]); window.ready = 1; };
window.renderAt = (t) => { T.forEach(([n, a, b]) => { const i = I[n], u = t - a, ex = io((t - b) / .28); i.g.visible = u >= 0 && ex < 1; if (!i.g.visible) return; const e = out(u / 1.25);
    i.g.rotation.set(.05 + (1 - e) * .25, -.40 - (1 - e) * 1.15 + Math.min(u, 4) * .055 + ex * .5, 0); i.g.scale.setScalar((.72 + .28 * e) * (1 - ex * .1)); i.g.position.set(0, (1 - e) * -.55, 0);
    i.up.forEach((p) => { const d = n === 'handshake' ? 0 : .1 * Math.abs(p.userData.x), q = out((u - d) / 1.1); p.position.set(0, (1 - q) * -1.1, (1 - q) * -.8); });
    const A = io(u / .32) * (1 - ex); i.mats.forEach((m) => { m.uniforms.uA.value = A; m.uniforms.uS.value = -4 + Math.max(0, u - .35) * (n === 'handshake' ? 4.2 : 5.2) - (u > 2.3 ? 0 : 0); }); });
  R.render(scene, cam); return R.domElement.toDataURL('image/png').slice(22); };
load();
