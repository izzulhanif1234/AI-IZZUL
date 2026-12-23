// MCORP intro & ending. One golden light carries the story: ship -> river -> MCORP -> projects, and back again.
// film.html?f=intro|ending ; window.draw(t) renders the frame at t seconds.
import * as THREE from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
const FILM = new URLSearchParams(location.search).get('f') || 'intro', W = 1920, H = 1080, V = (...a) => new THREE.Vector3(...a), $ = i => document.getElementById(i);
const R = new THREE.WebGLRenderer({antialias: false, preserveDrawingBuffer: true}); R.setSize(W, H); document.body.prepend(R.domElement); R.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, W/H, .5, 5000);
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lin = (t, a, b) => cl((t-a)/(b-a)), sm = (t, a, b) => { const x = lin(t, a, b); return x*x*(3-2*x); }, mix = (a, b, x) => a+(b-a)*x, out3 = x => 1-(1-x)**3, in3 = x => x**3;
const pulse = (t, a, d) => t < a ? 0 : Math.exp(-(t-a)/d);
const h1 = n => { const x = Math.sin(n*127.1+311.7)*43758.5453; return x-Math.floor(x); };
// smooth curve through [t, v0, v1, ...] keys (non-uniform Catmull-Rom)
function curve(K) { return t => { const n = K.length; if (t <= K[0][0]) return K[0].slice(1); if (t >= K[n-1][0]) return K[n-1].slice(1); let i = 0; while (t > K[i+1][0]) i++;
  const a = K[Math.max(0, i-1)], b = K[i], c = K[i+1], d = K[Math.min(n-1, i+2)], h = c[0]-b[0], u = (t-b[0])/h, u2 = u*u, u3 = u2*u;
  return b.slice(1).map((_, j) => { const k = j+1, m0 = i ? (c[k]-a[k])/(c[0]-a[0]) : (c[k]-b[k])/h*.6, m1 = i < n-2 ? (d[k]-b[k])/(d[0]-b[0]) : (c[k]-b[k])/h*.6; return (2*u3-3*u2+1)*b[k]+(u3-2*u2+u)*h*m0+(-2*u3+3*u2)*c[k]+(u3-u2)*h*m1; }); }; }
