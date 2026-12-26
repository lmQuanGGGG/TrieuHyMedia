"""Ngoi nha Hy Garden nhac mai: be mat, bay nhom den, cau hinh nuong, moc may quay.
Chay: python -W ignore nha.py [chieu] [thu] [nuong] [xuat] [ve]
  thu : dung nhanh vai moc (MOC="anh-cafe tong", GIO=18.5, SPP=24, W=960) hoac may tu do (CAM="x,y,z,tx,ty,tz,goc;...").
  nuong: bien NHOM="troi dem", CH="A B C" de nuong lai tung phan; ket qua tho nam o $TAM/nha nen `xuat` chay lai khong can nuong."""
import sys, os, json, math, numpy as np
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
    v('gach',nh('#935f43','gach'),'gach'); v('qua-tram',(1,1,1),'qua-tram',bong=.35); v('san-xuong-ca',nh('#8e7965','xuong-ca'),'xuong-ca',bong=.2); v('da-lat',nh('#c6baa4','da-lat'),'da-lat'); v('dat-vuon',nh('#6b5a45','dat'),'dat'); v('dat',nh('#5d4c3b','dat'),'dat'); v('vo-cay',nh('#927a5e','vo-cay'),'vo-cay'); v('vo-cay-nho',nh('#7b6550','vo-cay'),'vo-cay')
    v('san-go',nh('#a08050','van-san'),'van-san'); v('ban-teak',nh('#a5793f','van-san'),'van-san'); v('co',nh('#6f7c48','tham'),'tham')
    nhuom('be-tong',{'be-tong':'#a5a19a','mai-be-tong':'#b9b4a9','da-vien':'#b3aca0','san-mai':'#8d7d6b','da-bac':'#cbc3b4','bac-thang':'#6f6a63','da-buoc':'#a9a396','da-cuoi':'#958e82'})
    nhuom('vua',{'vua-trang':'#e6e0d5','vua-vang':'#bd925f','mu-tuong':'#d9d3c7','tran-den':'#444442','diem-trong':'#bdb7aa','song-xam':'#96928a','song-dem':'#212e44','son-cam':'#b05c2e','son-dem':'#1f2e47','chan-tuong':'#33424f'})
    # son kim loai, nhua: tron
    tron({'thep-den':'#2d2e2f','thep-thang':'#1d1e1f','nhua-den':'#2a2a2b','man-hinh-den':'#101113','su-den':'#2a2a2a','long-coc':'#111111','xam-dam':'#5d5e5f'},bong=.35)
    tron({'thep-xanh':'#22503f','ton-xanh':'#3f6b57','diem-xanh':'#27523f','diem-vien':'#34614c','nhom':'#a9abad','inox':'#b9bab9','dong':'#8f6a37','nep-kinh':'#93aaa2'},bong=.6)
    tron({'xam-nhat':'#d0cec7','nhua-xam':'#aeaca7','nhua-trang':'#e4e1d9','luoi-xam':'#918f8a','luoi-den':'#14161a','kinh-mo':'#c9d2d0','giay':'#e8e2d4','nen':'#efe3c8','ca-phe':'#5a3b22','su-xanh':'#6f8468','su-kem':'#b3aa8a','khung-tranh':'#6b4a30','cuong-la':'#5e7038','thuy-tinh-ho':'#aab3b0','lua':'#ffcc77'},bong=.2)
    tron({'chau-xam':'#8b8780','chau-toi':'#33363a','chau-trang':'#ded9cf','chau-dong':'#8a5a3a','chau-dong2':'#4a3a2b','chu-nau':'#23140c'},bong=.15)
    nhuom('vai',{'vai-dem':'#1f2a40','vai-reu':'#666533','vai-reu2':'#4e5138','vai-reu3':'#505030','vai-cam':'#b85d2c','vai-gach':'#893f25','vai-kem':'#e0d6c2','vai-be':'#bfab87','vai-xam':'#7f7c76','vai-den-o':'#3f3f3d','vai-den':'#191b20','vai-o-liu':'#6f6e36','vai-o-liu-sang':'#9b8d62','vai-xo':'#93a184','vai-xanh':'#3e4c62','vai-ghi':'#716862','vai-nau-nhat':'#a08d78','vai-nau':'#936843','vai-o-liu-nau':'#816d4c'})
    nhuom('go',{'go-soi':'#cfae80','go-nau':'#8d5a33','go-nau-sang':'#9d6637','go-dam':'#50372a','go-teak':'#a37444','go-oc-cho':'#80593f','go-cua':'#8d5d33','go-bien':'#331e10','go-vien':'#80593a','thep-cam':'#8b5729'},bong=.2)
    nhuom('tham',{'tham-reu':'#7e794d','tham-xam':'#988f82','tham-dem':'#1c2436','tham-cam':'#d86a20','tham-vien':'#3b4650','tham-nau':'#93857a','tham-be':'#d8c2a5','tham-vien2':'#75695c','tham-day':'#926f41','tham-ghi':'#8f8e89'})
    for t,m in {'la-cay':(.96,1.,.92),'la-non':(1.04,1.05,.98),'la-cam':(1.5,.86,.62),'dan-may':(1,1,1),'day-dan':(1,1,1)}.items(): v(t,m,'la',la=True)
    for t in('bien','bien-tuong','bien-quay'): v(t,(1,1,1),'bien')
    v('bien-quay',(1,1,1),'bien',phat=(.55,.55,.55),phatNhom='den-nha')
    v('nen-bien',(.93,.76,.57),'bien')
    # vat phat sang (chi may quay thay; den that nam o nhom_den)
    v('bong-sang','#ffffff',phat=(1.5,1.22,.84),phatNhom='den-nha'); v('bong-am','#ffffff',phat=(1.45,.86,.36),phatNhom='den-vuon'); v('kinh-am','#d8cbb2',phat=(1.10,.66,.27),phatNhom='den-vuon'); v('day-led','#e8d2ae',phat=(1.7,1.22,.72),phatNhom='den-nha'); v('long-chao','#f3eee2',phat=(.36,.25,.13),phatNhom='den-nha')
    v('chao-vai',nh('#8f7048','vai'),'vai',phat=(.26,.145,.055),phatNhom='den-nha'); v('nen-chay','#efe3c8',phat=(.75,.36,.09),phatNhom='den-vuon'); v('chao-sang','#f3e6cc',phat=(.62,.42,.22),phatNhom='den-nha')
    v('dan-den',(1,1,1),'la',la=True,phat=(1.05,.72,.46),phatNhom='den-nha'); v('vanh-may',nh('#a87443','go'),'go',phat=(.95,.62,.33),phatNhom='den-nha')      # den long may: vo dan sang len tu ben trong
    v('ti-vi',(.12,.12,.12),'bien',phat=(.92,.92,.92)); v('man-hinh-dung',(.12,.12,.12),'bien',phat=(.95,.95,.95))
    v('kinh','#c5d3cf',mo=.10); v('kinh-khoi','#1f2424',mo=.58); v('tam-mo',nh('#cfc3a2','be-tong'),'be-tong',mo=.27,sang=1.25); v('kinh-trang','#eef0ea',mo=.42)
    C.tex=['gach','qua-tram','go','van-san','xuong-ca','be-tong','vua','da-lat','tham','dat','vo-cay','vai','la','bien']
