"""Audio intro: potongan lagu ikut rentak + bunyi kecil yang disintesis. python3 bunyi.py LAGU.wav song_beats.npy OUT.wav"""
import numpy as np, wave, json, sys, os
SR=48000; here=os.path.dirname(os.path.abspath(__file__)); M=json.load(open(here+'/../src/masa.json')); G=M['garis2']; T=G['dron'][1]/30; n=int(T*SR)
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
if len(sys.argv)>4:                                       # argumen ke-4: bunyi penutup, bukan intro
    T=497/30; n=int(T*SR); a=int(241.37*SR); mus=s[a:a+n].copy(); mus=np.pad(mus,((0,n-len(mus)),(0,0))); mus=mus*10**(-15/20)/np.sqrt((mus[:n//2]**2).mean()); mus[:2400]*=np.linspace(0,1,2400)[:,None]; fx=np.zeros((n+SR*4,2))
    add(.8,whoosh(1.7,200,3200,.6),.14); add(2.5,kaca(784,2.2),.07); add(3.3,dentum(1.1),.22); add(236/30-2.3,whoosh(2.3,250,7000,.97),.18); add(236/30,dentum(),.45); add(332/30,whoosh(.8,300,4000,.5),.1); add(334/30,kaca(1047,3),.08)
else:
    add(0,whoosh(1.7,250,3600,.6),.16); add(44/30,dentum(1.),.2); add(48/30,kaca(784,1.8),.06)
    for i,t in enumerate(G['stesen'][:5]):
        add((t+14)/30-.6,whoosh(1.1,200,3600,.52),.2,.2*(-1)**i)
        if i<4: add((t+30)/30,kaca((784,880,988,1047)[i],1.6),.045)
    add(498/30,kaca(1047,2.4),.07); d=G['dron'][0]/30; add(d-2.3,whoosh(2.3,250,7000,.97),.18); add(d,dentum(),.5); add(d,kaca(1047,2.8),.08)
if len(sys.argv)<=4:                                      # sambung ke audio Draf 6 pada kad Pencapaian Utama (lagu sama, rentak sepadan)
    K=G['kad']; N=int(K[2]/30*SR); d6w=wave.open(os.environ['DRAF6']); d6=np.frombuffer(d6w.readframes(-1),'<i2').reshape(-1,2)/32768; add((K[0]-14)/30,whoosh(1.2,250,6000,.7),.16)
    c=int(777/30*SR)-X//2; o6=int(185/30*SR)-int(K[1]/30*SR); t=np.linspace(0,np.pi/2,X)[:,None]; mm=np.zeros((N,2)); mm[:c+X]=mus[:c+X]if len(mus)>=c+X else np.pad(mus,((0,c+X-len(mus)),(0,0))); mm[c:c+X]*=np.cos(t); g=d6[c+o6:N+o6].copy(); g[:X]*=np.sin(t); mm[c:]+=g; mus=mm; n=N; mix=mus+fx[:n]
else: mix=mus+fx[:n]; e=np.ones(n); m=int(.35*SR); e[-m:]=np.cos(np.linspace(0,np.pi/2,m))**2; mix*=e[:,None]
mix=np.tanh(mix*1.05)/1.05; mix*=min(1,10**(-1.5/20)/np.abs(mix).max())
o=wave.open(sys.argv[3],'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype('<i2').tobytes())