const tex = async (u, srgb = true) => { const t = await new THREE.TextureLoader().loadAsync(u); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
const f32 = async u => new Float32Array(await (await fetch(u)).arrayBuffer());
const HQ = V(0, 0, -675), LOGO = V(0, 10.3, -674.6), SEA = -1.6;
const U = {t: {value: 0}, dawn: {value: -1}, dk: {value: 0}, comet: {value: V(0, -99, 0)}, cg: {value: 0}, ring: {value: -99}, rk: {value: 0}, glow: {value: V(0, .03, -1).normalize()}, sky: {value: 0}};
const GL = `uniform float t,dawn,dk,cg,ring,rk,sky;uniform vec3 comet,glow;
float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float a=h3(vec3(i,1)),b=h3(vec3(i+vec2(1,0),1)),c=h3(vec3(i+vec2(0,1),1)),d=h3(vec3(i+vec2(1,1),1));return mix(mix(a,b,f.x),mix(c,d,f.x),f.y);}
vec3 SKY(vec3 n){float h=max(n.y,0.),s=max(dot(n,glow),0.);vec3 a=mix(vec3(.001,.004,.018),vec3(.008,.02,.075),sky),b=mix(vec3(.004,.028,.13),vec3(.62,.2,.055),sky),m=mix(vec3(.002,.012,.055),vec3(.12,.055,.13),sky);
 vec3 c=mix(b,m,smoothstep(0.,.16,h));c=mix(c,a,smoothstep(.1,.6,h));c+=mix(vec3(.02,.10,.42),vec3(1.1,.42,.10),sky)*(pow(s,7.)*.32+pow(s,60.)*.38);return c;}
vec3 SUN(vec3 n){return smoothstep(.3,.75,sky)*vec3(2.6,1.7,.75)*smoothstep(.99935,.9997,dot(n,glow));}
float DW(vec3 w){return dk*smoothstep(dawn+30.,dawn-90.,distance(w.xz,vec2(0.,-675.)));}
float RG(vec3 w){float d=distance(w.xz,vec2(0.,-675.))-ring;return rk*exp(-d*d*.012);}`;
const shared = {t: U.t, dawn: U.dawn, dk: U.dk, comet: U.comet, cg: U.cg, ring: U.ring, rk: U.rk, glow: U.glow, sky: U.sky};
const CAMW = V();
async function lidar(name, {size = 1.6, gain = 1, fade = 300, fill = 1, scan = 1.2, mode = 0, mirror = false, lod = 95, warm = .5} = {}) {
  const raw = await f32(`data/${name}.pts`), chunks = await (await fetch(`data/${name}.json`)).json(), ib = new THREE.InterleavedBuffer(raw, 4), G = new THREE.Group(), u = {...shared, F: {value: 1e6}, wd: {value: mode ? 9 : 90}};
  const FR = `uniform float F,wd;float FV(vec3 w){return ${mode ? 'w.y+length(w.xz-vec2(0.,-672.))*.11' : '-w.z+abs(w.x)*.12'};}`;
  const mk = mir => new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: u, vertexShader: `attribute vec4 d;varying vec3 c;${GL}${FR}
    void main(){vec3 p=(modelMatrix*vec4(d.xyz,1.)).xyz;float b=d.w,r=h3(d.xyz*7.),r2=h3(d.zxy*5.);float g=clamp((F-FV(p)+r*${mode ? '4.' : '34.'})/wd,0.,1.),q=1.-g;vec3 w0=p;
    p.y+=q*q*${mode ? '14.*(r2+.2)' : '(10.+46.*r2)'};p.xz+=vec2(sin(r*40.+t*2.+q*5.),cos(r2*40.+t*2.+q*5.))*q*q*${mode ? '5.' : '16.'};float on=step(.001,g);
    ${mir ? `on*=step(${SEA.toFixed(2)},p.y)*.4*exp(-p.y*.012);p.y=2.*${SEA.toFixed(2)}-p.y;p.x+=(n2(p.xz*vec2(.3,.8)+vec2(0.,t*1.3))-.5)*(1.2+.05*abs(p.y));` : ''}
    vec4 m=viewMatrix*vec4(p,1.);float D=-m.z;m.xyz*=1.-min(.02,.05/D+.0012);gl_Position=projectionMatrix*m;gl_PointSize=clamp(${size.toFixed(2)}*60./D,1.,3.4);
    float cov=clamp(45./D,.05,1.);float a=mix(b*.7,b,smoothstep(.4,.7,b))*smoothstep(1.,8.,D)*exp(-D/${fade.toFixed(1)})*${gain.toFixed(2)}*mix(.3,1.,cov)*on;a*=${mode ? '1.-.85*smoothstep(0.,.6,q)' : '1.+3.5*smoothstep(0.,.5,q)*step(.01,q)'};
    float dw=DW(w0),rg=RG(w0);vec3 lo=mix(vec3(.003,.045,1.),vec3(.75,.20,.03),dw),hi=mix(vec3(.21,.69,1.),vec3(1.,.66,.3),dw);vec3 k=mix(lo,hi,smoothstep(.2,.95,b));
    float ww=${warm.toFixed(2)}*step(.62,n2(w0.xz*.11+7.))*smoothstep(.6,.95,b);k=mix(k,vec3(1.,.55,.18),ww);float cd=distance(w0,comet);float cm=cg*exp(-cd*cd*.0011);k=mix(k,vec3(1.,.62,.2),clamp(cm*1.3+rg,0.,1.));
    c=k*a*(1.+1.6*step(.985,r)*(.6+.4*sin(t*5.+r2*30.))+cm*.5+rg*2.+dw*.25);}`, fragmentShader: `varying vec3 c;void main(){gl_FragColor=vec4(c*smoothstep(.5,.1,length(gl_PointCoord-.5)),1.);}`});
  const A = mk(false), B = mirror ? mk(true) : null, list = [];
  for (const [a, n, x, y, z] of chunks) { const g = new THREE.BufferGeometry(), at = new THREE.InterleavedBufferAttribute(ib, 4, a); at.offset = 0; g.setAttribute('d', new THREE.InterleavedBufferAttribute(ib, 4, 0)); g.setDrawRange(a, n); g.boundingSphere = new THREE.Sphere(V(x, 20, z), 75);
    for (const m of [A, B]) if (m) { const p = new THREE.Points(g, m); p.renderOrder = m === B ? 2 : 3; G.add(p); } list.push({g, a, n, c: V(x, y, z)}); }
  const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(await f32(`data/${name}.tri`), 3));
  const occ = new THREE.Mesh(tri, new THREE.ShaderMaterial({side: 2, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 6, uniforms: u, vertexShader: 'varying vec3 w,o;varying float D;void main(){o=position;vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;vec4 m=viewMatrix*q;D=-m.z;gl_Position=projectionMatrix*m;}',
    fragmentShader: `varying vec3 w,o;varying float D;${GL}${FR} void main(){float g=(F-FV(w))/wd;if(g<.25+.7*h3(floor(o*${mode ? '3.' : '1.4'})))discard;vec3 vv=normalize(cameraPosition-w),n=normalize(cross(dFdx(w),dFdy(w)));if(dot(n,vv)<0.)n=-n;
      float dw=DW(w),rg=RG(w);float l=max(dot(n,normalize(vec3(-.55,.62,.56))),0.),bk=max(dot(n,normalize(vec3(.25,.35,-.9))),0.),rim=pow(1.-abs(dot(n,vv)),3.);float up=smoothstep(.8,.98,n.y),gnd=up*step(w.y,1.2);
      float f=o.y*${scan.toFixed(2)},fw=fwidth(f);float ln=(1.-smoothstep(0.,1.4,abs(fract(f-.5)-.5)/max(fw,1e-4)))*(1.-smoothstep(.25,.6,fw))*(1.-up);vec2 q=o.xz*${(scan/2).toFixed(2)},qf=fwidth(q),qa=abs(fract(q-.5)-.5)/max(qf,vec2(1e-4));float gr=(1.-smoothstep(0.,1.3,min(qa.x,qa.y)))*(1.-smoothstep(.2,.5,max(qf.x,qf.y)))*up;
      float k=.75+.5*n2(w.xz*.3+w.y*.4);vec3 c=vec3(.006,.03,.12)*(.35+1.7*l)*k*mix(1.,.28,gnd)+vec3(.02,.12,.42)*rim*.3*(1.-gnd)+vec3(.03,.16,.5)*(ln*.32+gr*.16);
      vec3 y=vec3(.007,.014,.045)*(.5+l)*k*mix(1.,.55,gnd)+vec3(.55,.19,.045)*(bk*.2+up*.09*(1.-gnd)+gnd*.006)*k+vec3(.9,.36,.08)*(rim*.16*(1.-gnd)+ln*.06+gr*.035);c=mix(c,y,dw);
      float cd=distance(w,comet);c+=cg*vec3(1.,.36,.06)*(.26*exp(-cd*cd*.0035)+.07*exp(-cd*.035))*(.25+max(dot(n,normalize(comet-w)),0.));c+=rg*vec3(1.,.42,.1)*.22;
      c*=${fill.toFixed(2)}*exp(-D/${(fade*1.6).toFixed(1)});vec3 fog=SKY(normalize(vec3(-vv.x,.015,-vv.z)));c=mix(c,fog*.55,(1.-exp(-D/1100.))*.75);gl_FragColor=vec4(c+vec3(.0006,.002,.008),1.);}`}));
  occ.frustumCulled = false; occ.renderOrder = 0; G.add(occ); scene.add(G);
  return {G, u, update() { for (const k of list) { const d = Math.max(20, G.localToWorld(k.c.clone()).distanceTo(cam.position)-45); k.g.setDrawRange(k.a, Math.floor(k.n*Math.min(1, (lod/d)**1.35))); } }};
}
// sky + water
const skyM = new THREE.Mesh(new THREE.SphereGeometry(4000, 48, 32), new THREE.ShaderMaterial({side: 1, depthWrite: false, uniforms: shared, vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);}',
  fragmentShader: `varying vec3 p;${GL} void main(){vec3 n=normalize(p);vec3 c=SKY(n)+SUN(n);vec2 q=n.xz/(n.y+.22);float cd=n2(q*2.2+t*.012)*.5+n2(q*4.7-t*.02)*.28+n2(q*10.)*.16+n2(q*21.)*.08;cd=smoothstep(.5,.86,cd)*smoothstep(0.,.14,n.y);float s=max(dot(n,glow),0.);c=mix(c,mix(vec3(.004,.016,.06),vec3(.5,.17,.1)+vec3(.75,.3,.09)*pow(s,5.),sky),cd*mix(.5,.6,sky));
  vec3 k=floor(n*300.);float st=step(.9986,h3(k))*smoothstep(.05,.3,n.y)*(1.-cd)*(1.-sky);c+=st*vec3(.35,.5,.8)*(.6+.4*sin(t*3.+h3(k+3.)*20.));gl_FragColor=vec4(c,1.);}`})); skyM.renderOrder = -10; skyM.frustumCulled = false; scene.add(skyM);
