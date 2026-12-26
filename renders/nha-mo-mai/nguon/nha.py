"""Ngoi nha Hy Garden nhac mai: be mat, bay nhom den, cau hinh nuong, moc may quay.
Chay: python -W ignore nha.py [chieu] [thu] [nuong] [xuat] [ve]
  thu : dung nhanh vai moc (MOC="anh-cafe tong", GIO=18.5, SPP=24, W=960) hoac may tu do (CAM="x,y,z,tx,ty,tz,goc;...").
  nuong: bien NHOM="troi dem", CH="A B C" de nuong lai tung phan; ket qua tho nam o $TAM/nha nen `xuat` chay lai khong can nuong."""
import sys, os, math, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from luoi import *; from nuong import Canh, lin; import be_mat, nha_vo, nha_do, nha_san
from nha_vo import T3
GOC=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RA=os.environ.get('RA') or os.path.join(GOC,'out-nha'); TAM=os.path.join(os.environ.get('TAM','/root/lam/tam'),'nha')
C=Canh('nha',RA,TAM,2048,.0142)
GIAY='#F4F1EA'
def sr(c): c=np.asarray(c,float); return np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)     # khong cat o 1: mau nhuom duoc phep sang hon 1
def nh(mau,anh): return sr(lin(mau)/be_mat.tb(RA,anh))
def vat_lieu():
    v=C.vatlieu
    def tron(d,**k): [v(t,m,**k) for t,m in d.items()]
    def nhuom(anh,d,**k): [v(t,nh(m,anh),anh,**k) for t,m in d.items()]
    v('dat-giay',GIAY); C.vl['dat-giay']['mep']=(15.,13.,4.)
    # nguyen ban
    v('gach',nh('#a3705a','gach'),'gach'); v('qua-tram',(1,1,1),'qua-tram',bong=.35); v('san-xuong-ca',nh('#a88865','xuong-ca'),'xuong-ca',bong=.2); v('da-lat',nh('#c6baa4','da-lat'),'da-lat'); v('dat-vuon',nh('#6b5a45','dat'),'dat'); v('dat',nh('#5d4c3b','dat'),'dat'); v('vo-cay',nh('#8f7a62','vo-cay'),'vo-cay'); v('vo-cay-nho',nh('#7b6550','vo-cay'),'vo-cay')
    v('san-go',nh('#a87a52','van-san'),'van-san'); v('co',nh('#6f7c48','tham'),'tham')
    nhuom('be-tong',{'be-tong':'#a5a19a','mai-be-tong':'#b9b4a9','da-vien':'#b3aca0','san-mai':'#b7b0a4','da-bac':'#cbc3b4','da-buoc':'#a9a396','da-cuoi':'#958e82'})
    nhuom('vua',{'vua-trang':'#e6e0d5','vua-vang':'#cfb58f','mu-tuong':'#d9d3c7','tran-den':'#2a2b2c','diem-trong':'#bdb7aa','song-xam':'#96928a','song-dem':'#31465f','son-cam':'#b8603a','son-dem':'#2f4560','chan-tuong':'#33424f'})
    # son kim loai, nhua: tron
    tron({'thep-den':'#262728','nhua-den':'#2a2a2b','man-hinh-den':'#101113','su-den':'#2a2a2a','long-coc':'#111111','xam-dam':'#5d5e5f'},bong=.35)
    tron({'thep-xanh':'#2f5e4c','thep-cam':'#a2512c','ton-xanh':'#3f6b57','diem-xanh':'#27523f','diem-vien':'#34614c','nhom':'#a9abad','inox':'#b9bab9','dong':'#8f6a37','nep-kinh':'#93aaa2'},bong=.6)
    tron({'xam-nhat':'#d0cec7','nhua-xam':'#b9b7b2','nhua-trang':'#e4e1d9','luoi-xam':'#a9a7a2','luoi-dem':'#33476a','kinh-mo':'#c9d2d0','giay':'#e8e2d4','nen':'#efe3c8','ca-phe':'#5a3b22','su-xanh':'#6f8468','khung-tranh':'#6b4a30','cuong-la':'#5e7038','thuy-tinh-ho':'#aab3b0','lua':'#ffcc77'},bong=.2)
    tron({'chau-xam':'#96948e','chau-toi':'#33363a','chau-trang':'#ded9cf','chau-dong':'#8a5a3a','chu-nau':'#4c2d1c'},bong=.15)
    nhuom('vai',{'vai-dem':'#34486a','vai-reu':'#5b6340','vai-reu2':'#6a7044','vai-cam':'#bd6236','vai-gach':'#b8683f','vai-kem':'#e0d6c2','vai-be':'#bfab87','vai-xam':'#8f8c86','vai-den-o':'#3f3f3d','vai-o-liu':'#7d7c48','vai-o-liu-sang':'#a89f79','vai-xo':'#93a184','vai-xanh':'#4f6480','vai-ghi':'#a3a19b','vai-nau':'#8a5f43'})
    nhuom('go',{'go-soi':'#cfae80','go-nau':'#8d5a33','go-nau-sang':'#b98654','go-dam':'#61402a','go-teak':'#ad7843','go-oc-cho':'#8f5f3d','go-cua':'#8b5a38','go-bien':'#7a4a2c','go-vien':'#80593a'},bong=.2)
    nhuom('tham',{'tham-reu':'#6b7344','tham-xam':'#9c968a','tham-dem':'#31455f','tham-cam':'#bb6a40','tham-vien':'#3b4650','tham-nau':'#87796a','tham-be':'#c4b69d','tham-vien2':'#75695c','tham-day':'#b3946a','tham-ghi':'#8f8e89'})
    for t,m in {'la-cay':(.96,1.,.92),'la-non':(1.04,1.05,.98),'la-cam':(1.5,.86,.62),'dan-may':(1,1,1),'day-dan':(1,1,1)}.items(): v(t,m,'la',la=True)
    for t in('bien','bien-tuong','nen-bien','bien-quay'): v(t,(1,1,1),'bien')
    # vat phat sang (chi may quay thay; den that nam o nhom_den)
    v('bong-sang','#ffffff',phat=(2.4,1.95,1.30),phatNhom='den-nha'); v('bong-am','#ffffff',phat=(2.6,1.85,1.05),phatNhom='den-vuon'); v('day-led','#e8d2ae',phat=(1.7,1.22,.72),phatNhom='den-nha'); v('long-chao','#f3eee2',phat=(.30,.21,.11),phatNhom='den-nha')
    v('chao-vai',nh('#d2b58c','vai'),'vai',phat=(.95,.62,.34),phatNhom='den-nha'); v('chao-sang','#f3e6cc',phat=(.95,.68,.40),phatNhom='den-nha')
    v('ti-vi',(.12,.12,.12),'bien',phat=(.92,.92,.92)); v('man-hinh-dung',(.12,.12,.12),'bien',phat=(.95,.95,.95))
    v('kinh','#c5d3cf',mo=.10); v('tam-mo','#e9ece6',mo=.36); v('kinh-trang','#eef0ea',mo=.42)
    C.tex=['gach','qua-tram','go','van-san','xuong-ca','be-tong','vua','da-lat','tham','dat','vo-cay','vai','la','bien']
