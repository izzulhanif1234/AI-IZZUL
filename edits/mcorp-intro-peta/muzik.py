# python muzik.py WORK : intro.wav, rentak 32-40 dimainkan 4 kali (lagu memang berulang setiap 8 rentak di situ) -> pt/intro_panjang.wav
import sys,json,wave,numpy as np
S=sys.argv[1]; w=wave.open(S+'/pl/intro.wav'); sr=w.getframerate(); a=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,2).astype(float); B=json.load(open(S+'/pl/beat.json'))['intro']
i40,i32=int(B[40]*sr),int(B[32]*sr); n=int(.18*sr); X=a[i40-n:i40+n].mean(1); best=max((np.corrcoef(X,a[i32+d-n:i32+d+n].mean(1))[0,1],d) for d in range(-1500,1501,3)); d=best[1]; print('korelasi',round(best[0],3),'anjak ms',round(d/sr*1000,2))
f=int(.02*sr); u=np.linspace(0,1,2*f)[:,None]
def sambung(A,Z): return np.concatenate([A[:-2*f],A[-2*f:]*(1-u)+Z[:2*f]*u,Z[2*f:]])
x=sambung(a[:i40+f],a[i32+d-f:i40+f]); x=sambung(x,a[i32+d-f:i40+f]); x=sambung(x,a[i32+d-f:]); x=np.clip(x,-32767,32767)
o=wave.open(S+'/pt/intro_panjang.wav','w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes(x.astype(np.int16).tobytes()); print('saat',round(len(x)/sr,3),'sasaran',round(22.330+3*(B[40]-B[32]),3))