const water = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000).rotateX(-Math.PI/2), new THREE.ShaderMaterial({uniforms: shared, vertexShader: 'varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',
  fragmentShader: `varying vec3 w;${GL} float H(vec2 p){return n2(p*.16+vec2(t*.35,t*.2))*1.5+n2(p*.55-vec2(t*.6,-t*.4))*.55+n2(p*1.7+vec2(t*1.1,t*.7))*.17;}
  void main(){vec3 v=w-cameraPosition;float D=length(v);v/=D;float e=.12+D*.004;float a=H(w.xz),b=H(w.xz+vec2(e,0.)),c0=H(w.xz+vec2(0.,e));float k=.24/(1.+D*.012);vec3 n=normalize(vec3((a-b)/e*k,1.,(a-c0)/e*k));vec3 r=reflect(v,n);r.y=abs(r.y);float fr=.03+.97*pow(1.-max(dot(-v,n),0.),5.);
  vec3 c=mix(vec3(.0015,.008,.03),vec3(.02,.02,.045),sky)+(SKY(r)+SUN(r))*fr;vec3 L=vec3(comet.x,comet.y+1.,comet.z)-w;float dl=length(L);c+=cg*vec3(1.,.5,.15)*(pow(max(dot(r,L/dl),0.),70.)*2.2*exp(-dl*.02)+.05*exp(-dl*dl*.004));c+=RG(w)*vec3(1.,.5,.15)*.4;c=mix(c,SKY(normalize(vec3(v.x,.015,v.z)))*.6,1.-exp(-D*D/360000.));gl_FragColor=vec4(c,1.);}`})); water.position.y = SEA; water.renderOrder = 1; scene.add(water);