def huong(ax,ay,cao): h=math.hypot(ax,ay); c=math.cos(math.radians(cao)); return (-ax/h*c,-ay/h*c,-math.sin(math.radians(cao)))
NANG={'nang-sang':((-.90,-.43),28.,.85,(1.06,.92,.74)),'nang-trua':((.20,-.98),62.,1.0,(1.08,.97,.80)),'nang-chieu':((.85,-.53),14.,.55,(1.30,.78,.40))}
TROI=(.80,.92,1.12); DEM=(.0125,.030,.066); TRANG=((-.55,-.80),46.,1.,(.0085,.0175,.034))
NEN={}
def nhom_den():
    N=C.nhom; am=(1.0,.76,.50); am2=(1.0,.80,.57); am3=(1.0,.83,.70); VANG=(1.0,.47,.105)      # am3: den quan trang hon den van phong, nhu anh
    N('troi',dict(kieu='TROI',mau=TROI,w=1.)); NEN['troi']=TROI
    for t,(h,cao,s,m) in NANG.items(): N(t,dict(kieu='SUN',huong=huong(*h,cao),w=s*math.pi/math.sin(math.radians(cao)),goc=1.6,mau=m)); NEN[t]=tuple(s*x for x in m)
    # ---- den vuon
    D=[]
    P=lambda x,y,z,w,r=.03,m=am:D.append(dict(kieu='POINT',vt=(x,y,z),w=w,r=r,mau=m))
    S=lambda x,y,z,h,w,mo=60,nhoe=.6,r=.03,m=am:D.append(dict(kieu='SPOT',vt=(x,y,z),huong=h,w=w,mo=mo,nhoe=nhoe,r=r,mau=m))
    A=lambda vt,h,ng,co,w,m=am,xoe=180:D.append(dict(kieu='AREA',vt=vt,huong=h,ngang=ng,co=co,w=w,mau=m,xoe=xoe))
    for x,y,z in nha_san.BONG: P(x,y,z-.045,14,.03,VANG)
    for x,y in((-2.75,-7.36),(1.41,-7.36)): P(x,y,3.02,74,.05,VANG)
    P(-1.70,-3.6,2.45,82,.04,VANG); P(-1.82,-6.62,.485,1.1,.012,(1.0,.52,.16))
    for x,y,h,w in((-4.45,-4.62,(.12,.30,1),215),(-3.10,-4.55,(-.18,.30,1),190),(-6.2,-3.0,(.05,.25,1),70),(4.72,-2.75,(.22,.42,1),235),(5.75,-2.6,(-.10,.35,1),225),(2.12,-1.95,(.10,.16,1),60),(8.2,-3.0,(.12,0,1),80),(7.0,-5.75,(.12,-.16,1),105)): S(x,y,.10,h,w*1.15,62,.8,.03,(1.0,.52,.15))
    S(1.55,-3.25,2.95,(0,.08,-1),150,124,.9,.06,VANG); S(3.02,-5.52,.03,(.05,.10,1),16,50,.8,.03,VANG)      # loi da truoc quan, chan cot gian
    S(-4.75,-1.665,2.17,(0,.05,1),17,72,.7,.03,(1.0,.60,.24)); S(-4.75,-1.665,1.89,(0,.05,-1),22,78,.7,.03,(1.0,.60,.24)); S(.68,-1.93,.0,(0,.05,1),70,46,.7,.03,(1.0,.52,.15))
    for x,y in((5.62,-4.0),(7.55,-2.1),(7.5,-5.6)): P(x,y,.33,14,.03)
    N('den-vuon',*D); 
    # ---- den nha
    D=[]
    for y in(3.92,2.93,1.97,1.04,.08): P(-3.5,y,2.732,80,.05,am3)
    s42,c42=math.sin(math.radians(42)),math.cos(math.radians(42)); s48,c48=math.sin(math.radians(50)),math.cos(math.radians(50))
    for i in range(4): S(-1.0,1.95+1.85*((i+.5)/4-.5),2.90,(s42,0,-c42),105,54,.7,.03,am3)
    for i in range(3): S(-1.50+2.35*((i+.5)/3-.5),4.10,2.90,(-.30,s48*.7,-c48),26,60,.8,.03,am3)
    for i in range(3): S(-1.30+2.35*((i+.5)/3-.5),-.08,2.90,(0,-s48*.8,-c48),90,62,.8,.03,am3)
    led=(1.0,.70,.40)
    A((.955,1.28,2.80),(.55,0,-1),(0,1,0),(2.7,.03),5,led); A((.955,1.28,.90),(.55,0,1),(0,1,0),(2.9,.03),3.6,led); A((.955,2.84,1.80),(.55,-1,0),(0,0,1),(1.5,.03),3.6,led); A((.955,-.28,1.80),(.55,1,0),(0,0,1),(1.5,.03),3.6,led)
    A((-4.5,4.700,1.240),(0,-.12,1),(1,0,0),(8.5,.018),9.5,led); A((.75,1.25,.662),(-.15,0,-1),(0,1,0),(3.5,.02),12,led); A((.905,1.40,1.67),(-1,0,0),(0,1,0),(1.96,1.10),16,(.95,.98,1.0))
    P(-7.3,1.2,2.9,46,.12,am3); S(-.75,-.95,2.92,(.62,.02,-1),62,62,.8,.03,am3)                                                     # den tran khuat dau phong (ngoai khung anh)
    # van phong
    for y in(5.14,4.31,3.49): P(6.18,y,2.262,98,.05,am2)
    Y=lambda q:nha_do.YB-2.33*q; Z=lambda t:nha_do.ZB+(1-t)*1.17; hop_=(1.0,.60,.27)
    for a,b,t0,h,w in((.235,.783,.285,-1,1.7),(.045,.43,.065,-1,1.35),(.46,.785,.065,-1,1.2),(.815,.95,.065,-1,.55),(.045,.205,.935,1,.6),(.24,.50,.935,1,.85),(.525,.775,.935,1,.85),(.80,.965,.485,-1,.35)): A((8.955,(Y(a)+Y(b))/2,Z(t0)),(.55,0,h),(0,1,0),(abs(Y(a)-Y(b))*.92,.02),w,hop_)
    A((8.948,nha_do.YB-.268,nha_do.ZB+.5646),(1,0,0),(0,1,0),(.36,.54),1.3,hop_); A((8.970,Y(.505),Z(.60)+.1345),(1,0,0),(0,1,0),(1.20,.24),1.6,hop_)      # hat sau nut phat va sau chu TRIEU HY
    A((8.45,Y(.505),Z(.52)),(1,0,0),(0,1,0),(1.1,.36),1.0,hop_,60)          # anh diu len o giua cho chu doc ro
    for y in nha_do.DEN_HL: S(1.86,y,2.49,(-.30,0,-1),74,116,.8,.035,(1.0,.87,.72))
    P(4.23,1.11,2.27,64,.045,am); S(4.23,1.11,2.11,(.06,-.05,-1),140,128,.7,.05,am); S(7.4,1.9,3.16,(.15,-.50,-1),150,92,.8,.04,am2); S(5.0,6.2,3.16,(0,.45,-1),110,86,.8,.04,am2); S(4.75,4.7,3.16,(.05,0,-1),150,100,.8,.05,am2); S(7.95,6.0,3.16,(.10,-.05,-1),170,100,.8,.05,am2); P(4.55,7.08,.835,3.,.02,am)
    # tang tren
    for x,y,z,w in((5.84,5.43,2.59,165),(5.84,4.71,2.59,165),(7.62,2.80,2.71,130),(4.6,2.80,2.71,130),(6.04,2.52,2.72,38),(7.45,2.52,2.72,38),(4.5,2.52,2.72,38)): S(x,y,T3+z,(0,(.18 if y>2.6 else -.30),-1),w,98,.8,.035,am2)
    P(8.40,5.77,T3+.925,21,.03,(1.0,.66,.34)); P(5.35,2.83,T3+1.05+.145,2.0,.02,am); A((6.02,5.0,T3+3.78),(1,0,-.16),(0,1,0),(4.2,1.0),58,(.93,.97,1.0),110); S(6.45,5.2,T3+3.95,(.05,.95,-1),105,94,.9,.22,(.96,.97,1.0));      # den gieng thang: anh sang trung tinh roi xuong mang tuong be tong cao
    S(2.3,5.6,T3+2.95,(0,.55,-1),140,84,.8,.05,am2); S(7.9,4.3,T3+2.95,(.15,.35,-1),38,90,.8,.06,am2)
    for x in(5.22,6.52): A((x,.40,T3+1.04),(0,1,-.1),(1,0,0),(.58,.33),3.2,(.86,.95,1.0))
    for d in D:
        if d['kieu']!='TROI' and d['vt'][2]>T3-.02: d['roi']='tang-tren'      # den tang tren di theo tang tren: nhac len roi thi khong con roi xuong van phong
    N('den-nha',*D)
    for q in('den-vuon','den-nha'): NEN[q]=(0,0,0)
    h,cao,s,m=TRANG; N('dem',dict(kieu='TROI',mau=DEM,w=1.),dict(kieu='SUN',huong=huong(*h,cao),w=math.pi/math.sin(math.radians(cao)),goc=22,mau=m)); NEN['dem']=tuple(a+b for a,b in zip(DEM,m))
    C.den={t:C.den[t] for t in('troi','nang-sang','nang-trua','nang-chieu','den-vuon','den-nha','dem')}