def huong(ax,ay,cao): h=math.hypot(ax,ay); c=math.cos(math.radians(cao)); return (-ax/h*c,-ay/h*c,-math.sin(math.radians(cao)))
NANG={'nang-sang':((-.90,-.43),28.,.85,(1.06,.92,.74)),'nang-trua':((.20,-.98),62.,1.0,(1.08,.97,.80)),'nang-chieu':((.85,-.53),14.,.55,(1.30,.78,.40))}
TROI=(.80,.92,1.12); DEM=(.0125,.030,.066); TRANG=((-.55,-.80),46.,1.,(.0085,.0175,.034))
NEN={}
def nhom_den():
    N=C.nhom; am=(1.0,.76,.50); am2=(1.0,.80,.57)
    N('troi',dict(kieu='TROI',mau=TROI,w=1.)); NEN['troi']=TROI
    for t,(h,cao,s,m) in NANG.items(): N(t,dict(kieu='SUN',huong=huong(*h,cao),w=s*math.pi/math.sin(math.radians(cao)),goc=1.6,mau=m)); NEN[t]=tuple(s*x for x in m)
    # ---- den vuon
    D=[]
    P=lambda x,y,z,w,r=.03,m=am:D.append(dict(kieu='POINT',vt=(x,y,z),w=w,r=r,mau=m))
    S=lambda x,y,z,h,w,mo=60,nhoe=.6,r=.03,m=am:D.append(dict(kieu='SPOT',vt=(x,y,z),huong=h,w=w,mo=mo,nhoe=nhoe,r=r,mau=m))
    A=lambda vt,h,ng,co,w,m=am,xoe=180:D.append(dict(kieu='AREA',vt=vt,huong=h,ngang=ng,co=co,w=w,mau=m,xoe=xoe))
    for x,y,z in nha_san.BONG: P(x,y,z-.045,11,.03,(1.0,.70,.40))
    for x,y in((-2.75,-7.36),(1.41,-7.36)): P(x,y,3.02,46,.05)
    P(-1.70,-3.6,2.45,60,.04)
    for x,y,h,w in((-4.45,-4.62,(.12,.30,1),150),(-3.10,-4.55,(-.18,.30,1),130),(-6.2,-3.0,(.05,.25,1),70),(4.72,-2.75,(.22,.42,1),170),(5.75,-2.6,(-.10,.35,1),170),(2.12,-1.95,(.10,.16,1),60),(8.2,-3.0,(.12,0,1),80)): S(x,y,.10,h,w,62,.8,.03,(1.0,.80,.52))
    S(-4.75,-1.665,2.17,(0,.05,1),46,72,.7); S(-4.75,-1.665,1.89,(0,.05,-1),62,78,.7); S(.68,-1.93,.0,(0,.05,1),70,46,.7)
    for x,y in((5.62,-4.0),(7.55,-2.1),(7.5,-5.6)): P(x,y,.33,14,.03)
    N('den-vuon',*D); 
    # ---- den nha
    D=[]
    for y in(3.87,2.93,1.97,1.04,.08): P(-3.5,y,2.735,92,.05,am2)
    s42,c42=math.sin(math.radians(42)),math.cos(math.radians(42)); s48,c48=math.sin(math.radians(50)),math.cos(math.radians(50))
    for i in range(4): S(-1.0,1.95+1.85*((i+.5)/4-.5),2.90,(s42,0,-c42),150,54,.7,.03,am2)
    for i in range(3): S(-1.35+2.35*((i+.5)/3-.5),4.10,2.90,(0,s48*.7,-c48),70,60,.8,.03,am2)
    for i in range(3): S(-1.30+2.35*((i+.5)/3-.5),-.08,2.90,(0,-s48*.8,-c48),90,62,.8,.03,am2)
    led=(1.0,.70,.40)
    A((.955,1.28,2.80),(.55,0,-1),(0,1,0),(2.7,.03),16,led); A((.955,1.28,.90),(.55,0,1),(0,1,0),(2.9,.03),9,led); A((.955,2.84,1.80),(.55,-1,0),(0,0,1),(1.5,.03),9,led); A((.955,-.28,1.80),(.55,1,0),(0,0,1),(1.5,.03),9,led)
    A((-4.5,4.700,1.240),(0,-.12,1),(1,0,0),(8.5,.018),30,led); A((.75,1.25,.662),(-.15,0,-1),(0,1,0),(3.5,.02),12,led); A((.905,1.40,1.67),(-1,0,0),(0,1,0),(1.96,1.10),16,(.95,.98,1.0))
    P(-7.3,1.6,2.9,150,.12,am2)                                                     # den tran khuat dau phong (ngoai khung anh)
    # van phong
    for y in(5.14,4.31,3.49): P(6.18,y,2.265,86,.05,am2)
    Y=lambda q:4.35-2.53*q; Z=lambda t:.92+(1-t)*1.23
    for a,b,t0,h,w in((.231,.787,.285,-1,7.5),(.231,.787,.785,1,4.5),(.045,.43,.065,-1,4),(.46,.785,.065,-1,3.6),(.815,.95,.065,-1,1.8),(.045,.205,.262,-1,1.8),(.24,.50,.83,-1,2.2),(.525,.775,.83,-1,2.2),(.045,.205,.80,-1,1.4),(.80,.965,.48,-1,2.0)): A((8.955,(Y(a)+Y(b))/2,Z(t0)),(.55,0,h),(0,1,0),(abs(Y(a)-Y(b))*.92,.02),w,led)
    for y in(.25,1.45,2.65,3.85,5.05,6.25): S(1.915,y,3.02,(0,0,-1),120,92,.8,.035,(1.0,.86,.68))
    P(4.23,1.11,2.31,64,.045,am); S(7.4,1.9,3.16,(.25,-.25,-1),110,86,.8,.04,am2); S(5.0,6.2,3.16,(0,.45,-1),110,86,.8,.04,am2); P(4.55,7.08,.835,3.,.02,am)
    # tang tren
    for x,y,z,w in((5.84,5.43,2.59,120),(5.84,4.71,2.59,120),(7.62,2.80,2.71,100),(4.6,2.80,2.71,100),(6.04,2.52,2.72,95),(7.45,2.52,2.72,95),(4.5,2.52,2.72,95)): S(x,y,T3+z,(0,(.18 if y>2.6 else -.30),-1),w,98,.8,.035,am2)
    P(8.04,5.716,T3+1.05,30,.05,am); P(5.34,2.86,T3+1.05+.145,3.2,.02,am); S(2.3,5.6,T3+2.95,(0,.55,-1),110,84,.8,.05,am2); S(7.9,4.3,T3+2.95,(.15,.35,-1),90,90,.8,.06,am2)
    for x in(5.22,6.52): A((x,.40,T3+1.04),(0,1,-.1),(1,0,0),(.58,.33),3.2,(.86,.95,1.0))
    N('den-nha',*D)
    for q in('den-vuon','den-nha'): NEN[q]=(0,0,0)
    h,cao,s,m=TRANG; N('dem',dict(kieu='TROI',mau=DEM,w=1.),dict(kieu='SUN',huong=huong(*h,cao),w=math.pi/math.sin(math.radians(cao)),goc=22,mau=m)); NEN['dem']=tuple(a+b for a,b in zip(DEM,m))
    C.den={t:C.den[t] for t in('troi','nang-sang','nang-trua','nang-chieu','den-vuon','den-nha','dem')}
