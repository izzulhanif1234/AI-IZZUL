import numpy as np, librosa, sys
y,sr=librosa.load(sys.argv[1],sr=22050,mono=True)
bt=np.load(sys.argv[2]); bf=librosa.time_to_frames(bt,sr=sr,hop_length=512)
C=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=512)
M=librosa.feature.mfcc(y=y,sr=sr,hop_length=512,n_mfcc=13)
F=np.vstack([librosa.util.normalize(C,axis=0), librosa.util.normalize(M[1:],axis=0)])
B=librosa.util.sync(F,bf,aggregate=np.mean)  # beat-sync, column k = beat k..k+1
def sim(a,b,w=2):
  xs=[np.dot(B[:,a+d],B[:,b+d])/(np.linalg.norm(B[:,a+d])*np.linalg.norm(B[:,b+d])+1e-9) for d in range(-w,w)]
  return np.mean(xs)
print('junction (video->song +272):')
for i in range(9,24): print(i, round(bt[i],2),'->',round(bt[i+272],2), 'phase',i%4, round(sim(i,i+272),3))
print('bar removal (play to beat i, resume at i+4):')
res=[(round(sim(i,i+4),3),i,round(bt[i],2)) for i in range(462,532)]
for r in sorted(res,reverse=True)[:12]: print(r, 'phase', r[1]%4)