GIO=[(7.,dict(troi=.55,**{'nang-sang':.64,'den-nha':.22})),(9.,dict(troi=.55,**{'nang-sang':.60,'nang-trua':.04,'den-nha':.25})),(11.,dict(troi=.52,**{'nang-sang':.10,'nang-trua':.48,'den-nha':.28})),(13.,dict(troi=.52,**{'nang-trua':.56,'den-nha':.30})),(15.,dict(troi=.47,**{'nang-trua':.36,'nang-chieu':.40,'den-nha':.38})),
     (16.5,dict(troi=.34,**{'nang-chieu':1.05,'den-nha':.55,'den-vuon':.12})),(17.6,dict(troi=.23,**{'nang-chieu':.50,'den-nha':.85,'den-vuon':.62,'dem':.7})),(18.7,dict(troi=.022,**{'den-nha':1.,'den-vuon':1.,'dem':1.05})),(21.,dict(**{'den-nha':1.,'den-vuon':1.,'dem':1.}))]
def he_gio(h):
    H=[g for g,_ in GIO]; return {t:round(float(np.interp(h,H,[d.get(t,0.) for _,d in GIO])),4) for t in C.den}
def nhin(mat,yaw,pitch): y,p=math.radians(yaw),math.radians(pitch); return [round(float(a+b),5) for a,b in zip(mat,(math.cos(p)*math.sin(y),math.cos(p)*math.cos(y),math.sin(p)))]
BO={'mai-cafe':1,'mai-tren':1,'tang-tren':1}; BO2={'mai-tren':1}      # cum nhac o tung moc
NK={'A':[],'B':['mai-cafe','mai-tren','tang-tren'],'C':['mai-cafe','mai-tren']}      # cum bo ra luc nuong
QUA={'anh-cafe':(-7.9,1.47,5.2),'anh-van-phong':(7.5,6.9,6.0),'anh-tren':(2.6,4.2,8.6)}      # diem lai: may tu tren cao sa xuong goc anh theo duong cong, khong xuyen tuong
KHOP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'khop-anh.json'); KHOP=json.load(open(KHOP)) if os.path.exists(KHOP) else {}      # he so giai tu anh that (khop_anh.py)
def moc():
    L=[('tong',(-15,-21,15),(0,-.5,1.2),60.,{},7.),('cao-san',(-3.4,-14.2,8.6),(-1.2,-4.7,.3),58,{},17.2),('anh-san',(-.60,-10.38,1.70),(.2,.24),75.8,{},19.),
       ('cao-cafe',(-11.9,1.2,8.3),(-3.0,1.6,.75),56,BO,9.),('anh-cafe',(-7.428,1.510,1.567),(89.09,-5.83),73.13,BO,19.),('cao-van-phong',(6.5,11.0,9.3),(6.0,3.2,.55),54,BO,11.),('anh-van-phong',(6.268,7.201,1.431),(178.36,-4.23),90.58,BO,19.),
       ('cao-tren',(-2.5,3.55,T3+8.7),(5.8,3.75,T3+.3),54,BO2,15.),('anh-tren',(3.10,4.266,T3+1.406),(87.11,-6.36),85.78,BO2,17.5),('tong-dem',(-15,-21,15),(0,-.5,1.2),60.,{},20.5)]
    for t,m,n,g,nha,gio in L: C.moc.append(dict(ten=t,mat=[float(x) for x in m],nhin=[float(x) for x in n] if len(n)==3 else nhin(m,*n),gocNgang=g,nhac=nha,gio=gio,heSo=he_gio(gio)))
    for m in C.moc:                                         # goc ngang, goc dung nho nhat van thay tron nha, cho khung doc va khung ngang
        if m['ten'].startswith('tong'): m['vua']=[47,38]
        m['nuongKhi']=NK[cfg(m)]
        if m['ten'] in QUA: m['qua']=list(QUA[m['ten']])
        if m['ten'] in KHOP: m['tanAnh']=dict(nhac={},heSo={t:KHOP[m['ten']].get(t,0.) for t in C.den})      # trang thai de tan vao anh that: mai khep lai, tran den nhu anh