GIO=[(7.,dict(troi=.55,**{'nang-sang':.64,'den-nha':.22})),(9.,dict(troi=.55,**{'nang-sang':.60,'nang-trua':.04,'den-nha':.25})),(11.,dict(troi=.52,**{'nang-sang':.10,'nang-trua':.48,'den-nha':.28})),(13.,dict(troi=.52,**{'nang-trua':.56,'den-nha':.30})),(15.,dict(troi=.47,**{'nang-trua':.36,'nang-chieu':.40,'den-nha':.38})),
     (16.5,dict(troi=.34,**{'nang-chieu':1.05,'den-nha':.55,'den-vuon':.12})),(17.6,dict(troi=.15,**{'nang-chieu':.62,'den-nha':.85,'den-vuon':.62,'dem':.7})),(18.6,dict(troi=.035,**{'den-nha':1.,'den-vuon':1.,'dem':1.1})),(21.,dict(**{'den-nha':1.,'den-vuon':1.,'dem':1.}))]
def he_gio(h):
    H=[g for g,_ in GIO]; return {t:round(float(np.interp(h,H,[d.get(t,0.) for _,d in GIO])),4) for t in C.den}
def nhin(mat,yaw,pitch): y,p=math.radians(yaw),math.radians(pitch); return [round(float(a+b),5) for a,b in zip(mat,(math.cos(p)*math.sin(y),math.cos(p)*math.cos(y),math.sin(p)))]
BO={'mai-cafe':1,'mai-tren':1,'tang-tren':1}; BO2={'mai-cafe':1,'mai-tren':1}
def moc():
    L=[('tong',(-15,-21,15),(0,-.5,1.2),49.29,{},7.),('cao-san',(-3.4,-14.2,8.6),(-1.2,-4.7,.3),58,{},17.2),('anh-san',(-.60,-10.38,1.70),(.2,.24),75.8,{},19.),
       ('cao-cafe',(-4.6,-6.4,8.7),(-3.9,1.75,.5),60,BO,9.),('anh-cafe',(-7.428,1.510,1.567),(89.09,-5.83),73.13,BO,18.),('cao-van-phong',(5.4,-5.6,9.4),(5.5,3.3,.4),58,BO,11.),('anh-van-phong',(6.268,7.201,1.431),(178.36,-4.23),90.58,BO,18.),
       ('cao-tren',(4.6,-5.6,T3+9.2),(5.1,3.35,T3+.4),56,BO2,15.),('anh-tren',(3.10,4.266,T3+1.406),(87.11,-6.36),85.78,BO2,18.),('tong-dem',(-15,-21,15),(0,-.5,1.2),49.29,{},20.5)]
    for t,m,n,g,nha,gio in L: C.moc.append(dict(ten=t,mat=[float(x) for x in m],nhin=[float(x) for x in n] if len(n)==3 else nhin(m,*n),gocNgang=g,nhac=nha,gio=gio,heSo=he_gio(gio)))
