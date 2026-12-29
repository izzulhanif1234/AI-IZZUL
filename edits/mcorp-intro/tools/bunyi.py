"""Audio intro: potongan lagu ikut rentak + bunyi kecil yang disintesis. python3 bunyi.py LAGU.wav song_beats.npy OUT.wav"""
import numpy as np, wave, json, sys, os
SR=48000; here=os.path.dirname(os.path.abspath(__file__)); M=json.load(open(here+'/../src/masa.json')); G=M['garis2']; T=G['kad'][2]/30; n=int(T*SR)
w=wave.open(sys.argv[1]); s=np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2)/32768; b=np.load(sys.argv[2]); X=int(.03*SR); h=X//2; out=None
for a,z in M['potongan']:
    g=s[int(b[a]*SR)-h:int(b[z]*SR)+h].copy()
    if out is None: out=g[h:]
    else:
        t=np.linspace(0,np.pi/2,X)[:,None]; out=np.concatenate([out[:-X],out[-X:]*np.cos(t)+g[:X]*np.sin(t),g[X:]])
mus=out[:n]; mus=mus*10**(-15/20)/np.sqrt((mus**2).mean())
rng=np.random.default_rng(3); fx=np.zeros((n+SR*4,2))
def add(t,x,g,pan=0.):
    i=max(0,int(t*SR)); x=x[:len(fx)-i]; fx[i:i+len(x),0]+=x*g*np.sqrt(.5*(1-pan)); fx[i:i+len(x),1]+=x*g*np.sqrt(.5*(1+pan))
def band(x,f1,f2):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(F*np.exp(-(np.log(np.maximum(f,1)/np.sqrt(f1*f2))/np.log(f2/f1)*1.6)**2),len(x))
def whoosh(d,lo=300,hi=5000,pk=.6):
    m=int(d*SR); u=np.arange(m)/m; x=rng.standard_normal(m); a=band(x,lo,lo*3); c=band(x,hi/3,hi); e=np.where(u<pk,(u/pk)**2.5,((1-u)/(1-pk))**1.8); y=(a*(1-e)+c*e*1.5)*e; return y/np.abs(y).max()
def kaca(f,d=1.4):
    t=np.arange(int(d*SR))/SR; y=sum(g*np.sin(2*np.pi*f*r*t+p)*np.exp(-t*k) for r,g,k,p in((1,1,4,0),(2.32,.6,6,1),(4.25,.45,9,2),(6.63,.25,14,.5))); y*=np.minimum(1,t/.002); return y/np.abs(y).max()
def dentum(d=1.6):
    t=np.arange(int(d*SR))/SR; f=42+70*np.exp(-t*16); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2); y+=band(rng.standard_normal(len(t)),900,6000)*np.exp(-t*22)*.5; return y/np.abs(y).max()
def kertas(d,seed=1):                                     # bunyi helaian kertas/kulit buku
    m=int(d*SR); r=np.random.default_rng(seed); x=band(r.standard_normal(m),900,7000); u=np.arange(m)/m; k=np.interp(np.arange(m),np.linspace(0,m,60),r.random(60)**1.6); y=x*k*np.sin(np.pi*u)**1.2; return y/np.abs(y).max()
def tik(f=2200): t=np.arange(int(.05*SR))/SR; return np.sin(2*np.pi*f*t)*np.exp(-t*110)
def hempuk(d=.5): t=np.arange(int(d*SR))/SR; y=np.sin(2*np.pi*(85*t+18*np.exp(-t*18)/18))*np.exp(-t*11)+band(rng.standard_normal(len(t)),300,2500)*np.exp(-t*38)*.7; return y/np.abs(y).max()
if len(sys.argv)>4:                                       # penutup
    T=497/30; n=int(T*SR); a=int(241.37*SR); mus=s[a:a+n].copy(); mus=np.pad(mus,((0,n-len(mus)),(0,0))); mus=mus*10**(-15/20)/np.sqrt((mus[:n//2]**2).mean()); mus[:2400]*=np.linspace(0,1,2400)[:,None]; fx=np.zeros((n+SR*4,2))
    add(118/30-1.4,whoosh(2.2,200,3600,.62),.13); add(236/30-1.6,whoosh(1.7,250,6000,.92),.15); add(236/30,dentum(),.3); add((236+90)/30,kertas(2.1,4),.10); add((236+154)/30,hempuk(),.30); add((236+166)/30,kaca(1047,3),.08)
else:
    B_=M['buku']; add(44/30,kertas(2.1,2),.12); add(108/30,hempuk(),.22)
    for i in range(16): add((118+34*(i/16)**1.35)/30,tik(1500+i*70),.045,.3*(-1)**i)
    add(152/30,kaca(1047,2.4),.09); add(151/30,dentum(1.2),.22); add(262/30-1.5,whoosh(2.0,220,4200,.75),.17); add(311/30-.7,whoosh(1.4,220,3000,.5),.10)
    for i in range(22): add((324+i*3.9)/30,hempuk(.22),.05+.02*(i%3==0),.5*(-1)**i)
    add((B_['C']+118)/30,kaca(880,2.4),.08)
    for i in range(4): q=B_['D']+i*85.5; add(q/30-.7,whoosh(1.2,200,3400,.55),.14,.2*(-1)**i); add((q+30)/30,kaca((784,880,988,1047)[i],1.6),.045)
    d=G['dron'][0]/30; add(d-2.0,whoosh(2.0,250,7000,.97),.18); add(d,dentum(),.45); add(d,kaca(1047,2.8),.07)
if len(sys.argv)<=4:                                      # sambung ke audio Draf 6 pada kad Pencapaian Utama (lagu sama, rentak sepadan)
    K=G['kad']; N=int(K[2]/30*SR); d6w=wave.open(os.environ['DRAF6']); d6=np.frombuffer(d6w.readframes(-1),'<i2').reshape(-1,2)/32768; add((K[0]-14)/30,whoosh(1.2,250,6000,.7),.16)
    c=int((K[1]+2)/30*SR)-X//2; o6=int(185/30*SR)-int(K[1]/30*SR); t=np.linspace(0,np.pi/2,X)[:,None]; mm=np.zeros((N,2)); mm[:c+X]=mus[:c+X]if len(mus)>=c+X else np.pad(mus,((0,c+X-len(mus)),(0,0))); mm[c:c+X]*=np.cos(t); g=d6[c+o6:N+o6].copy(); g[:X]*=np.sin(t); mm[c:]+=g; mus=mm; n=N; mix=mus+fx[:n]
else: mix=mus+fx[:n]; e=np.ones(n); m=int(.35*SR); e[-m:]=np.cos(np.linspace(0,np.pi/2,m))**2; mix*=e[:,None]
mix=np.tanh(mix*1.05)/1.05; mix*=min(1,10**(-1.5/20)/np.abs(mix).max())
o=wave.open(sys.argv[3],'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype('<i2').tobytes())