VA=True      # them mat sau cho cac khe ho (mat-lung.json, do bang va_lung.py)
def dung():
    vat_lieu(); V=nha_vo
    for f in(V.san_ngoai,V.vo_quan,V.cua_quan,V.mai_cafe,V.vo_van_phong,V.cua_luoi,V.vach_kinh,V.vo_tang_tren,V.kinh_tang_tren,V.mai_tren,nha_do.quan,nha_do.van_phong,nha_do.tang_tren,nha_san.san): f(C)
    C.cat_khuat(); VA and C.va_lung(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mat-lung.json')); nhom_den(); moc()
    C.ch={k:(lambda m,k=k:m['roi'] not in NK[k]) for k in NK}
    C.muc={'den-vuon':5.,'den-nha':4.4}      # cao hon muc 99,7%: giu quang sang canh bong den tren xa va tren tuong
    C.hs=he_gio(7.); C.nen=NEN; C.nenmau=lin(GIAY)
    thieu={t for m in C.mon for t in ({a for q in m['mieng'] for a in q.mv} if m['khoi']=='mat' else {p.m for p in m['phan']})}-set(C.vl); assert not thieu,('thieu vat lieu',thieu)
TRONG=[((-8.97,-1.47,-.1),(1.02,4.74,3.3)),((1.22,-.56,-.1),(9.02,7.32,3.3)),((1.165,-.56,3.3),(9.02,7.32,6.45))]      # long quan, long van phong va hanh lang, long tang tren
def xuat():
    nen=[NEN[t] for t in C.den]; al=lin(GIAY)
    C.them_dinh=int(os.environ.get('THEM',900))       # dinh cho phep them khi chia nho luoi theo anh sang
    return C.xuat(nen_=lambda B,nhoms:nen,them=dict(nenMau=[round(float(x),5) for x in al],gio=[dict(h=h,he={t:d.get(t,0.) for t in C.den}) for h,d in GIO],gioDau=7))
def cfg(m): return {0:'A',3:'B',1:'C'}[len(m['nhac'])]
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
                q=[float(x) for x in c.split(',')[:7]]; an=tuple(NK[E.get('CH','A')]); C.ve(os.path.join(TAM,'cam-%d.png'%i),dict(mat=q[:3],nhin=q[3:6],gocNgang=q[6]),he_gio(float(gio or 9)),spp=spp,w=w,h=h,an=an)
        else:
            for m in C.moc:
                if not E.get('MOC') or m['ten'] in E['MOC'].split(): C.ve(os.path.join(TAM,'thu-%s.png'%m['ten']),m,he_gio(float(gio)) if gio else m['heSo'],spp=spp,w=w,h=h,an=() if E.get('DONG') else tuple(m['nuongKhi'])); print('ve',m['ten'],flush=True)
    if 'nuong' in a: C.nuong(E['NHOM'].split() if E.get('NHOM') else None,spp_mat=int(E.get('SM',48)),spp_dinh=int(E.get('SD',128)),chs=E['CH'].split() if E.get('CH') else None)
    elif 'xuat' in a: C.lap()
    if 'bu' in a and E.get('MAT'): C.nuong_bu_mat(E['MAT'].split(),spp=int(E.get('SM',64)))
    if 'bu' in a or 'nuong' in a: C.nuong_bu(E['NHOM'].split() if E.get('NHOM') else None,spp=int(E.get('SD',160)),trong=TRONG,bu={'':'B','tang-tren':'C'})
    if 'xuat' in a: xuat()
    if 've' in a:
        C.lap()
        for m in C.moc:
            if not E.get('MOC') or m['ten'] in E['MOC'].split():
                p=os.path.join(TAM,'cycles-%s.png'%m['ten'])
                if E.get('LAI') and os.path.exists(p[:-4]+'-trong.png'): os.replace(p[:-4]+'-trong.png',p)       # LAI=1: dung lai hinh trong nha da co, chi ghep lai phan ngoai troi
                if not E.get('LAI') or not os.path.exists(p): C.ve(p,m,m['heSo'],spp=int(E.get('SPP',96)),an=tuple(m['nuongKhi']))
                if m['nuongKhi']: C.ve_ngoai(p,m,m['heSo'],m['nuongKhi'],trong=TRONG,spp=int(E.get('SPP',96)),lai=bool(E.get('LAI')))
                print('ve',m['ten'],flush=True)