def dung():
    vat_lieu(); V=nha_vo
    for f in(V.san_ngoai,V.vo_quan,V.cua_quan,V.mai_cafe,V.vo_van_phong,V.cua_luoi,V.vach_kinh,V.vo_tang_tren,V.kinh_tang_tren,V.mai_tren,nha_do.quan,nha_do.van_phong,nha_do.tang_tren,nha_san.san): f(C)
    nhom_den(); moc()
    C.ch={'A':lambda m:True,'B':lambda m:m['roi'] not in BO,'C':lambda m:m['roi'] not in BO2}
    C.hs=he_gio(7.); C.nen=NEN; C.nenmau=lin(GIAY)
    thieu={t for m in C.mon for t in ({a for q in m['mieng'] for a in q.mv} if m['khoi']=='mat' else {p.m for p in m['phan']})}-set(C.vl); assert not thieu,('thieu vat lieu',thieu)
def xuat():
    nen=[NEN[t] for t in C.den]; al=lin(GIAY)
    return C.xuat(nen_=lambda B,nhoms:nen,them=dict(nenMau=[round(float(x),5) for x in al],gio=[dict(h=h,he={t:d.get(t,0.) for t in C.den}) for h,d in GIO],gioDau=7))
def cfg(m): return {0:'A',3:'B',2:'C'}[len(m['nhac'])]
if __name__=='__main__':
    a=sys.argv[1:] or ['nuong','xuat','ve']; dung()
    D={m['ten']:sum(len(p.V) for p in m['phan']) for m in C.mon if m['khoi']=='dinh'}; print('DINH',sum(D.values()),dict(sorted(D.items(),key=lambda q:-q[1])),flush=True)
    dt={m['ten']+'/'+m['ch']:round(sum(q.w*q.h*q.do**2 for q in m['mieng']),1) for m in C.mon if m['khoi']=='mat'}; print('MAT m2 quy doi',round(sum(dt.values())),dt,flush=True)
    E=os.environ
    if 'chieu' in a: C.lap(); C.kiem_chieu()
    if 'thu' in a:
        C.lap(); w=int(E.get('W',960)); spp=int(E.get('SPP',24)); h=int(E.get('H',w*5//8)); gio=E.get('GIO')
        if E.get('CAM'):
            for i,c in enumerate(E['CAM'].split(';')):
                q=[float(x) for x in c.split(',')[:7]]; an={'A':(),'B':tuple(BO),'C':tuple(BO2)}[E.get('CH','A')]; C.ve(os.path.join(TAM,'cam-%d.png'%i),dict(mat=q[:3],nhin=q[3:6],gocNgang=q[6]),he_gio(float(gio or 9)),spp=spp,w=w,h=h,an=an)
        else:
            for m in C.moc:
                if not E.get('MOC') or m['ten'] in E['MOC'].split(): C.ve(os.path.join(TAM,'thu-%s.png'%m['ten']),m,he_gio(float(gio)) if gio else m['heSo'],spp=spp,w=w,h=h,an=() if E.get('DONG') else tuple(m['nhac'])); print('ve',m['ten'],flush=True)
    if 'nuong' in a: C.nuong(E['NHOM'].split() if E.get('NHOM') else None,spp_mat=int(E.get('SM',48)),spp_dinh=int(E.get('SD',128)),chs=E['CH'].split() if E.get('CH') else None)
    elif 'xuat' in a: C.lap()
    if 'xuat' in a: xuat()
    if 've' in a:
        C.lap()
        for m in C.moc:
            if not E.get('MOC') or m['ten'] in E['MOC'].split(): C.ve(os.path.join(TAM,'cycles-%s.png'%m['ten']),m,m['heSo'],spp=int(E.get('SPP',96)),an=tuple(m['nhac'])); print('ve',m['ten'],flush=True)
