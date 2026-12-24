ISI=.075; A2=(1,.86,.70); SEN=(1,.62,.36); WTH=kad('wth',(.86,.86,.84),.5,.02); SM=.0088
def tamb(z): return z*z*(3-2*z)
def gedung(): bangun(1); e=emp((3.5,-24.9,8.9),(0,0,0),.62); bilah(e); lengkap(e)
def atasmeja(cahaya=True,u=1.,naik=1.,teks=1.):
    meja(-.62); buku(u,naik,teks=teks)
    world('kloppenheim_02',.32,1.)
    if cahaya:                                                     # matahari petang ikut tingkap
        suria((1.02,0,-1.05),7.5,(1,.74,.50),.022); d=Vector((-.739,.425,.523)); d=Vector((math.sin(1.02)*math.sin(-1.05),-math.sin(1.02)*math.cos(-1.05),math.cos(1.02)))
        up=d.to_track_quat('Z','Y'); g=emp(tuple(d*40),up.to_euler())
        for a,b,w,h in((1.2,0,.38,30),(0,2.6,30,.36),(-6.2,0,.5,30),(6.2,0,.5,30),(-17,0,13,40),(17,0,13,40),(0,13,40,9),(0,-13,40,9)): o=box('tkp',(w,h,.1),(a,b,0),BLK); o.parent=g; o.visible_camera=False
FT=lambda k:f'{W}/tex/{k}/0040.jpg'
def barang():
    z=-.62; cetak(W+'/clips/mhh_pecah2.jpg',-9.3,-2.2,3.3,.22,z); cetak(W+'/clips/gtp_ribbon.jpg',-9.0,1.9,3.3,-.13,z); cetak(FT('mip_train'),9.4,2.5,3.3,-.2,z); cetak(FT('retort_group'),9.9,-1.4,3.3,.12,z); cetak(FT('maya_aerial'),-5.0,-6.1,3.3,-.10,z); cetak(FT('geo_boat'),-1.2,-6.5,3.3,.07,z+.005)
    cetak(FT('faix_arch'),2.7,-6.2,3.3,-.06,z); pensel(5.6,-5.3,.5,z); pensel(6.0,-5.75,.66,z,MRD); cawan(9.2,-5.6,z)

def dinding(): box('ddg',(300,.3,60),(0,26,10),kad('ddg',(.80,.72,.62),.95,.15,3))
if ADG=='b1':                                                      # buku tertutup di atas meja, cahaya tingkap
    dinding(); atasmeja(u=0,naik=0,teks=0); cawan(-3.6,2.6,-.62); pensel(-3.0,-2.8,1.25,-.62); cetak(FT('faix_arch'),10.6,2.6,3.3,.2,-.62); kam((1.0,-13.2,9.6),(3.1,-.45,.3),34,.03,2.8,15.4)
if ADG=='b2':                                                      # buku dibuka, Melaka timbul
    dinding(); atasmeja(u=.60,naik=.55,teks=0); cawan(-9.6,3.4,-.62); kam((3.6,-15.5,8.4),(.6,-.1,1.7),32,-.02,2.8,15.8)
if ADG=='b3':                                                      # terbuka penuh: hook nombor
    VOL=True; dinding(); atasmeja(); [awan(l,s_,i+1,8) for i,(l,s_) in enumerate((((-5.6,2.2,1.9),(1.5,.8,.45)),((5.4,3.4,1.8),(1.6,.9,.5))))]; kam((-1.4,-12.6,7.2),(-.05,-.75,.1),33,.02,3.5,11.2)
if ADG=='i2':                                                      # FPV menyelam ke dalam buku
    VOL=True; dinding(); atasmeja(teks=0); [awan(l,s_,i+5,10) for i,(l,s_) in enumerate((((-1.5,-.9,1.05),(.9,.5,.30)),((3.3,1.0,1.15),(1.0,.6,.33)),((-2.2,3.6,1.4),(1.7,.8,.4))))]; kam((-.7,-2.5,1.15),(PX+.15,PY+.95,.30),22,-.20,2.8,2.9)
if ADG=='i3':                                                      # tembus awan, menara putih kelihatan di bawah
    VOL=True; ISI=.17; EXP=.35; tapak((.10,.34,.52)); langit(st=.6,rz=1.2); suria((.75,.35,.35),5.,(1,.92,.82)); bangun(1)
    for i,(l,s_) in enumerate((((-34,-62,92),(42,30,17)),((52,-50,84),(40,28,17)),((-52,10,66),(44,30,15)),((66,34,58),(40,30,14)))): awan(l,s_,i+2,.42)
    kam((-6,-112,132),(8,2,24),25,.10)
