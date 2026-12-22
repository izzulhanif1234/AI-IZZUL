"""segment.py SRC_HF OUT_HF T0 DUR CUT : a copy of the composition that plays only T0..T0+DUR, for re-rendering a changed part."""
import sys,re,shutil,os
a,b,t,d,cut=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
shutil.rmtree(b,ignore_errors=True);shutil.copytree(a,b,copy_function=os.link)
p=b+'/index.html';s=open(p).read();os.remove(p);s=s.replace('const CUT = -1;',f'const CUT = {cut};')
def clip(m):
    g=lambda k:float(re.search(k+r'="([^"]+)"',m[0])[1]);x,n=g('data-start'),g('data-duration');ms=g('data-media-start');e=min(x+n,t+d);x2=max(x,t)
    if e-x2<.04:return ''
    o=m[0].replace(f'data-start="{re.search(chr(100)+"ata-start=.([^"+chr(34)+"]+)",m[0])[1]}"',f'data-start="{x2-t:.4f}"')
    o=re.sub(r'data-duration="[^"]+"',f'data-duration="{e-x2:.4f}"',o);return re.sub(r'data-media-start="[^"]+"',f'data-media-start="{ms+x2-x:.4f}"',o)
s=re.sub(r'<video [^>]*></video>',clip,s);s=re.sub(r'<audio [^>]*></audio>','',s)
s=s.replace('data-start="0" data-duration="62"',f'data-start="0" data-duration="{d:g}"',1)
s=s.replace('window.__timelines["main"] = tl;',f'const M=gsap.timeline({{paused:true}});M.add(tl.tweenFromTo({t:g},{t+d:g},{{ease:"none"}}),0);window.__timelines["main"] = M;')
open(p,'w').write(s)
