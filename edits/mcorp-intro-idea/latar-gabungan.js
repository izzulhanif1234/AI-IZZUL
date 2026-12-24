const {chromium}=require('playwright');const fs=require('fs');const W=__dirname;
const J=JSON.parse(fs.readFileSync(W+'/logo.json'));const pd=ps=>ps.map(p=>'M'+p.map(q=>q.join(',')).join('L')+'Z').join('');
const im=f=>'data:image/jpeg;base64,'+fs.readFileSync(W+'/'+f).toString('base64');
const F={faix:'tex/faix_arch/0040.jpg',mip:'tex/mip_train/0040.jpg',maya:'tex/maya_aerial/0040.jpg',geo:'tex/geo_boat/0040.jpg',tvet:'tex/karn_crowd/0040.jpg',mhh:'clips/mhh_pecah2.jpg',gtp:'clips/gtp_ribbon.jpg',d:'clips/drone_0215.jpg',w:'ph0323.jpg'};
const R='#d8101c',N='#0b1f6b',S='#c9ced6';const font='data:font/ttf;base64,'+fs.readFileSync(W+'/mont.ttf').toString('base64');
const wrap=(b,bg)=>`<style>@font-face{font-family:M;src:url(${font})}body{margin:0;background:${bg}}text{font-family:M}</style><svg width=1920 height=1080 viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg">${b}</svg>`;
const b3='M1208,302L1567,981L1201,572L478,1312Z',b1='M1170,107L1208,302L478,1312Z',b2='M1170,107L1567,981L1208,302Z',b4='M1201,572L1567,981L1140,637Z';
const img=(f,x,y,w,h,c)=>`<image href="${im(F[f])}" x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="xMidYMid slice" ${c||''}/>`;
const bars=(y0,st,h,x0,x1,c)=>[...Array(7)].map((_,i)=>`<rect x="${x0}" y="${y0+i*st}" width="${x1-x0}" height="${h}" fill="${c}"/>`).join('');
const P={};

const lg=`<path d="${b1}" fill="#fff"/>`;
P.bgA=wrap(`<g transform="rotate(-18 960 540)">${bars(-260,250,120,-600,2600,'#b50713')}</g><text x="960" y="800" text-anchor="middle" font-size="640" fill="#fff">MCORP</text>`,R);
P.bgB=wrap(`<g transform="rotate(-61.5 960 540)"><rect x="-900" y="-520" width="3800" height="250" fill="${R}"/><rect x="-900" y="-240" width="3800" height="60" fill="${N}"/><rect x="-900" y="1100" width="3800" height="330" fill="${N}"/><rect x="-900" y="1010" width="3800" height="60" fill="${R}"/></g>`,'#f3f4f6');
P.bgC=wrap(`<g transform="rotate(-7 960 540)">${bars(130,132,62,-300,2300,'#b50713')}</g>`,R);
P.bgD=wrap(`<g transform="rotate(-61.5 960 540)">${bars(-700,340,150,-900,2900,'#12309c')}</g><text x="960" y="760" text-anchor="middle" font-size="520" fill="#fff">MELAKA</text>`,N);
P.bgE=wrap(`${[...Array(7)].map((_,i)=>`<path d="M-50,${100+i*150} C 400,${100+i*150} 420,${628+i*30} 760,${628+i*30}" stroke="${R}" stroke-width="${34}" fill="none"/>`).join('')}<g transform="rotate(-61.5 1720 540)"><rect x="600" y="560" width="2400" height="250" fill="${N}"/><rect x="600" y="825" width="2400" height="46" fill="${R}"/></g>`,'#f3f4f6');
P.bgG=wrap(`<defs><clipPath id="z"><polygon points="960,-420 2050,1500 -130,1500"/></clipPath></defs><g transform="rotate(-7 960 540)">${bars(130,132,62,-300,2300,'#b50713')}</g>${img('d',0,0,1920,1080,'clip-path="url(#z)"')}`,R);

