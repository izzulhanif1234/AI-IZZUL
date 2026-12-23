# Data peta sebenar (OpenStreetMap ODbL, Natural Earth) -> geometri.  guna: peta.py WORK
import sys, json, math, pickle, numpy as np, cv2, xml.etree.ElementTree as ET
W=sys.argv[1]; O=W+'/osm/'; A=W+'/a/'
t=ET.parse(O+'city.osm').getroot(); N={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in t.iter('node')}
la0,lo0=2.1955,102.2485; k=111320.
def xy(i): a=N[i]; return ((a[0]-lo0)*k*math.cos(math.radians(la0)),(a[1]-la0)*k)
ways={}; b=[];r=[];w=[];g=[];wl=[]
for x in t.iter('way'):
    p=[xy(n.get('ref')) for n in x.iter('nd') if n.get('ref') in N]; tg={q.get('k'):q.get('v') for q in x.iter('tag')}; ways[x.get('id')]=p
    if 'building' in tg and len(p)>3: b.append((p[:-1],tg))
    elif 'highway' in tg and tg['highway'] in('primary','secondary','tertiary','residential','unclassified','trunk','service','pedestrian','living_street'): r.append((p,tg['highway']))
    elif tg.get('natural')=='water' or tg.get('waterway')=='riverbank': w.append(p)
    elif tg.get('waterway'): wl.append((p,tg))
    elif tg.get('leisure') in('park','garden','pitch') or tg.get('landuse') in('grass','forest','recreation_ground') or tg.get('natural')=='wood': g.append(p)
rel=[]
for x in t.iter('relation'):
    tg={q.get('k'):q.get('v') for q in x.iter('tag')}
    if tg.get('natural')=='water' or tg.get('waterway')=='riverbank': rel.append([(m.get('role'),ways.get(m.get('ref'))) for m in x.iter('member')])
coast=[(ways[x.get('id')]) for x in t.iter('way') if any(q.get('k')=='natural' and q.get('v')=='coastline' for q in x.iter('tag'))]
print(len(b),len(r),len(w),len(wl),'rel',[(len(q),sum(m[1] is not None for m in q)) for q in rel],'coast',len(coast),'g',len(g))
print([ (q[1].get('name'),q[1].get('waterway'),q[1].get('width')) for q in wl][:8]); print([q[1].get('name') for q in b if q[1].get('name')][:90])
pickle.dump(dict(b=b,r=r,w=w,wl=wl,g=g,rel=rel,coast=coast),open(O+'city.pkl','wb'))
# pratonton
sc=.6; im=np.full((1300,1300,3),230,'u1'); f=lambda p:np.array([((x*sc)+650,650-y*sc) for x,y in p]).astype('i4')
for p in w: cv2.fillPoly(im,[f(p)],(200,150,60))
for q in rel:
    for ro,m in q:
        if m: cv2.polylines(im,[f(m)],False,(255,0,0),2)
for p in coast: cv2.polylines(im,[f(p)],False,(0,0,255),2)
for p in g: cv2.fillPoly(im,[f(p)],(120,200,120))
for p,_ in r: cv2.polylines(im,[f(p)],False,(150,150,150),1)
for p,_ in wl: cv2.polylines(im,[f(p)],False,(255,120,0),3)
for p,tg in b: cv2.fillPoly(im,[f(p)],(60,80,190) if not tg.get('name') else (0,0,90))
cv2.imwrite(A+'peta.jpg',im)
# negeri: Natural Earth
ne=json.load(open(O+'ne1.json')); L=[]
for q in ne['features']:
    if q['properties'].get('admin')!='Malaysia': continue
    n=q['properties']['name']; G=q['geometry']; G=G['coordinates'] if G['type']=='MultiPolygon' else [G['coordinates']]
    L.append((n,[np.array(c[0]) for c in G]))
print([n for n,_ in L]); st=json.load(open(O+'state.json'))[0]; G=st['geojson']; print(st['name'],G['type'],len(str(G)))
C=G['coordinates'] if G['type']=='MultiPolygon' else [G['coordinates']]; P=[np.array(c[0]) for c in C]; print([ (len(p),p.min(0),p.max(0)) for p in P])
riv=[(q['properties'].get('name'),np.array(q['geometry']['coordinates'])) for q in json.load(open(O+'ner.json'))['features'] if q['geometry'] and q['geometry']['type']=='LineString' and 101<q['geometry']['coordinates'][0][0]<104 and 1<q['geometry']['coordinates'][0][1]<3.6]
print([(n,len(c)) for n,c in riv]); pickle.dump(dict(L=L,P=P,riv=riv),open(O+'neg.pkl','wb'))
