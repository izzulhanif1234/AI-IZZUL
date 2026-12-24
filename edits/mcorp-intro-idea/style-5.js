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
// 1: giant cropped blade on red, footage inside
let T='translate(-840,-560) scale(1.62)';
P.k1=wrap(`<defs><clipPath id="a"><path transform="${T}" d="${b3}"/></clipPath></defs><g transform="rotate(-7 960 540)">${bars(130,132,62,-300,2300,'#b50713')}</g><path transform="${T}" d="${b1}" fill="#fff"/><path transform="${T}" d="${b2}" fill="${S}"/>${img('mip',0,0,1920,1300,'clip-path="url(#a)"')}<path transform="${T}" d="${b4}" fill="#fff"/><text x="70" y="150" font-size="104" fill="#fff">MELAKA</text><text x="74" y="215" font-size="46" fill="#fff">INLAND PORT</text>`,R);
// 2: seven diagonal slices, one per project
const K=[['faix','FAIX'],['mip','MIP'],['mhh','MHH 2.0'],['gtp','GTP'],['maya','MAYA'],['geo','GEOPARK'],['tvet','TVET']];let b='';
K.forEach(([k,t],i)=>{const w=300,x=-190+i*w,dy=[0,-120,30,-60,40,-90,10][i],sk=330;const y0=60+dy,y1=1020+dy;const ly=i?y1-46:620;const q=(x,y)=>`${x+sk*(1-y/1080)},${y}`;b+=`<clipPath id="c${i}"><polygon points="${q(x,y0)} ${q(x+w-26,y0)} ${q(x+w-26,y1)} ${q(x,y1)}"/></clipPath>${img(k,x-420,y0,1500,y1-y0,`clip-path="url(#c${i})"`)}<polygon points="${q(x,y1-0)} ${q(x+w-26,y1)} ${q(x+w-26,y1+26)} ${q(x,y1+26)}" fill="${i%2?N:R}"/><g transform="translate(${x+sk*(1-(ly-14)/1080)+100},${ly}) rotate(-72.5)"><text font-size="64" fill="#fff" style="paint-order:stroke" stroke="${N}" stroke-width="12">${t}</text></g>`});
P.k2=wrap(b,'#f3f4f6');
// 3: full logo, stripes streaming off frame
T='translate(110,200) scale(.56)';
P.k3=wrap(`<g transform="${T}">${J.strips.map(s=>0).slice(0,0).join('')}${bars(916,56.5,27,-900,774,R)}<path d="${b1}" fill="${S}"/><path d="${b2}" fill="#8e96a3"/><path d="${pd(J.strips.map(s=>s[0]))}" fill="${R}"/><path d="${b1}" fill="#aab1bc"/><path d="${b3}" fill="${N}"/><path d="${b4}" fill="#aab1bc"/><path d="${pd(J.letters.map(s=>s[0]))}" fill="${R}" fill-rule="evenodd"/><path d="${pd(J.sub.map(s=>s[0]))}${pd(J.tag.map(s=>s[0]))}" fill="${N}" fill-rule="evenodd"/></g><g transform="rotate(-61.5 1720 540)"><rect x="700" y="470" width="2200" height="250" fill="${N}"/><rect x="700" y="735" width="2200" height="46" fill="${R}"/></g>`,'#f3f4f6');
// 4: blade-shaped window opens onto the real building
P.k4=wrap(`<defs><clipPath id="z"><polygon points="960,-420 2050,1500 -130,1500"/></clipPath></defs><g transform="rotate(-7 960 540)">${bars(130,132,62,-300,2300,'#b50713')}</g><polygon points="960,-560 2190,1500 -270,1500" fill="#fff"/><polygon points="960,-480 2115,1500 -195,1500" fill="${N}"/>${img('d',0,0,1920,1080,'clip-path="url(#z)"')}`,R);
(async()=>{const br=await chromium.launch();const p=await br.newPage({viewport:{width:1920,height:1080}});for(const k in P){await p.setContent(P[k]);await p.waitForTimeout(300);await p.screenshot({path:W+'/e/'+k+'.png'})}await br.close()})();