let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const rough=(pts,c,w,n=2,j=5,close=true,ov=26)=>{let o='';const L=pts.map((p,i)=>[p,pts[(i+1)%pts.length]]).slice(0,close?undefined:-1);for(const[p,q]of L)for(let k=0;k<n;k++){const dx=q[0]-p[0],dy=q[1]-p[1],l=Math.hypot(dx,dy),e=ov*rnd()/l,f=ov*rnd()/l;const A=[p[0]-dx*e+(rnd()-.5)*j,p[1]-dy*e+(rnd()-.5)*j],B=[q[0]+dx*f+(rnd()-.5)*j,q[1]+dy*f+(rnd()-.5)*j],M=[(A[0]+B[0])/2+(rnd()-.5)*j*2.4,(A[1]+B[1])/2+(rnd()-.5)*j*2.4];o+=`<path d="M${A} Q${M} ${B}" stroke="${c}" stroke-width="${w*(.7+.5*rnd())}" fill="none" stroke-linecap="round" opacity="${.6+.35*rnd()}"/>`}return o};
const Q=p=>p.map(([x,y])=>[x*.86+30,y*.86-130]);let sk='';
for(let i=0;i<30;i++)sk+=`<path d="M${i*70},0V1080M0,${i*70}H1920" stroke="#9fb4d8" stroke-width="1" opacity=".35"/>`;
sk+=rough(Q([[1170,-300],[290,1500]]),'#8a94a8',2,1,4,false)+rough(Q([[1170,-200],[1720,1330]]),'#8a94a8',2,1,4,false)+rough(Q([[-200,1312],[2300,1312]]),'#8a94a8',2,1,4,false);
for(let i=0;i<7;i++){const y=929+i*56.5;for(let k=0;k<4;k++)sk+=rough(Q([[40,y-9+k*6],[(i?770-i*32:1900),y-9+k*6]]),R,7,1,9,false,60)}
sk+=rough(Q([[1170,107],[1208,302],[478,1312]]),'#1b2a5c',5,3,7)+rough(Q([[1208,302],[1567,981],[1201,572],[478,1312]]),'#1b2a5c',6,3,7)+rough(Q([[1170,107],[1567,981]]),'#1b2a5c',5,3,7,false)+rough(Q([[1201,572],[1140,637],[1567,981]]),'#1b2a5c',4,2,7);
for(let i=0;i<26;i++){const t=i/26;sk+=rough(Q([[1215+300*t,330+590*t],[1215+(300*t)-95*(1-t)-30,330+590*t+150*(1-t)+10]]),'#1b2a5c',3,1,8,false,14)}
sk+=rough(Q([[1120,940],[1890,940]]),'#1b2a5c',2,1,4,false);
P.bgS=wrap(`<filter id="p"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="5" seed="4"/><feColorMatrix values="0 0 0 0 .45  0 0 0 0 .42  0 0 0 0 .36  0 0 0 .32 -.08"/></filter><rect width="1920" height="1080" fill="#f4f1ea"/><rect width="1920" height="1080" filter="url(#p)" opacity=".55"/><g transform="translate(150,10)">${sk}</g>`,'#f4f1ea');
P.bgF=wrap(`<g transform="rotate(-61.5 1720 540)"><rect x="600" y="700" width="2400" height="250" fill="${N}"/><rect x="600" y="965" width="2400" height="46" fill="${R}"/></g>`,'#f3f4f6');
P.bgH=wrap(`<defs><clipPath id="z"><polygon points="960,250 1262,868 658,868"/></clipPath></defs><g transform="rotate(-7 960 540)">${bars(130,132,62,-300,2300,'#b50713')}</g>${img('d',409,262,1102,620,'clip-path="url(#z)"')}`,R);
P.bgP=wrap(`<defs><clipPath id="z"><polygon points="980,-10 1930,-10 1930,1090 386,1090"/></clipPath></defs><g transform="rotate(-7 960 540)">${bars(130,132,62,-300,2300,'#b50713')}</g>${img('mhh',470,0,1450,1080,'clip-path="url(#z)"')}`,R);
(async()=>{const br=await chromium.launch();const p=await br.newPage({viewport:{width:1920,height:1080}});for(const k in P){await p.setContent(P[k]);await p.waitForTimeout(300);await p.screenshot({path:W+'/e/'+k+'.png'})}await br.close()})();
