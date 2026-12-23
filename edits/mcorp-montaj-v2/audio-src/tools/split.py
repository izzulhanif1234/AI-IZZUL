import json,subprocess,re,sys,numpy as np, soundfile as sf
S,wav,prefix=sys.argv[1:4]
L=json.load(open(f'{S}/vo/script.json')); n=len(L)
out=subprocess.run(['ffmpeg','-i',wav,'-af','silencedetect=n=-45dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
sil=[(s,e) for s,e in zip(st,en)]
y,sr=sf.read(wav); T=len(y)/sr
# speech start/end
s0=sil[0][1] if sil and sil[0][0]<0.05 else 0.0
cand=[(s,e) for s,e in sil if s>s0+0.3 and e<T-0.1]
chars=np.array([len(x['text']) for x in L],float)
# DP: choose n-1 candidates
m=len(cand); bounds_s=[s0]+[e for s,e in cand]; bounds_e=[s for s,e in cand]+[T]
k=(T-s0)/chars.sum()
INF=1e18; dp=np.full((n,m+1),INF); bk=np.zeros((n,m+1),int)
# state: segment j ends at boundary index b (b<m: cand b start; b==m: T); segment start = prev cand end
def cost(j,a,b):  # segment j from start index a (0=s0, else cand[a-1] end) to end b
  start=bounds_s[a]; end=bounds_e[b]
  if end<=start: return INF
  d=end-start; exp=k*chars[j]; return ((d-exp)/exp)**2
for b in range(m+1): dp[0][b]=cost(0,0,b)
for j in range(1,n):
  for b in range(m+1):
    best=INF;arg=0
    for a in range(b):  # previous seg ended at cand a-? : prev end index p, new start index p+1
      v=dp[j-1][a]+cost(j,a+1,b) - 0.3*(cand[a][1]-cand[a][0])
      if v<best: best,arg=v,a
    dp[j][b]=best; bk[j][b]=arg
b=m; ends=[m]
for j in range(n-1,0,-1): b=bk[j][b]; ends.append(b)
ends=ends[::-1]
a=0
for j,b in enumerate(ends):
  start=bounds_s[a]; end=bounds_e[b]
  seg=y[int(max(0,start-0.03)*sr):int((end+0.08)*sr)]
  sf.write(f'{S}/vo/gem_raw/{prefix}_{L[j]["id"]}.wav',seg,sr)
  print(f'{L[j]["id"]:10s} {start:6.2f}-{end:6.2f} dur {end-start:5.2f} exp {k*chars[j]:5.2f}')
  a=b+1
