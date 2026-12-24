"""Audio intro: potongan lagu ikut rentak + bunyi kecil yang disintesis. python3 bunyi.py LAGU.wav song_beats.npy OUT.wav"""
import numpy as np, wave, json, sys, os
SR=48000; here=os.path.dirname(os.path.abspath(__file__)); M=json.load(open(here+'/../src/masa.json')); B=[f/30 for f in M['beats']]; T=M['total']/30; n=int(T*SR)
w=wave.open(sys.argv[1]); s=np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2)/32768; b=np.load(sys.argv[2]); X=int(.03*SR); h=X//2; out=None
for a,z in((444,450),(430,444),(444,460),(460,469)):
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
K=json.load(open(here+'/../src/lakaran.json'))
for q in K:                                             # marker di atas kertas
    if not q['lead']: continue
    d=max(.05,(q['t1']-q['t0'])/30*1.1); m=int(d*SR); e=np.sin(np.linspace(0,np.pi,m))**.6; x=band(rng.standard_normal(m),1400,5200)*(1+.5*np.sin(np.arange(m)/SR*2*np.pi*rng.uniform(38,62))); add(q['t0']/30,x/np.abs(x).max()*e,.17,(q['A'][0]/960-1)*.5)
for i,f in enumerate((1318,1568,1976)): add((50+i*3)/30,kaca(f),.07,-.2+.2*i)
Sx=M['scenes']; f=lambda k:Sx[k][0]/30
for k,g in(('taip',.34),('sinar',.3),('orang',.3),('cincin',.28),('logo',.26),('pintu',.32)): add(f(k)-.30,whoosh(.62,pk=.52),g,.0)
for j in(11,12): add(B[j]-.12,whoosh(.34,600,7000,.4),.2,.3 if j%2 else -.3)
for i,nt in enumerate((1047,1175,1319,1568,1760,2093,2349)): add(B[13+i],kaca(nt,1.),.075,-.6+.2*i); add(B[13+i]-.14,whoosh(.26,500,6000,.55),.13,-.6+.2*i)
add(B[26]+.75,kaca(1568,2.2),.10)
r=whoosh(B[36]-B[31],250,9000,.97); add(B[31],r,.26)
add(B[36],dentum(),.5); add(B[6],dentum(.9),.26); add(B[36],kaca(1047,2.8),.09)
mix=mus+fx[:n]; e=np.ones(n); m=int(.35*SR); e[-m:]=np.cos(np.linspace(0,np.pi/2,m))**2; mix*=e[:,None]
mix=np.tanh(mix*1.05)/1.05; mix*=min(1,10**(-1.5/20)/np.abs(mix).max())
o=wave.open(sys.argv[3],'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype('<i2').tobytes())