// golden light: head + trail
const NT = 9000, tg = new THREE.BufferGeometry(), tp = new Float32Array(NT*3), ta = new Float32Array(NT*2); tg.setAttribute('position', new THREE.BufferAttribute(tp, 3)); tg.setAttribute('a', new THREE.BufferAttribute(ta, 2));
const trail = new THREE.Points(tg, new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: 2, uniforms: {}, vertexShader: 'attribute vec2 a;varying vec2 q;void main(){q=a;vec4 m=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=clamp(a.y*900./-m.z,1.,420.);q.x*=smoothstep(8.,48.,-m.z);}',
  fragmentShader: 'varying vec2 q;void main(){float d=length(gl_PointCoord-.5)*2.;float g=max(0.,1.-d);gl_FragColor=vec4(mix(vec3(1.,.42,.08),vec3(1.,.85,.55),g*g)*g*g*q.x,1.);}'})); trail.frustumCulled = false; trail.renderOrder = 5; scene.add(trail);
function light(paths, t) { // paths: [{p: t=>[x,y,z], a, b, w}]  visible between a and b
  let n = 0; const put = (x, y, z, i, s) => { if (n < NT) { tp[n*3] = x; tp[n*3+1] = y; tp[n*3+2] = z; ta[n*2] = i; ta[n*2+1] = s; n++; } };
  for (const q of paths) { if (t < q.a || t > q.b+1.6) continue; const w = q.w ?? 1, N = q.n ?? 1500, live = t <= q.b, tail = q.tail ?? 1.5;
    if (live) { const c = q.p(t); put(...c, 1.5*w, 5.2*w); put(...c, 5, 1.3*w); put(...c, .22*w, 20*w); }
    for (let i = 0; i < 260; i++) { const g = i/260*.34, b = t-g; if (b < q.a || b > q.b) continue; const c = q.p(b), f = 1-i/260; put(...c, .5*f*w, .85*w*f+.12); }
    for (let i = 0; i < N; i++) { const life = tail*(.35+.65*h1(i+9)), b = Math.floor((t-q.a)/life+h1(i))*life+q.a-h1(i)*life+h1(i+77)*0, g = t-b; if (b < q.a || b > q.b || g < 0 || g > life) continue; const c = q.p(b), f = 1-g/life, s = (.25+g*2.2)*w; put(c[0]+(h1(i+1)-.5)*s*2.4, c[1]+(h1(i+2)-.5)*s*2-g*g*.6, c[2]+(h1(i+3)-.5)*s*2.4, 1.3*f*(.5+h1(i+5)), .13*w*(1+h1(i+4))); } }
  tg.setDrawRange(0, n); tg.attributes.position.needsUpdate = true; tg.attributes.a.needsUpdate = true; }