def menara(u,x=0,y=0,sk=.3,rz=0.):
    b=bangun(u); b.location=(x,y,0); b.rotation_euler=(0,0,rz); b.scale=(sk,)*3; return b
if ADG=='i4':                                                      # studio putih: kepingan bercantum satu demi satu
    putih(24,95,.5); menara(.62,rz=.12); kam((-13,-31,3.6),(2.0,2,9.0),25,-.05)
if ADG=='i5':                                                      # menara siap, logo rasmi di depan
    putih(24,95,.5); menara(1,.5,14,.36,.30); e=emp((-2.2,-3,ZL)); bilah(e); lengkap(e); kam((2.2,-18.5,2.2),(.1,0,5.0),24,.05)
def stesen(tajuk,a,b):                                             # konsep asal: dua bingkai + nombor besar
    putih()
    for (i,n_,k_),sd in((a,-1),(b,1)):
        e=emp((sd*3.95,.4,4.35),(0,0,-sd*.20)); bingkai(i,e,off=20,label=False); tulis(n_,.88,MRD,(-3.75,-.1,-2.78),par=e,ex=.07); tulis(k_,.33,MNV,(-3.75,-.1,-3.30),par=e,ex=.02)
    tulis(tajuk,.52,MNV,(0,-3.2,.03),al='CENTER',ex=.05); 
if ADG=='i6': stesen('PEMBANGUNAN INDUSTRI',(2,'6 EKAR','Kewpie di Melaka Halal Hub 2.0'),(3,'GTP','German Technology Park')); kam((-.9,-13.4,3.3),(.1,0,3.1),26.5,.03)
if ADG=='i7': stesen('INFRASTRUKTUR STRATEGIK',(1,'12,600 TEU','Kapasiti sebulan, Melaka Inland Port'),(0,'RM48.6 JUTA','Potensi sewaan FAIX, MCORP × UTeM')); kam((1.4,-13.2,3.1),(-.1,0,3.1),26.5,-.04)
# ---------------- penutup ----------------
if ADG=='e1':                                                      # senja: undur naik dari menara
    VOL=True; tapak(); langit('qwantani_dusk_2',.42,2.6,(1.0,.70,.48),(.25,.33,.55)); suria((1.22,0,-.95),5.,SEN); gedung()
    for i,(l,s_) in enumerate((((-74,100,52),(60,28,15)),((92,90,62),(50,26,15)))): awan(l,s_,i+21,.3,warna=(1,.86,.76))
    kam((-46,-104,44),(6,0,22),26,.07)
if ADG=='e2':                                                      # peta semula, senja, awan menipis
    VOL=True; SM=.0068; peta(); laut(pudar=(12,34),kabus=(1.0,.76,.58)); langit('qwantani_dusk_2',.40,2.6,(1.0,.74,.55),(.28,.36,.58)); suria((1.2,0,-1.0),5.5,SEN)
    for i,(l,s_) in enumerate((((-2.6,-3.4,2.2),(1.9,1.0,.6)),((4.6,-1.4,1.9),(1.7,1.0,.6)),((-4.6,3.2,1.4),(2.2,1.0,.55)))): awan(l,s_,i+31,8,warna=(1,.88,.80))
    kam((.6,-8.0,5.6),(.3,.1,.1),27,-.08,2.8,8.)
if ADG=='e3':                                                      # undur: segalanya ada dalam buku di atas meja kerja
    dinding(); atasmeja(teks=0); barang(); kam((-2.6,-17.0,13.4),(.2,-1.0,-.3),32,.015,2.8,20.5)
if ADG=='e4':                                                      # buku ditutup: logo rasmi pada kulit
    dinding(); atasmeja(u=0,naik=0,teks=0); cetak(W+'/clips/gtp_ribbon.jpg',-2.7,1.6,3.3,.24,-.62); cetak(FT('retort_group'),-2.2,-2.2,3.3,-.10,-.62); cetak(FT('mip_train'),9.6,2.4,3.3,-.16,-.62); cawan(9.4,-2.6,-.62); pensel(3.6,-5.6,.06,-.62); kam((3.3,-10.4,12.2),(3.35,-.35,.3),35,0,2.8,15.6)
