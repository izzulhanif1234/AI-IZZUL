// LiDAR three.js: titik (footage drone atau Blender) dan gambar sebenar berkongsi kamera yang sama.
// h = 0..1 titik berkumpul jadi bangunan
// g = kedudukan imbasan 0..1 (0 = semua LiDAR, 1 = semua sebenar)
import React, {useLayoutEffect, useRef, useState} from 'react';
import {delayRender, continueRender, cancelRender, staticFile} from 'remotion';
import * as THREE from 'three';
import {EffectComposer} from 'three/examples/jsm/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/examples/jsm/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import {ShaderPass} from 'three/examples/jsm/postprocessing/ShaderPass.js';
const W = 1920, H = 1080;
const TEPI = `uniform float g; float tepi(vec2 u){ return u.x+(u.y-.5)*.16-g; }`;
type Siap = {draw: (g: number, h: number, c: number[]) => void; buang: () => void};
const bina = async (cv: HTMLCanvasElement, n: string, terang: number): Promise<Siap> => {
  const R = new THREE.WebGLRenderer({canvas: cv, antialias: false, preserveDrawingBuffer: true}); R.setSize(W, H, false); R.toneMapping = THREE.NoToneMapping; R.outputColorSpace = THREE.LinearSRGBColorSpace;
  const j = async (p: string) => { const r = await fetch(staticFile(p)); if (!r.ok) throw new Error(p); return r; };
  const {f} = await (await j(`${n}.json`)).json(), P = new Float32Array(await (await j(`${n}.pts`)).arrayBuffer());
  const cam = new THREE.PerspectiveCamera(2*Math.atan(H/2/f)*180/Math.PI, W/H, .5, 9000), S = new THREE.Scene(); S.background = new THREE.Color(0, 0, 0);
  const G = new THREE.BufferGeometry(), I = new THREE.InterleavedBuffer(P, 4); G.setAttribute('position', new THREE.InterleavedBufferAttribute(I, 3, 0)); G.setAttribute('b', new THREE.InterleavedBufferAttribute(I, 1, 3));
  const U = {H: {value: 1}, g: {value: 0}, B: {value: terang}, c: {value: new THREE.Vector3()}};
  const pts = new THREE.Points(G, new THREE.ShaderMaterial({transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: U, vertexShader: TEPI+`
    uniform float B, H; uniform vec3 c; attribute float b; varying vec3 w; float h(vec3 p){ return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5); }
    void main(){ float r0=h(position*3.1), q=clamp(1.-(H*1.7-r0*.7),0.,1.); q*=q; vec3 P=position+vec3(sin(r0*40.)*.10,(.10+r0*.45),cos(r0*70.)*.06)*q*length(position); vec4 p=modelViewMatrix*vec4(P,1.); gl_Position=projectionMatrix*p; vec2 u=gl_Position.xy/gl_Position.w*.5+.5; float t=tepi(u), r=h(position); gl_PointSize=b>.6?1.6:1.2;
      float on=smoothstep(0.,.004,t), near=exp(-max(t,0.)*10.)*step(.001,g+.09), left=(1.-on)*exp(t*26.)*step(.72,r);
      vec3 k=mix(vec3(.010,.10,.62),vec3(.34,.70,1.),smoothstep(.3,1.,b))*(.16+b*.95); vec2 d=(u-c.xy)*vec2(1.78,1.); float cm=c.z*exp(-dot(d,d)*26.); k=mix(k,vec3(1.,.52,.16)*(.3+b),clamp(cm*1.25,0.,.95));
      k+=vec3(.5,.42,.30)*step(.985,r)*b*.8; w=k*B*step(.001,H)*(1.-.75*q)*(on*(1.+near*1.3)+left*1.1); }`, fragmentShader: `varying vec3 w; void main(){ gl_FragColor=vec4(w,1.); }`})); pts.frustumCulled = false; S.add(pts);
  const tx = async (p: string) => { const t = await new THREE.TextureLoader().loadAsync(staticFile(p)); t.colorSpace = THREE.NoColorSpace; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; return t; };
  const im = await tx(`${n}.png`), ms = await tx(`${n}_m.png`);
  const E = new EffectComposer(R, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType})); E.addPass(new RenderPass(S, cam)); E.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), .34, .5, .42));
  const A = new ShaderPass(new THREE.ShaderMaterial({uniforms: {tDiffuse: {value: null}, im: {value: im}, ms: {value: ms}, H: {value: 1}, g: {value: 0}, c: {value: new THREE.Vector3()}}, vertexShader: `varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }`, fragmentShader: TEPI+`
    uniform sampler2D tDiffuse, im, ms; uniform float H; uniform vec3 c; varying vec2 u; float h(vec2 p){ return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5); } float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    void main(){ vec3 l=texture2D(tDiffuse,u).rgb; float m0=texture2D(ms,u).r*smoothstep(.45,1.,H); vec2 d=(u-c.xy)*vec2(1.78,1.); float cm=c.z*exp(-dot(d,d)*14.);
      l+=mix(vec3(.010,.060,.30),vec3(.42,.17,.05),clamp(cm*1.1,0.,.9))*m0*(.72+cm); float cl=n2(u*vec2(3.,6.))*.6+n2(u*vec2(7.,14.))*.4; l+=vec3(.004,.030,.150)*exp(-pow((u.y-.56)/.30,2.))*(.55+.7*cl)*(1.-m0); vec2 sp=floor(u*vec2(960.,540.)); l+=step(.9991,h(sp))*step(m0,.01)*smoothstep(.6,.8,u.y)*vec3(.4,.6,.9);
      l=1.-exp(-l*1.55); float t=tepi(u), on=step(.001,g+.09); vec3 r=texture2D(im,u).rgb; float gr=h(floor(u*vec2(1920.,1080.)));
      float m=(1.-smoothstep(-.002,.002,t))*on, dis=exp(t*30.)*m; m*=1.-step(1.-.75*dis,gr); vec3 o=mix(l,r+l*dis*.8,m);
      o+=on*step(t,.2)*(exp(-pow(t/.0011,2.))*vec3(1.2,1.25,1.3)+exp(-abs(t)/.020)*vec3(.07,.20,.42)); vec2 v=u*2.-1.; o*=1.-.36*pow(dot(v,v)*.5,1.4)*(1.-m*.5); o+=(gr-.5)*.012; gl_FragColor=vec4(o,1.); }`})); E.addPass(A);
  return {draw: (g, h, c) => { const G0 = g*1.18-.09; U.g.value = A.uniforms.g.value = G0; U.c.value.fromArray(c); A.uniforms.c.value.fromArray(c); U.H.value = A.uniforms.H.value = h; E.render(); }, buang: () => { G.dispose(); E.dispose(); R.dispose(); }};
};
export const Lidar: React.FC<{n: string; g?: number; h?: number; c?: number[]; terang?: number}> = ({n, g = 0, h = 1, c = [0, 0, 0], terang = .27}) => {
  const cv = useRef<HTMLCanvasElement>(null), siap = useRef<Siap | null>(null), [ada, setAda] = useState(false), [tunggu] = useState(() => delayRender('Muat LiDAR '+n, {timeoutInMilliseconds: 90000}));
  useLayoutEffect(() => { let hidup = true; bina(cv.current!, n, terang).then((s) => { if (!hidup) return s.buang(); siap.current = s; setAda(true); }).catch(cancelRender); return () => { hidup = false; siap.current?.buang(); }; }, [n, terang]);
  useLayoutEffect(() => { if (!ada || !siap.current) return; siap.current.draw(g, h, c); continueRender(tunggu); });
  return <canvas ref={cv} width={W} height={H} style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}} />;
};