// footage cards
const CARD = [['01', 'FAIX', 'faix_arch', 90], ['02', 'MELAKA INLAND PORT', 'mip_train', 110], ['03', 'MELAKA HALAL HUB 2.0', 'photo/mhh_pecah.jpg'], ['04', 'GERMAN TECHNOLOGY PARK', 'photo/gtp_ribbon.jpg'], ['05', 'MAYA RESORT, UMBAI', 'maya_aerial', 105], ['06', 'GEOPARK MELAKA', 'geo_boat', 110], ['', 'TVET MCORP', 'karn_crowd', 110]];
const cards = []; let pend = [];
async function mkCards(n) { for (let i = 0; i < n; i++) { const c = CARD[i], G = new THREE.Group(), m = new THREE.ShaderMaterial({transparent: true, side: 2, uniforms: {m: {value: c[3] ? null : await tex(c[2], false)}, o: {value: 1}, hot: {value: 0}, z: {value: 1}}, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform sampler2D m;uniform float o,hot,z;varying vec2 v;void main(){vec2 q=(v-.5)*z+.5;vec3 c=pow(texture2D(m,q).rgb,vec3(2.2));c=c*.62+c*c*.18;vec2 e=min(v,1.-v)*vec2(16.,9.);float b=1.-smoothstep(.05,.075,min(e.x,e.y));c=mix(c,mix(vec3(.3,.75,1.),vec3(1.,.6,.2),hot)*1.5,b);c=mix(c,vec3(2.6,1.3,.42),hot*hot);gl_FragColor=vec4(c,o);}`});
    const M = new THREE.Mesh(new THREE.PlaneGeometry(16, 9), m); M.renderOrder = 4; G.add(M); G.visible = false; scene.add(G); cards.push({G, m, c, cur: -1}); } }
const L = new THREE.ImageLoader();
function footage(k, t) { if (!k.c[3]) { k.m.uniforms.z.value = 1-.03*Math.max(0, t); return; } const f = 1+cl(Math.floor(t*30), 0, k.c[3]-1); if (f === k.cur) return; k.cur = f; pend.push(L.loadAsync(`footage/${k.c[2]}/${String(f).padStart(3, '0')}.jpg`).then(im => { k.m.uniforms.m.value?.dispose(); const x = new THREE.Texture(im); x.needsUpdate = true; k.m.uniforms.m.value = x; })); }
const label = (k, w, o) => { k.G.updateMatrixWorld(); const a = V(-8, -5, 0).applyMatrix4(k.G.matrixWorld), b = V(8, -5, 0).applyMatrix4(k.G.matrixWorld); if (a.clone().applyMatrix4(cam.matrixWorldInverse).z > -2 || b.clone().applyMatrix4(cam.matrixWorldInverse).z > -2) return ''; a.project(cam); b.project(cam); const x = (a.x+1)*960, y = (1-a.y)*540, X = (b.x+1)*960, Y = (1-b.y)*540, s = Math.hypot(X-x, Y-y); if (s < 90) return ''; return `<div class=lb style="left:${x}px;top:${y}px;font-size:${s*w}px;opacity:${o};transform:rotate(${Math.atan2(Y-y, X-x)}rad)">${k.c[0] ? `<b>${k.c[0]}</b>` : ''}${k.c[1]}</div>`; };
const story = (t, a, b, s, y = 905) => { if (t < a || t > b) return ''; const i = out3(lin(t, a, a+.8)), o = 1-sm(t, b-.5, b); return `<div class=st style="top:${y}px;opacity:${i*o};filter:blur(${(1-i)*14+(1-o)*8}px);letter-spacing:${.05-.045*i+.02*lin(t, a, b)}em">${s}</div>`; };
// logo on the building
const logoT = await tex('photo/logo.png', false), logo = new THREE.Mesh(new THREE.PlaneGeometry(7.6, 7.6*1659/2462), new THREE.ShaderMaterial({transparent: true, side: 2, uniforms: {m: {value: logoT}, on: {value: 0}, hot: {value: 0}}, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D m;uniform float on,hot;varying vec2 v;void main(){vec4 q=texture2D(m,v);vec3 c=pow(q.rgb,vec3(2.2));float l=dot(c,vec3(.33));vec3 off=vec3(.01,.06,.24)*(.4+l);gl_FragColor=vec4(mix(off,c*.6,on)+vec3(1.,.6,.25)*hot,q.a*(.55+.45*on));}'})); logo.position.copy(LOGO); logo.renderOrder = 4; scene.add(logo);
const cv = document.createElement('canvas'); cv.width = 2048; cv.height = 180; const cx = cv.getContext('2d'); await document.fonts.load('800 120px M'); cx.font = '800 138px M'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillStyle = '#fff'; cx.fillText('PERBADANAN MELAKA', 1024, 94);
const sign = new THREE.Mesh(new THREE.PlaneGeometry(15.4, 15.4*180/2048), new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(cv), transparent: true, color: 0x9fc4e8, opacity: 0})); sign.position.set(0, 6.62, -674.3); sign.renderOrder = 4; scene.add(sign);
const riv = y => 34*Math.sin(y/95)*cl(y/60);
const [city, hq, ship] = await Promise.all([lidar('city', {mirror: true, gain: .95, fade: 300, fill: 2.4, scan: 1.2}), lidar('hq', {mode: 1, gain: 1.25, fade: 420, size: 1.7, fill: 1.25, scan: 3, warm: .15, lod: 80}), lidar('ship', {mirror: true, gain: 1.3, fade: 420, size: 1.7, fill: 2.2, scan: 2, lod: 120, warm: .9})]);
hq.G.position.copy(HQ);
const BL = new UnrealBloomPass(new THREE.Vector2(W/2, H/2), 0.5, .5, .72), C = new EffectComposer(R, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 2})); C.addPass(new RenderPass(scene, cam));
// drop NaN / inf / firefly pixels, otherwise the bloom blows them up into white discs
C.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `uniform sampler2D tDiffuse;varying vec2 v;bool ok(vec3 c){return c.r>=0.&&c.g>=0.&&c.b>=0.&&c.r<200.&&c.g<200.&&c.b<200.;}
 void main(){vec3 c=texture2D(tDiffuse,v).rgb;if(!ok(c)){c=texture2D(tDiffuse,v+vec2(0.,4./1080.)).rgb;if(!ok(c))c=vec3(0.);}gl_FragColor=vec4(min(c,vec3(12.)),1.);}`})); C.addPass(BL);
const fin = new ShaderPass({uniforms: {tDiffuse: {value: null}, s: {value: 0}, t: U.t, c: {value: new THREE.Vector2(.5, .5)}}, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `uniform sampler2D tDiffuse;uniform float s,t;uniform vec2 c;varying vec2 v;float h(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
 void main(){vec2 d=(v-c)*smoothstep(.12,.75,length((v-c)*vec2(1.78,1.)));float r=dot(v-.5,v-.5);vec3 a=vec3(0.);float j=h(gl_FragCoord.xy)-.5;if(s>.001){for(int i=0;i<9;i++){a+=texture2D(tDiffuse,v-d*s*(float(i)+j)/9.).rgb;}a/=9.;}else a=vec3(texture2D(tDiffuse,v+(v-.5)*r*.004).r,texture2D(tDiffuse,v).g,texture2D(tDiffuse,v-(v-.5)*r*.004).b);a*=1.-r*.8;gl_FragColor=vec4(a,1.);}`}); C.addPass(fin); C.addPass(new OutputPass());
C.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}, t: U.t}, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `uniform sampler2D tDiffuse;uniform float t;varying vec2 v;float h(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}void main(){gl_FragColor=vec4(texture2D(tDiffuse,v).rgb+(h(gl_FragCoord.xy+fract(t*7.13)*619.)-.5)*.03,1.);}`}));
const setCam = (p, l, fov, roll = 0) => { cam.fov = fov; cam.up.set(Math.sin(roll), Math.cos(roll), 0); cam.position.set(...p); cam.lookAt(...l); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); };
const films = {};

// ================= INTRO (21.4 s) =================
films.intro = async () => {
  const T = {go: 3.55, drop: 14.0, fly: 15.85, beat: .924, end: 21.4}; await mkCards(6);
  const sy = curve([[0, -232], [T.go, -218], [22, -140]]), lamp = t => [1.5, 27.4+Math.sin(t*1.1)*.3, -sy(t)[0]];                       // ship sails north, light wakes at the mast
  const run = curve([[T.go, -214], [4.6, -130], [6, 20], [10.3, 530], [10.8, 598], [11.2, 637]]);                                          // comet's distance along the river
  const alt = curve([[T.go, 27.4], [4.5, 7], [5.6, 4.5], [7.2, 8.5], [8.3, 6], [9.4, 8.5], [10.3, 8], [10.8, 9], [11.2, 10]]);
  const spin = t => { const k = lin(t, 11.2, 13.45), a = Math.PI*.5+k*Math.PI*3.4, r = mix(38, 27, k), e = [Math.cos(a)*r, 10+k*21, -675+Math.sin(a)*r]; const q = in3(lin(t, 13.35, T.drop)); return [mix(e[0], 0, q), mix(e[1], 10.3, q), mix(e[2], -674, q)]; };
  const comet = t => { if (t < T.go) return lamp(t); if (t < 11.2) { const y = run(t)[0], k = sm(t, T.go, 4.7); return [mix(1.5, riv(y), k)+Math.sin(t*2.3)*2.2*k*(1-sm(t, 10.6, 11.2)), alt(t)[0], -y]; } return spin(t); };
  // project flight, rising over the building
  const D = V(0, .30, -1).normalize(), F0 = V(0, 46, -668), at = (i, sd, up = 0) => F0.clone().addScaledVector(D, 74+i*46).add(V(sd*17, up*1.5, 0));
  cards.forEach((k, i) => { const s = i % 2 ? 1 : -1; k.G.position.copy(at(i, s, i % 3-1)); k.G.scale.setScalar(1.6); k.G.rotation.set(.18, -s*.42, s*.02); k.s = s; });
  const beams = cards.map((k, i) => { const e = k.G.position, m = LOGO.clone().lerp(e, .35).add(V(k.s*18, 30, 0)), q = new THREE.QuadraticBezierCurve3(LOGO, m, e), a = T.drop+.05+i*.07, b = a+1.15+i*.16; return {a, b, w: .8, n: 700, tail: 1.8, p: t => q.getPoint(out3(lin(t, a, b))).toArray()}; });
  const lead = {a: T.fly-.3, b: 21.2, w: 1.1, n: 2600, tail: 1.3, p: t => { const u = (t-T.fly)/T.beat, q = F0.clone().addScaledVector(D, -46+u*46+22*(1-Math.exp(-Math.max(0, u)*2))+66), a = u*2.2, g = sm(t, T.fly-.3, T.fly+.9); return LOGO.clone().lerp(q.add(V(Math.sin(a)*8, 2+Math.cos(a)*5, 0)), g).toArray(); }};
  const cA = curve([[0, -44, 4.5, 262], [2, -34, 6, 258], [T.go, -17, 11, 264], [4.4, -4, 9.5, 205]]), lA = curve([[0, 0, 11, 206], [2, 1, 14, 200], [T.go, 1, 18, 175], [4.4, 2, 8, 90]]);
  const cC = curve([[11.0, -8, 10, -590], [12.0, -30, 9, -622], [13.2, -22, 13, -640], [T.drop, -7, 11.5, -646], [15.0, 0, 11, -650], [T.fly, 0, 12, -647]]), lC = curve([[11.0, 0, 9, -670], [12, 2, 12, -676], [13.2, 0, 14, -676], [T.drop, 0, 11.2, -675], [T.fly, 0, 11.6, -675]]);
  return t => {
    sign.material.opacity = sm(t, 12.6, 13.4);
    const c = comet(Math.min(t, T.drop)), y = -c[2]; let p, l, fov, roll = 0, sp = 0;
    { const a = cA(t), b = lA(t); p = a; l = b; fov = mix(42, 62, sm(t, 3.4, 4.8)); }
    if (t > 3.9) { const g = run(Math.min(t-.36, 11.2))[0], h = run(Math.min(t+.22, 11.2))[0], bp = [riv(g)*.86, alt(Math.max(T.go, t-.25))[0]+4.6, -g+6], bl = [riv(h), alt(t)[0]+1.5, -h-14], k = sm(t, 3.9, 4.9); p = p.map((v, i) => mix(v, bp[i], k)); l = l.map((v, i) => mix(v, bl[i], k)); const tt = Math.min(t, 11); roll = -(riv(run(tt+.35)[0])-2*riv(run(tt)[0])+riv(run(tt-.35)[0]))*.011*k*(1-sm(t, 10.4, 11.2)); fov = mix(fov, 74, k); sp = .045*k; }
    p = [p[0]-17*sm(t, 3.0, 3.8)*(1-sm(t, 4.6, 5.7)), p[1], p[2]];                                     // glide past the ship's side, not through the sails
    if (t > 10.7) { const k = sm(t, 10.7, 11.9), a = cC(t), b = lC(t); p = p.map((v, i) => mix(v, a[i], k)); l = l.map((v, i) => mix(v, b[i], k)); fov = mix(fov, mix(50, 40, sm(t, 12.5, 15)), k); sp *= 1-k; }
    if (t > T.drop) { const k = pulse(t, T.drop, .22); p = [p[0]+Math.sin(t*61)*.28*k, p[1]+Math.cos(t*53)*.28*k, p[2]]; sp += .10*k; }
    if (t > T.fly) { const u = (t-T.fly)/T.beat, k = sm(t, T.fly, T.fly+.95), s = -46+u*46+22*(1-Math.exp(-u*2)), q = F0.clone().addScaledVector(D, s), z = q.clone().addScaledVector(D, 60); const sway = Math.sin((u-.6)*Math.PI)*3.2; q.x -= sway*.6; z.x -= sway*1.6; p = p.map((v, i) => mix(v, [q.x, Math.max(q.y, 12+60*sm(t, T.fly, T.fly+1.0)), q.z][i], in3(k)*.5+k*.5)); l = l.map((v, i) => mix(v, z.getComponent(i), k)); fov = mix(fov, 62, k); roll = sway*.012*k; sp = .03*k+.08*pulse(t, T.fly, .4)+.35*in3(lin(t, 20.75, T.end)); }
    setCam(p, l, fov, roll); fin.uniforms.s.value = sp;
    ship.G.position.set(0, SEA-.7+Math.sin(t*1.3)*.25, -sy(t)[0]); ship.G.rotation.set(Math.sin(t*.9)*.025, Math.PI/2, Math.sin(t*1.1)*.018, 'YXZ'); ship.u.F.value = -200+520*0+sm(t, .1, 2.3)*130; ship.u.wd.value = 40; ship.G.visible = t < 9;
    city.u.F.value = mix(-60, 60, sm(t, 3.2, 4.6))+Math.max(0, y+30)*1.0+ (t > 4 ? 190*sm(t, 4, 5.6) : 0)+(t > 11 ? 900*sm(t, 11, 13) : 0); hq.u.F.value = -1+mix(0, 66, sm(t, 10.9, 13.7)**1.2); hq.G.visible = t > 9;
    U.comet.value.set(...c); U.cg.value = t < T.drop ? sm(t, 1.9, 3)*(1+.15*Math.sin(t*17)) : 1.4*pulse(t, T.drop, 1.2); U.ring.value = (t-T.drop)*260; U.rk.value = t > T.drop ? 1.3*Math.exp(-(t-T.drop)*1.1) : 0;
    logo.material.uniforms.on.value = sm(t, T.drop-.02, T.drop+.12); logo.material.uniforms.hot.value = 1.6*pulse(t, T.drop, .16); BL.strength = .5+.9*pulse(t, T.drop, .25);
    light([{p: comet, a: 2.0, b: T.drop, w: 1, n: 3200, tail: 1.9}, ...beams, lead], t);
    let h = story(t, .5, 3.35, 'Semuanya bermula di sebuah pelabuhan')+story(t, 4.9, 7.4, 'Sebuah sungai')+story(t, 7.7, 10.5, 'Sebuah bandar, satu warisan')+story(t, 11.2, 13.75, 'Hari ini, bab baharu dibina');
    cards.forEach((k, i) => { const a = T.drop+.6+i*.2, on = t > a; k.G.visible = on; if (!on) return; const near = T.fly+(i-.4)*T.beat; footage(k, Math.max(0, t-near)); k.m.uniforms.hot.value = 1-sm(t, a, a+.9); const d = k.G.position.distanceTo(cam.position); k.m.uniforms.o.value = sm(t, a, a+.3)*cl((d-9)/12); if (t > T.fly) h += label(k, .066, sm(d, 150, 70)*cl((d-24)/14)); });
    $('txt').innerHTML = h; $('fl').style.opacity = Math.max(.75*pulse(t, T.drop, .1), in3(lin(t, 20.85, T.end-.06))); $('bk').style.opacity = 1-sm(t, 0, .9);
  };
};

// ================= ENDING (16.7 s) =================
films.ending = async () => {
  const T = {hit: 5.55, up: 5.9, lock: 11.1, end: 16.7}; await mkCards(7);
  const XY = [[-24, 14.5], [-23.6, 25.6], [-12.4, 33.2], [0, 36], [12.4, 33.2], [23.6, 25.6], [24, 14.5]];
  cards.forEach((k, i) => { k.home = V(XY[i][0], XY[i][1], -668-Math.abs(XY[i][0])*-.12); k.G.rotation.set(.06, -XY[i][0]*.013, 0); k.go = 1.75+i*.462; });
  const back = cards.map((k, i) => { const m = k.home.clone().lerp(LOGO, .5).add(V(XY[i][0]*.25, 5, 9)), q = new THREE.QuadraticBezierCurve3(k.home, m, LOGO.clone().add(V(0, 0, 1))); k.q = q; return {a: k.go+.18, b: k.go+.92, w: .75, n: 900, tail: 1.2, p: t => q.getPoint(lin(t, k.go+.18, k.go+.92)**1.7).toArray()}; });
  const rise = {a: T.hit, b: 9.2, w: 1.7, n: 2600, tail: 2.2, p: t => { const k = lin(t, T.hit, 9.2); return [Math.sin(k*9)*6*(1-k), 10.3+260*k**1.8, -676-420*k**1.5]; }};
  const P = curve([[0, -9, 13.5, -607], [3, 1, 14.5, -613], [T.hit, 3, 13, -620], [6.8, 2, 28, -575], [8.3, 14, 74, -400], [9.8, 22, 74, -130], [11.2, 10, 38, 130], [12.8, 0, 13, 250], [T.end, -2, 11.5, 264]]), Lk = curve([[0, 0, 20.5, -670], [3, 0, 20.5, -670], [T.hit, 0, 13, -675], [6.8, 0, 22, -690], [8.3, 0, 18, -700], [9.8, 0, 14, -620], [11.2, 0, 24, -400], [12.8, 0, 38, -200], [T.end, 0, 39, -200]]);
  const sy = curve([[0, -165], [9.5, -168], [T.end, -196]]);
  hq.u.F.value = city.u.F.value = ship.u.F.value = 1e6;
  return t => {
    const p = P(t), l = Lk(t), k0 = pulse(t, T.hit, .22); setCam([p[0]+Math.sin(t*61)*.22*k0, p[1]+Math.cos(t*53)*.22*k0, p[2]], l, mix(mix(47, 60, sm(t, 6, 8.5)), 46, sm(t, 10, 13)), .05*Math.sin(sm(t, 6.5, 11)*Math.PI*2)); fin.uniforms.s.value = .028*sm(t, 6.6, 7.8)*(1-sm(t, 10, 12))+.09*k0;
    const d = sm(t, 6.2, 11.6); U.sky.value = d; U.dk.value = t > T.hit ? 1 : 0; U.dawn.value = -60+1250*sm(t, T.hit, 11.2); U.ring.value = -30+1250*sm(t, T.hit, 11.2); U.rk.value = t > T.hit ? .75*(1-sm(t, 8.5, 11)) : 0; U.glow.value.set(.0, mix(-.02, .055, sm(t, 6.5, 14)), -1).normalize();
    ship.G.position.set(-47, SEA-.7+Math.sin(t*1.3)*.25, -sy(t)[0]); ship.G.rotation.set(Math.sin(t*.9)*.025, -Math.PI/2+.75, Math.sin(t*1.1)*.018, 'YXZ'); ship.G.visible = t > 8; hq.G.visible = t < 12.5 || true;
    const gather = back.reduce((s, b) => s+pulse(t, b.b, .25), 0); U.comet.value.copy(LOGO).add(V(0, 1, 5)); U.cg.value = Math.min(1.5, .25+.7*gather)*(1-sm(t, 6.5, 8)); logo.material.uniforms.on.value = 1; sign.material.opacity = 1; logo.material.uniforms.hot.value = 0.08*gather+1.2*pulse(t, T.hit, .2); BL.strength = .5+.8*pulse(t, T.hit, .3)-.12*d;
    light([...back, rise], t);
    let h = story(t, .5, 4.9, 'Setiap pencapaian, kembali kepada Melaka', 935)+story(t, 6.5, 10.2, 'Satu negeri, satu hala tuju', 905);
    cards.forEach((k, i) => { const q = lin(t, k.go, k.go+.5), a = out3(lin(t, -.4+i*.05, .5+i*.07)); k.G.visible = t < k.go+.55; if (!k.G.visible) return; k.G.position.copy(k.home).add(V(0, Math.sin(t*1.2+i)*.25-(1-a)*4, 0)); k.G.position.lerp(k.q.getPoint(.12), in3(q)); k.G.scale.setScalar(.74*(.85+.15*a)*(1-in3(q)*.97)); footage(k, t); k.m.uniforms.hot.value = Math.max(sm(q, 0, .7), 0); k.m.uniforms.o.value = a; h += label(k, .058, a*(1-lin(q, 0, .25))); });
    $('txt').innerHTML = h; const e = out3(lin(t, T.lock, T.lock+1.3)); $('end').style.opacity = e; $('end').style.transform = `scale(${mix(.9, 1, e)+.02*lin(t, 12.4, T.end)})`; $('end').style.filter = `drop-shadow(0 0 ${60}px rgba(255,190,110,.45)) brightness(${1+1.2*(1-e)}) blur(${(1-e)*10}px)`; const q = document.querySelector('#end p'); q.style.opacity = sm(t, T.lock+.8, T.lock+1.6); q.style.letterSpacing = mix(.5, .3, out3(lin(t, T.lock+.8, T.lock+2.2)))+'em';
    $('fl').style.opacity = .5*pulse(t, T.hit, .12); $('bk').style.opacity = sm(t, 15.75, 16.55);
  };
};
await document.fonts.load('900 20px M'); await Promise.all([...document.images].map(i => i.decode())); const step = await films[FILM]();
window.draw = async t => { U.t.value = t; step(t); await Promise.all(pend); pend = []; city.update(); hq.update(); ship.update(); C.render(); R.getContext().finish(); return R.info.render.points; };
document.title = 'ready';
