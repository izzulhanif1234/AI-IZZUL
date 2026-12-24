// hand-drawn strokes shared by Remotion (ink) and Blender (pen position)
import fs from 'fs';
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const Q=([x,y])=>[x*.86+180,y*.86-120],R='#d8101c',N='#1b2a5c',G='#8a94a8',out=[];let t=0;
const edge=(p,q,c,w,n,j,ov,dur)=>{p=Q(p);q=Q(q);const l=Math.hypot(q[0]-p[0],q[1]-p[1]);const dx=q[0]-p[0],dy=q[1]-p[1];
 for(let k=0;k<n;k++){const e=ov*rnd()/l,f=ov*rnd()/l,J=()=>(rnd()-.5)*j;const A=[p[0]-dx*e+J(),p[1]-dy*e+J()],B=[q[0]+dx*f+J(),q[1]+dy*f+J()],M=[(A[0]+B[0])/2+J()*2.4,(A[1]+B[1])/2+J()*2.4];
 out.push({A,M,B,c,w:w*(.7+.5*rnd()),o:.6+.35*rnd(),t0:t+k*.35,t1:t+dur+k*.35,lead:k===0})}t+=dur+.45};
// garis bantuan pensel sudah ada atas kertas; marker melukis berterusan, hujung satu garis dekat dengan mula garis seterusnya
t=-40;edge([1170,-60],[380,1400],G,2.5,1,3,0,3);edge([1170,-60],[1720,1330],G,2.5,1,3,0,3);edge([-100,1312],[2000,1312],G,2.5,1,3,0,3);out.forEach(o=>{o.lead=false});
t=2;for(let i=6;i>=0;i--){const y=929+i*56.5,a=[40,y],b=[i?770-i*32:1900,y],s=i%2;edge(s?b:a,s?a:b,R,20,3,9,50,i?2.1:4)}
const V={a:[1170,107],b:[1208,302],c:[1567,981],d:[1201,572],e:[478,1312],f:[1140,637]};
[['c','a',3],['a','e',3.6],['e','b',3.4],['b','c',2.6],['c','d',2.2],['d','e',2.8],['f','c',2.2],['a','b',1.1]].forEach(([p,q,d])=>edge(V[p],V[q],N,6,3,7,26,d));
for(let i=0;i<14;i++){const u=i/14;const a=[1215+300*u,330+590*u],b=[1215+300*u-95*(1-u)-30,330+590*u+150*(1-u)+10];edge(i%2?b:a,i%2?a:b,N,3.5,1,8,14,.45);t-=.35}
console.log('tamat lukis',t);fs.writeFileSync(new URL('../src/lakaran.json',import.meta.url),JSON.stringify(out.map(o=>({...o,A:o.A.map(v=>+v.toFixed(1)),M:o.M.map(v=>+v.toFixed(1)),B:o.B.map(v=>+v.toFixed(1)),w:+o.w.toFixed(1),o:+o.o.toFixed(2),t0:+o.t0.toFixed(2),t1:+o.t1.toFixed(2)}))));
