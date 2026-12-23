import * as THREE from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
const Q = new URLSearchParams(location.search), W = 1920, H = 1080, V = (...a) => new THREE.Vector3(...a);
const R = new THREE.WebGLRenderer({antialias: false, preserveDrawingBuffer: true}); R.setSize(W, H); document.body.prepend(R.domElement); R.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(45, W/H, .1, 5000), ui = document.getElementById('ui'); scene.background = new THREE.Color(0x01040c);
const tex = async (u, srgb = true) => { const t = await new THREE.TextureLoader().loadAsync(u); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const f32 = async u => new Float32Array(await (await fetch(u)).arrayBuffer());
const NOISE = `float h3(vec3 p){return fract(sin(dot(p,vec3(12.99,78.23,37.72)))*43758.5453);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float a=h3(vec3(i,0)),b=h3(vec3(i+vec2(1,0),0)),c=h3(vec3(i+vec2(0,1),0)),d=h3(vec3(i+vec2(1,1),0));return mix(mix(a,b,f.x),mix(c,d,f.x),f.y);}`;

// ---- LiDAR model (Melaka / HQ): points + invisible occluder + mirrored water reflection ----
async function lidar(name, {stride = 1, size = 1.5, gain = 1, fade = 420, water = null, lo = 0x0a3cff, hi = 0x7fd8ff, warm = 0, fill = 1, scan = 2} = {}) {
  const raw = await f32(`data/${name}.pts`), n = Math.floor(raw.length/4/stride), pos = new Float32Array(n*3), br = new Float32Array(n);
  for (let i = 0; i < n; i++) { const j = i*stride*4; pos.set([raw[j], raw[j+1], raw[j+2]], i*3); br[i] = raw[j+3]; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('b', new THREE.BufferAttribute(br, 1));
  const mk = mir => new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: {lo: {value: new THREE.Color(lo)}, hi: {value: new THREE.Color(hi)}, w: {value: water ?? 0}},
    vertexShader: `attribute float b;varying vec3 c;uniform vec3 lo,hi;uniform float w;${NOISE}
    void main(){vec3 p=position;float r=h3(p);float g=1.;${mir ? 'g=step(w,p.y)*.42;p.y=2.*w-p.y;p.x+=(n2(p.xz*vec2(.35,.9))-.5)*1.6;p.y-=.05;' : ''}
    vec4 m=modelViewMatrix*vec4(p,1.);float d=-m.z;m.xyz*=1.-min(.02,.05/d+.0012);gl_Position=projectionMatrix*m;gl_PointSize=clamp(${size.toFixed(2)}*60./d,1.,3.2);
    float near=smoothstep(.6,7.,d);float cov=clamp(45./d,.05,1.);float a=mix(b*.7,b,smoothstep(.4,.7,b))*g*near*exp(-d/${fade.toFixed(1)})*${gain.toFixed(2)}*mix(.3,1.,cov);
    vec3 k=mix(lo,hi,smoothstep(.2,.95,b));float ww=${warm.toFixed(2)}*step(.62,n2(position.xz*.11))*smoothstep(.6,.95,b);k=mix(k,vec3(1.,.62,.22),ww);c=k*a*(1.+2.2*step(.985,r));}`,
    fragmentShader: `varying vec3 c;void main(){vec2 q=gl_PointCoord-.5;float a=smoothstep(.5,.1,length(q));gl_FragColor=vec4(c*a,1.);}`});
  const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(await f32(`data/${name}.tri`), 3));
  const occ = new THREE.Mesh(tri, new THREE.ShaderMaterial({side: 2, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 6,
    vertexShader: 'varying vec3 w,v;void main(){w=position;vec4 m=modelViewMatrix*vec4(position,1.);v=m.xyz;gl_Position=projectionMatrix*m;}',
    fragmentShader: `varying vec3 w,v;${NOISE} void main(){vec3 n=normalize(cross(dFdx(w),dFdy(w)));if(dot(n,cameraPosition-w)<0.)n=-n;float d=length(v);float l=max(dot(n,normalize(vec3(-.55,.62,.56))),0.),rim=pow(1.-abs(dot(n,normalize(cameraPosition-w))),3.);
      float up=smoothstep(.8,.98,n.y),gnd=up*step(w.y,1.2);float sc=${scan.toFixed(2)};float f=w.y*sc,fw=fwidth(f);float ln=(1.-smoothstep(.0,1.4,abs(fract(f-.5)-.5)/max(fw,1e-4)))*(1.-smoothstep(.25,.6,fw))*(1.-up);
      vec2 q=w.xz*sc*.5,qf=fwidth(q),qa=abs(fract(q-.5)-.5)/max(qf,vec2(1e-4));float gr=(1.-smoothstep(0.,1.3,min(qa.x,qa.y)))*(1.-smoothstep(.2,.5,max(qf.x,qf.y)))*up;
      float g=.75+.5*n2(w.xz*.3+w.y*.4);vec3 c=vec3(.006,.03,.12)*(.35+1.7*l)*g*mix(1.,.28,gnd)+vec3(.02,.12,.42)*rim*.3*(1.-gnd)+vec3(.03,.16,.5)*(ln*.32+gr*.16);
      c*=${fill.toFixed(2)}*exp(-d/${(fade*1.6).toFixed(1)});gl_FragColor=vec4(c+vec3(.0006,.002,.008),1.);}`})); occ.frustumCulled = false; scene.add(occ);
  const P = new THREE.Points(g, mk(false)); P.frustumCulled = false; scene.add(P);
  if (water !== null) { const P2 = new THREE.Points(g, mk(true)); P2.frustumCulled = false; scene.add(P2); }
  return P;
}
function sky(top, low, glow = 0x000000, dir = [0, .05, -1], gs = 0) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(3000, 48, 32), new THREE.ShaderMaterial({side: 1, depthWrite: false, uniforms: {a: {value: new THREE.Color(top)}, b: {value: new THREE.Color(low)}, g: {value: new THREE.Color(glow)}, d: {value: V(...dir).normalize()}},
    vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 p;uniform vec3 a,b,g,d;${NOISE} void main(){vec3 n=normalize(p);float s=max(dot(n,d),0.);vec3 c=mix(b,a,smoothstep(-.02,.42,n.y));c+=g*(pow(s,6.)*.28+pow(s,40.)*.22)*${gs.toFixed(2)};float st=step(.9988,h3(floor(n*420.)))*smoothstep(.05,.4,n.y);c+=st*vec3(.35,.5,.8);gl_FragColor=vec4(c,1.);}`})); m.renderOrder = -10; scene.add(m);
}
// ---- real footage -> depth -> 3D: point cloud on one side of the scan line, true picture on the other ----
async function photo(name, {at = .55, slope = .28, dolly = 0, side = 0, zs = 1.5, real = 1, lift = 0} = {}) {
  const im = await tex(`photo/${name}.jpg`, false), map = await tex(`data/${name}.png`, false); map.colorSpace = THREE.NoColorSpace; const f = 1/Math.tan(cam.fov*Math.PI/360), asp = W/H;
  const u = {im: {value: im}, mp: {value: map}, at: {value: at}, sl: {value: slope}, f: {value: f}};
  const POS = `uniform sampler2D mp;uniform float at,sl,f;varying vec2 uvv;varying float s;${NOISE}
    vec3 place(vec2 q){float d=texture2D(mp,q).r;float z=1./(d*${zs.toFixed(2)}+.22);return vec3((q.x*2.-1.)*z*${asp.toFixed(5)}/f,(q.y*2.-1.)*z/f,-z);}
    float scan(vec2 q){return q.x+(q.y-.5)*sl-at+(n2(q*vec2(9.,14.))-.5)*.02;}`;
  const gm = new THREE.PlaneGeometry(1, 1, 960, 540), mesh = new THREE.Mesh(gm, new THREE.ShaderMaterial({uniforms: u, vertexShader: POS+`void main(){uvv=uv;s=scan(uv);gl_Position=projectionMatrix*modelViewMatrix*vec4(place(uv),1.);}`,
    fragmentShader: `uniform sampler2D im;varying vec2 uvv;varying float s;void main(){vec3 c=pow(texture2D(im,uvv).rgb,vec3(2.2))*${real.toFixed(2)};float k=smoothstep(-.004,.03,s);vec3 blue=vec3(.0008,.004,.018)+dot(c,vec3(.33))*vec3(.003,.022,.075);c=mix(blue,c,k);float e=exp(-abs(s)*420.)*1.8+exp(-abs(s)*60.)*.2;c+=vec3(.25,.65,1.)*e;gl_FragColor=vec4(c,1.);}`})); mesh.frustumCulled = false; scene.add(mesh);
  const N = 1500000, uv = new Float32Array(N*2), r = new Float32Array(N); let sd = 7; const rnd = () => (sd = (sd*16807)%2147483647)/2147483647; for (let i = 0; i < N; i++) { uv[i*2] = rnd(); uv[i*2+1] = rnd(); r[i] = rnd(); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N*3), 3)); g.setAttribute('q', new THREE.BufferAttribute(uv, 2)); g.setAttribute('r', new THREE.BufferAttribute(r, 1));
  const pts = new THREE.Points(g, new THREE.ShaderMaterial({uniforms: u, transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: `attribute vec2 q;attribute float r;varying vec3 c;`+POS+`
    void main(){uvv=q;s=scan(q);vec4 t=texture2D(mp,q);vec3 p=place(q);float off=smoothstep(.12,.0,-s);p+=(vec3(h3(vec3(q,1.)),h3(vec3(q,2.)),h3(vec3(q,3.)))-.5)*.0035*(1.+off*4.);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
    float e=smoothstep(.05,.62,t.g),l=t.b;float a=(.05+l*.16+e*1.15)*smoothstep(.004,-.01,s);float ln=smoothstep(.93,1.,sin(t.r*170.)*.5+.5);a+=ln*.10*smoothstep(.004,-.01,s);
    float sp=step(.9925,r);gl_PointSize=1.+step(.72,e*r+.2)*.9+sp*1.4;c=mix(vec3(.02,.16,1.),vec3(.32,.8,1.),clamp(e*.9+l*.25,0.,1.))*(a*.5+sp*.5*smoothstep(.004,-.01,s));}`,
    fragmentShader: `varying vec3 c;void main(){gl_FragColor=vec4(c*smoothstep(.55,.15,length(gl_PointCoord-.5)),1.);}`})); pts.frustumCulled = false; scene.add(pts); cam.position.set(side, lift, -dolly); cam.lookAt(side*.4, lift*.3, -3);
}
const look = (p, t, fov) => { cam.fov = fov; cam.position.set(...p); cam.lookAt(...t); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); };
const title = (n, k, h) => ui.innerHTML += `<div class=t><span class=n>${n}</span><span class=k>${k}</span><h1>${h}</h1></div>`;
const RW = z => { const y = -z; return 34*Math.sin(y/95)*Math.min(1, Math.max(0, y/60)); };
const logo3d = async () => { const l = new THREE.Mesh(new THREE.PlaneGeometry(7.6, 7.6*1659/2462), new THREE.MeshBasicMaterial({map: await tex('photo/logo.png'), transparent: true, toneMapped: false, color: 0xc8c8c8, side: 2})); l.position.set(0, 10.3, .3); scene.add(l); };
let bloom = [.45, .4, .35], grade = 1.0;
const shots = {
  async s1() { look([20, 58, 150], [34, 34, -150], 44); sky(0x01030a, 0x04173f, 0x1c6bff, [.05, .02, -1], .55); await lidar('city', {stride: 1, water: -1.6, gain: .85, fade: 210, warm: .5, fill: 2.4, scan: 1.2}); },
  async s2() { const z = -64; look([RW(z)+1.5, 4.4, z], [RW(-145)+6, 7.5, -145], 62); sky(0x01030a, 0x04173f, 0x1c6bff, [.2, .02, -1], .6); await lidar('city', {stride: 1, water: -1.6, gain: .9, fade: 150, warm: .6, fill: 2.4, scan: 1.2}); },
  async s3() { look([-23, 20, 40], [3, 8.6, -6], 42); sky(0x01030a, 0x041a48, 0x1c6bff, [.45, .0, -1], .6); await lidar('hq', {gain: 3.2, fade: 260, size: 1.8, fill: 1.15, scan: 3});
    const gr = new THREE.GridHelper(400, 160, 0x1a5cff, 0x0d3cb0); gr.position.y = .06; gr.material.transparent = true; gr.material.opacity = .16; gr.material.blending = 2; scene.add(gr); await logo3d(); bloom = [.32, .4, .86]; R.toneMapping = 0; },
  async s4() { look([0, 8, 54], [0, 14.4, 0], 42); sky(0x01030a, 0x03102c, 0x1c6bff, [0, .12, -1], .4); await lidar('hq', {gain: 1.2, fade: 200, size: 1.6, fill: .8, scan: 3});
    const P = [['01', 'FAIX', 'faix_arch'], ['02', 'MELAKA INLAND PORT', 'mip_gate'], ['03', 'MELAKA HALAL HUB 2.0', 'mhh_pecah'], ['04', 'GERMAN TECHNOLOGY PARK', 'gtp_ribbon'], ['05', 'MAYA RESORT, UMBAI', 'maya_aerial'], ['06', 'GEOPARK MELAKA', 'geo_aerial']];
    const XY = [[-25.5, 14.4], [-25, 26.4], [-8.4, 27.4], [8.4, 27.4], [25, 26.4], [25.5, 14.4]], src = V(0, 12.6, -.6);
    for (let i = 0; i < 6; i++) { const w = 14.2, h = w*9/16, c = V(XY[i][0], XY[i][1], 2), G = new THREE.Group(); G.position.copy(c); G.rotation.y = -XY[i][0]*.014;
      const t = await tex(`photo/${P[i][2]}.jpg`); G.add(new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({map: t, color: 0xd8d8d8, toneMapped: false}))); const b = new THREE.Mesh(new THREE.PlaneGeometry(w+.16, h+.16), new THREE.MeshBasicMaterial({color: 0x59b4ff})); b.position.z = -.03; G.add(b); scene.add(G);
      const e = c.clone().add(V(0, -h/2, -.2)), m = src.clone().lerp(e, .5).add(V(0, 2.4, -2)), cv = new THREE.QuadraticBezierCurve3(src, m, e); scene.add(new THREE.Mesh(new THREE.TubeGeometry(cv, 60, .035, 6), new THREE.MeshBasicMaterial({color: 0x3f9dff})));
      const pp = cv.getPoints(900), a = new Float32Array(pp.length*3); pp.forEach((p, j) => { const s = .28*Math.sin(j*12.9)*Math.sin(j/900*Math.PI); a.set([p.x+s, p.y+Math.cos(j*7.7)*.28*Math.sin(j/900*Math.PI), p.z], j*3); }); const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(a, 3)); scene.add(new THREE.Points(pg, new THREE.PointsMaterial({color: 0x6fc4ff, size: 1.6, sizeAttenuation: false, transparent: true, opacity: .8, blending: 2})));
      G.updateMatrixWorld(); const q = V(0, -h/2-.35, 0).applyMatrix4(G.matrixWorld).project(cam); ui.innerHTML += `<div class=lbl style="left:${(q.x+1)*960}px;top:${(1-q.y)*540}px"><b>${P[i][0]}</b>${P[i][1]}</div>`; }
    await logo3d(); bloom = [.35, .4, .92]; R.toneMapping = 0; },
  async s5() { cam.fov = 40; cam.updateProjectionMatrix(); await photo('mip_gate', {at: .6, slope: -.24}); title('02', 'PROJEK PEMBANGUNAN', 'MELAKA<br>INLAND PORT'); bloom = [.3, .35, .8]; R.toneMapping = 0; },
  async s6() { cam.fov = 40; cam.updateProjectionMatrix(); await photo('maya_aerial', {at: .55, slope: .3}); title('05', 'PROJEK PEMBANGUNAN', 'MAYA RESORT,<br>UMBAI'); bloom = [.3, .35, .8]; R.toneMapping = 0; },
  async s8() { cam.fov = 40; cam.updateProjectionMatrix(); await photo('faix_arch', {at: .5, slope: .25}); title('01', 'PROJEK PEMBANGUNAN', 'FAIX'); bloom = [.3, .35, .8]; R.toneMapping = 0; },
  async s7() { look([30, 88, 190], [30, 62, -150], 42); sky(0x02040f, 0x0a1c4a, 0xffa04a, [-.05, .0, -1], .35); await lidar('city', {stride: 1, water: -1.6, gain: .85, fade: 260, warm: 1, fill: 2.4, scan: 1.2}); ui.innerHTML = `<div class=end><img src=photo/logo.png><p>PENCAPAIAN UTAMA <b>2026</b></p></div>`; },
};
await document.fonts.load('900 20px M'); await shots[Q.get('s')](); cam.updateMatrixWorld();
const C = new EffectComposer(R, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4})); C.addPass(new RenderPass(scene, cam)); C.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), ...bloom)); C.addPass(new OutputPass());
C.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `uniform sampler2D tDiffuse;varying vec2 v;${NOISE} void main(){vec2 d=(v-.5)*vec2(1.1,1.);float r=dot(d,d);vec3 c=vec3(texture2D(tDiffuse,v+d*r*.004).r,texture2D(tDiffuse,v).g,texture2D(tDiffuse,v-d*r*.004).b);c*=1.-r*.75;c+=(h3(vec3(v*900.,1.))-.5)*.022;gl_FragColor=vec4(c,1.);}`}));
C.render(); await Promise.all([...document.images].map(i => i.decode())); document.title = 'ready';
