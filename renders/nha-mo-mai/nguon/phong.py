"""Phong chieu CocoDrama: man hinh doc 9:16, ba hang ghe doi, tuong nan go, rem nhung, sau den tuong.
Chay: python -W ignore phong.py [nuong] [xuat] [ve]   (khong tham so = lam ca ba)"""
import sys, os, math, numpy as np, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from luoi import *; from nuong import Canh, lin, srgb; import be_mat
GOC=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RA=os.environ.get('RA') or os.path.join(GOC,'out-phong'); TAM=os.path.join(os.environ.get('TAM','/root/lam/tam'),'phong')
PHIM=os.path.join(RA,'phim-mau.webp')
C=Canh('phong',RA,TAM,2048,.0085); C.noi=.0012
def nhuom(mau,anh): return srgb(np.clip(lin(mau)/be_mat.tb(RA,anh),0,1))      # mau nhuom sao cho trung binh ra dung `mau`
def vat_lieu():
    v=C.vatlieu
    v('oc-cho','#ffffff','oc-cho',bong=.22); v('oc-cho-dam',(.80,.76,.73),'oc-cho',bong=.2); v('oc-cho-sang',(1,1,1),'oc-cho',bong=.3)
    v('ni-den',nhuom('#1f2123','vua'),'vua'); v('tran',nhuom('#33393d','vua'),'vua'); v('vach-man',nhuom('#1d262e','nhung'),'nhung')
    v('nhung-dem',nhuom('#35496a','nhung'),'nhung',bong=.05); v('tham',nhuom('#40454f','tham'),'tham')
    v('vai-cam',nhuom('#ad5a40','vai'),'vai'); v('vai-dem',nhuom('#3a4b63','vai'),'vai'); v('vai-kem',nhuom('#d9cdb8','vai'),'vai'); v('vai-reu',nhuom('#5c6f62','vai'),'vai')
    v('dong','#8f6a37',None,bong=.75); v('dong-toi','#5d4424',None,bong=.6); v('chan-den','#141312',None,bong=.3); v('long-coc','#0b0a0a',None)
    v('chao',nhuom('#7d7058','vai'),'vai',phat=(.70,.45,.235),phatNhom='den-tuong',la=True); v('bong-den','#ffffff',None,phat=(3.2,2.2,1.25),phatNhom='den-tuong')
    v('man','#050505',None,phat=(1,1,1),phatNhom='man-giua',phim=PHIM); v('thuy-tinh','#b9c2c0',None,bong=.95,mo=.22); v('ruou','#8a3d12',None,bong=.8)
X,Y0,H=2.7,-7.4,3.5
SAN=[(-3.55,0.,0.),(-5.05,-3.55,.18),(-7.4,-5.05,.36)]                 # (y sau, y truoc, cao)
def cao(y): return next(z for a,b,z in SAN if a-1e-6<=y<=b+1e-6)

# ------------------------------------------------ vo phong (mat)
def nan(p0,huong,phap,dai,z0,h,cat=(),dau=0.):
    """Tuong nan go dung: buoc 90 mm, thanh 60 mm day 22 mm, khe ni den. p0: goc (x,y) mat ni; huong: doc tuong; phap: ra phong."""
    d=np.array(huong,float);n=np.array(phap,float);p0=np.array(p0,float); P=[];N=[];M=[];U=[]; b,r,w,day=.09,.003,.06,.022; k=int(math.floor((dai+1e-6)/b)); le=(dai-k*b)/2; s=0;ms=[]
    def pt(a,c,nn,m,u): P.append(p0+d*a+n*c);N.append(nn);M.append(m);U.append(u)
    a=0.
    for i in range(k):
        x0=le+i*b+(b-w)/2; x1=x0+w; u0=(i*.377)%1*.9; pt(a,0,n,'ni-den',a); pt(x0,0,n,'ni-den',x0)
        pt(x0,0,-d,'oc-cho',u0); pt(x0,day-r,-d,'oc-cho',u0+day); pt(x0+r,day,n,'oc-cho',u0+day+.004); pt(x1-r,day,n,'oc-cho',u0+day+w-.002); pt(x1,day-r,d,'oc-cho',u0+day+w); pt(x1,0,d,'oc-cho',u0+2*day+w); a=x1
    pt(a,0,n,'ni-den',a); pt(dai,0,n,'ni-den',dai)
    return trai_dai(P,N,h,M,z0=z0,uv=.62,nz=1,uvs=U)
def rem(x0,x1,z0,z1,seed=0):
    """Rem nhung nhieu nep: nep song khong deu, xoe nhe xuong duoi."""
    r=np.random.default_rng(seed); dai=abs(x1-x0); k=int(round(dai/.128)); rong=r.uniform(.85,1.15,k); rong*=dai/rong.sum(); bi=r.uniform(.8,1.15,k+1); ph=r.uniform(-1,1,k+1); K=12; T=[];Yy=[]; x=0
    for i in range(k):
        for j in range(K):
            t=j/K; a=2*math.pi*t; T.append(x+rong[i]*(t+.055*math.sin(2*a))); b=bi[i]*(1-t)+bi[i+1]*t; Yy.append(.052*b*math.cos(a)+.006*math.cos(2*a+ph[i]))
        x+=rong[i]
    T.append(dai);Yy.append(.052*bi[k]); T=np.array(T);Yy=np.array(Yy); s=1 if x1>x0 else -1
    P=np.stack([x0+s*T,-.20-Yy],1); tg=np.gradient(P,axis=0); N=np.stack([tg[:,1],-tg[:,0]],1); N/=np.linalg.norm(N,axis=1,keepdims=True); N*=np.where(N[:,1:2].mean()>0,-1,1)
    le=np.interp(T,[0,.05,dai-.05,dai],[.4,1,1,.4]); P0=P; d=.016; g0=(P[1]-P[0])/np.linalg.norm(P[1]-P[0]); n0=np.array([g0[1],-g0[0]]); n0=n0 if n0@N[0]>0 else -n0
    # mep trong gap lai ra sau thanh go vien: nua nep dau co hai lop, dung gan khong thay mat trai cua vai
    lui=[P[i]-N[i]*d for i in range(K//2+1,0,-1)]; nl=[-N[i] for i in range(K//2+1,0,-1)]; tam_=P[0]-n0*d/2
    for a in np.radians((0,45,90,135)): h=-n0*math.cos(a)-g0*math.sin(a); lui.append(tam_+h*d/2); nl.append(h)
    N=N.copy(); N[0]=n0; P=np.concatenate([lui,P]); N=np.concatenate([nl,N])
    def f(p,ss,t):
        i=np.argmin(np.abs(P0[:,0]-p[0])); q=t/(z1-z0); g=(1-q)**2; return (p[0]+.010*g*math.sin(p[0]*9+seed),-.20+(p[1]+.20)*(.80+.34*g*le[i]+.10*q),p[2])
    # tren rem gom chat hon, duoi xoe
    return trai_dai(P,N,z1-z0,'nhung-dem',z0=z0,uv=.62,nz=5,f=f)
def vo():
    L=[]; sg=[]
    for a,b,z in SAN: L.append(tam((-X,a,z),(1,0,0),(0,1,0),2*X,b-a,'tham',uv=.55))
    L.append(tam((-X,-3.55,0),(1,0,0),(0,0,1),2*X,.18,'tham',uv=.55)); L.append(tam((-X,-5.05,.18),(1,0,0),(0,0,1),2*X,.18,'tham',uv=.55))
    for q in L[-2:]: q.N[:]=(0,1,0); q.T=sua_chieu(q.V,q.N,q.T)
    C.them('san',L,'mat')
    C.them('tran',[tam((-X,0,H),(1,0,0),(0,-1,0),2*X,-Y0,'tran',uv=1.1)],'mat')
    C.them('tuong-trai',[nan((-X,Y0),(0,1),(1,0),-Y0-.36,0,H)],'mat'); C.them('tuong-phai',[nan((X,Y0),(0,1),(-1,0),-Y0-.36,0,H)],'mat')
    q=nan((-X,Y0),(1,0),(0,1),2*X,.36,H-.36); C.them('tuong-sau',[q],'mat')
    L=[tam((-1.02,0,0),(1,0,0),(0,0,1),2.04,H,'vach-man',uv=.62)]                         # vach nhung den sau man hinh
    for q in L: q.N[:]=(0,-1,0); q.T=sua_chieu(q.V,q.N,q.T)
    for s in(-1,1):
        q=tam((s*X,-.36,0),(0,1,0),(0,0,1),.36,H,'vach-man',uv=.62); q.N[:]=(-s,0,0); q.T=sua_chieu(q.V,q.N,q.T); L.append(q)
        q=tam((s*X,0,0),(-s,0,0),(0,0,1),X-1.02,H,'vach-man',uv=.62,do=.35); q.N[:]=(0,-1,0); q.T=sua_chieu(q.V,q.N,q.T); L.append(q)
    C.them('vach-truoc',L,'mat')
    C.them('rem-trai',[rem(-.88,-2.66,.015,3.42,3)],'mat'); C.them('rem-phai',[rem(.88,2.66,.015,3.42,8)],'mat')
# ------------------------------------------------ go vien, dam tran, man hinh
def vien_go():
    L=[]
    for s in(-1,1):
        for a,b,z in SAN: L.append(hop(s*(X-.022),s*(X-.044),a if a>-7.3 else a+.022,min(b,-.36),z,z+.115,'oc-cho-dam',r=.004,uv=.62,go=1,bo='-z '+('-x' if s<0 else '+x')))
        L.append(hop(s*(X-.022),s*(X-.062),Y0+.02,-.36,H-.13,H,'oc-cho-dam',r=.005,uv=.62,go=1,bo='+z '+('-x' if s<0 else '+x')))
        L.append(hop(s*(X-.004),s*(X-.055),-.375,-.33,0,H-.12,'oc-cho-dam',r=.004,uv=.62,go=2,bo='-z +z'))
    L.append(hop(-X+.02,X-.02,Y0+.02,Y0+.062,H-.13,H,'oc-cho-dam',r=.005,uv=.62,go=0,bo='+z -y'))
    L.append(hop(-X,X,-.345,-.315,H-.125,H,'oc-cho-dam',r=.004,uv=.62,go=0,bo='+z'))                  # diem rem
    for y in(-1.55,-3.0,-4.45,-5.9): L.append(hop(-X+.06,X-.06,y-.055,y+.055,H-.13,H,'oc-cho-dam',r=.006,uv=.62,go=0,bo='+z'))
    for y,z in((-3.55,.18),(-5.05,.36)): L.append(hop(-X+.045,X-.045,y-.030,y+.006,z-.030,z+.004,'dong',r=.0025,go=0,bo='-y'))    # nep bac dong thau
    C.them('vien-go',L)
def man_hinh():
    w,h,z0=1.62,2.88,.34; b,d=.024,.066; L=[]
    L.append(hop(-w/2-b,w/2+b,-d,0,z0-b,z0,'oc-cho-sang',r=.003,uv=.62,go=0,bo='+y')); L.append(hop(-w/2-b,w/2+b,-d,0,z0+h,z0+h+b,'oc-cho-sang',r=.003,uv=.62,go=0,bo='+y'))
    for s in(-1,1): L.append(hop(s*w/2,s*(w/2+b),-d,0,z0,z0+h,'oc-cho-sang',r=.003,uv=.62,go=2,bo='+y -z +z'))
    C.them('khung-man',L)
    y=-.058; q=Phan([(-w/2,y,z0),(w/2,y,z0),(w/2,y,z0+h),(-w/2,y,z0+h)],[(0,-1,0)]*4,[(0,0),(1,0),(1,1),(0,1)],[(0,1,2),(0,2,3)],'man'); C.them('man-hinh',[q],loai='man')
# ------------------------------------------------ ghe doi
def nem_kenh(w,prof,n,m,sau=.018,uv=.5,K=4,tat=None):
    """Tam dem may kenh doc: prof la duong (y,z) di tu duoi truoc len dinh roi ra sau; n kenh deu nhau theo be ngang."""
    P=np.array(prof,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); t=np.gradient(P,axis=0); nn=np.stack([t[:,1],-t[:,0]],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)   # ra phia trai khi di doc ho so
    us=[];hh=[];dh=[]
    for i in range(n):
        for j in range(K):
            q=-1+2*j/K; us.append((i+j/K)/n); c=math.sqrt(max(0,1-q*q)); hh.append(c); dh.append(0 if j==0 else -q/max(c,.35))
    us.append(1.);hh.append(0.);dh.append(0.); us=np.array(us);hh=np.array(hh);dh=np.array(dh); b=w/n/2; V=[];N=[];U=[]
    for k in range(len(P)):
        g=sau*(1 if tat is None else tat[k])
        for i in range(len(us)):
            p=P[k]+nn[k]*g*hh[i]; V.append(((us[i]-.5)*w,p[0],p[1])); a=-dh[i]*g/b; v=np.array([a,nn[k][0],nn[k][1]]); N.append(v/np.linalg.norm(v)); U.append((us[i]*w/uv,s[k]/uv))
    V=np.array(V);N=np.array(N); T=luoi_o(len(us)-1,len(P)-1); return Phan(V,N,U,sua_chieu(V,N,T),m)
def nap_ben(prof,x,s,m,uv=.5):
    """Bit dau hoi cua tam dem tai x, phap tuyen huong s."""
    P=np.array(prof,float); c=P.mean(0); V=[(x,*c)]+[(x,*p) for p in P]; K=len(P); T=[(0,1+i,1+(i+1)%K) for i in range(K)]; V=np.array(V); N=np.tile((s,0,0),(len(V),1)).astype(float); return Phan(V,N,V[:,1:]/uv,sua_chieu(V,N,np.array(T)),m)
def cung(cx,cy,r,a0,a1,n): return [(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
def coc(x,y,z,do_=True):
    """Coc thuy tinh thap co chut ruou."""
    L=[xoay([(0,0),(.034,.001),(.037,.088),(.0345,.088),(.031,.012),(0,.012)],14,'thuy-tinh',vat=.001).bien(dich(x,y,z))]
    R=[xoay([(0,.0125),(.0308,.0125),(.0325,.036),(0,.036)],14,'ruou',vat=.0008).bien(dich(x,y,z))] if do_ else []
    return L,R
KINH=[]
def ghe_doi(cx,y_sau,z,mau,goi=None,ph=0,do=()):
    """Ghe doi boc vai: lung may kenh, ba tay go oc cho co cho de ly. Goc: giua mat sau, y huong ve man hinh."""
    L=[]; W=1.80; ws=.67; xs=(-.42,.42); D=.95
    L.append(hop(-.86,.86,.07,.86,0,.065,'chan-den',r=.004,bo='-z +z'))
    # than duoi va mep truoc
    for x in xs: L.append(hop_tron(ws+.02,.76,.215,.028,mau,seg=1,uv=.5,bo='-z -x +x -y').bien(dich(x,.52,.165)))
    # nem ngoi
    for x in xs: L.append(hop_tron(ws,.70,.175,.05,mau,seg=1,phong=.016,uv=.5,rz=.055,bo='-y').bien(dich(x,.575,.352)@quay('x',3)))
    # tua lung kenh doc
    pr=[(.328,.0),(.336,.14),(.330,.30),(.316,.42)]; dinh=cung(.245,.475,.068,5,170,5); tt=[.5,1,1,.85]+[.25,0,0,0,0]+[0]; pr=pr+dinh+[(.172,.40)]
    for x in xs:
        q=nem_kenh(ws,pr,5,mau,sau=.022,tat=tt); M=dich(x,0,.435)@quay('x',0); L.append(q.bien(M)); L+= [nap_ben(pr,s*ws/2,s,mau).bien(M) for s in(-1,1)]
    # goi dau
    for x in xs: L.append(hop_tron(.56,.115,.20,.05,mau,seg=1,phong=.012,uv=.5).bien(dich(x,.268,.905)@quay('x',6)))
    # vo sau: tam boc kenh lon, dinh bo tron, om ra truoc
    po=[(.165,.60),(.165,.90)]+cung(.0975,.925,.0675,10,180,6)+[(.030,.855),(.030,.80),(.030,.45),(.030,.13),(.030,.085)]; tp=[0]*8+[0,.9,1,.9,0]
    L.append(nem_kenh(W-.02,po,15,mau,sau=.026,K=4,tat=tp)); L+=[nap_ben(po,s*(W-.02)/2,s,mau) for s in(-1,1)]
    L.append(hop(-.888,.888,.022,.06,.063,.087,'dong',r=.002,bo='-z +y'))                                   # chi dong chan lung
    # ba tay: hop boc vai + mat go bo goc + vong dong de ly
    for x,w in((-.8325,.135),(0,.165),(.8325,.135)):
        L.append(hop_tron(w-.012,.835,.52,.018,mau,seg=1,uv=.5,bo='-z -y').bien(dich(x,.4825,.325)))
        L.append(dun(bo_goc(w,.83,.035,4),.585,.617,'oc-cho-sang',vat=.004,uv=.62,go=1,chia=.21).bien(dich(x,.515,0)))
        yy=.515+.83/2-.092; L.append(xoay([(.047,.616),(.047,.6225),(.0405,.6225),(.0395,.6185),(.0395,.6175)],20,'dong',vat=.0012).bien(dich(x,yy,0))); L.append(xoay([(.0400,.6180),(0,.6180)],20,'long-coc',vat=.0005).bien(dich(x,yy,0)))
        if x in do or round(x,2) in do: a,b=coc(x,yy,.619); KINH.extend(bien(a,dat(cx,y_sau,z))); L+=b
    if goi:
        for x,m,g in goi: L.append(goi_tua(.44,.42,.17,m).bien(dich(x,.455,.645)@quay('x',14)@quay('y',g)@quay('z',180+g*.8)))
    return bien(gop(L),dat(cx,y_sau,z))
def khan(cx,y,z,m):
    """Khan len vat tren tua lung: buong sau, qua dinh lung, qua goi dau roi buong truoc nem."""
    D=[(-.012,.66),(-.012,.80),(-.008,.925)]+cung(.0975,.925,.0985,170,100,4)+[(.14,1.028),(.20,1.040),(.262,1.042),(.304,1.034),(.338,1.007),(.357,.965),(.367,.90),(.374,.83),(.379,.745)]
    D=np.array(D); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))])
    def f(u,v):
        q=v*l[-1]; yy=np.interp(q,l,D[:,0]); zz=np.interp(q,l,D[:,1]); k=(q-l[0]<.26)-(l[-1]-q<.22)*1.; w=(.006*math.sin(u*31+v*3)+.004*math.sin(u*13+1))*(1 if k else .35)
        x=(u-.5)*.46+.010*math.sin(v*9)+(u-.5)*.03*abs(k); le=.012*math.sin(u*5.1+cx) if k else 0; return (cx+x,y+yy-(abs(w) if k>0 else 0)+(abs(w) if k<0 else 0),z+zz+(w*.5 if k==0 else 0)+le)
    return vo_day(f,10,16,.008,m,uv=.42,vien=True)
def cac_ghe():
    B=1.45
    ds=[('ghe-1-trai',-B,-3.45,0,'vai-cam',[(-.36,'vai-dem',8)],(0,)),('ghe-1-phai',B,-3.45,0,'vai-cam',[(.42,'vai-kem',-10)],(-.83,)),
        ('ghe-2-trai',-B,-4.95,.18,'vai-dem',[(.40,'vai-cam',-9)],(.83,)),('ghe-2-phai',B,-4.95,.18,'vai-dem',[(-.38,'vai-cam',7),(.44,'vai-reu',-6)],()),
        ('ghe-3-trai',-B,-6.45,.36,'vai-cam',[(-.42,'vai-kem',10)],(0,)),('ghe-3-phai',B,-6.45,.36,'vai-cam',[(.38,'vai-dem',-8)],(0,))]
    for ten,x,y,z,m,g,d in ds: C.them(ten,ghe_doi(x,y,z,m,g,do=d))
    C.them('khan',khan(-1.72,-4.95,.18,'vai-kem')+khan(1.86,-6.45,.36,'vai-reu'))
# ------------------------------------------------ den tuong
DEN=[(s,y) for y in(-1.8,-3.9,-6.0) for s in(-1,1)]
def den_tuong():
    L=[];S=[]
    for s,y in DEN:
        z=cao(y)*.0+1.92; xw=s*(X-.022); x=s*(X-.165); t=-s
        L.append(hop(xw,xw+t*.016,y-.045,y+.045,z-.17,z+.10,'dong',r=.004,bo='-x' if s<0 else '+x'))
        L.append(xoay([(0,0),(.018,0),(.018,.010),(.010,.016),(0,.016)],12,'dong',vat=.0015).bien(dich(xw+t*.016,y,z-.10)@quay('y',90*t)))
        L.append(ong(muot([(xw+t*.03,y,z-.10),(xw+t*.085,y,z-.105),(x-t*.012,y,z-.085),(x,y,z-.03),(x,y,z+.015)],3),.0065,'dong',n=6))
        L.append(xoay([(0,.012),(.021,.012),(.021,.020),(.014,.026),(.014,.060),(0,.060)],12,'dong',vat=.0015).bien(dich(x,y,z)))
        L.append(xoay([(.0,.062),(.013,.064),(.024,.085),(.026,.100),(.020,.118),(0,.128)],12,'bong-den',goc=80).bien(dich(x,y,z)))
        # chao vai: hai mat + vien tren duoi, ba nan giu
        r0,r1,z0,z1=.092,.066,z+.015,z+.185
        S.append(xoay([(r0,0),(r0*.74+r1*.26,.26*(z1-z0)),(r0*.48+r1*.52,.52*(z1-z0)),(r0*.24+r1*.76,.76*(z1-z0)),(r1,z1-z0)],22,'chao',uv=.235).bien(dich(x,y,z0)))
        for r,zz in((r0,z0),(r1,z1)): L.append(xoay([(r-.003,-.004),(r+.0022,-.004),(r+.0022,.004),(r-.003,.004),(r-.003,-.004)],22,'dong-toi',vat=0,goc=100).bien(dich(x,y,zz)))
        for a in(20,140,260): L.append(thanh((x,y,z+.060),(x+math.cos(math.radians(a))*(r0*.62+r1*.38-.003),y+math.sin(math.radians(a))*(r0*.62+r1*.38-.003),z+.075),.0016,'dong-toi',n=4))
    C.them('den-tuong',L); C.them('chao-den',S,loai='la',khongbong=True)
def cua():
    """Cua hai lop boc da o tuong sau, nhin ra loi giua."""
    L=[]; y=Y0+.022; z=.36; w,h=1.0,2.12
    for s in(-1,1): L.append(hop(s*w/2,s*(w/2+.07),y,y+.045,z,z+h+.07,'oc-cho-dam',r=.004,uv=.62,go=2,bo='-z -y'))
    L.append(hop(-w/2,w/2,y,y+.045,z+h,z+h+.07,'oc-cho-dam',r=.004,uv=.62,go=0,bo='-y'))
    for i in range(3):
        for j in(-1,1): L.append(hop_tron(w/2-.012,.03,h/3-.014,.012,'vai-dem',seg=1,phong=.008,uv=.5,bo='-y').bien(dich(j*w/4,y+.018,z+h/6+i*h/3)))
    L.append(thanh((.07,y+.075,z+.92),(.07,y+.075,z+1.22),.009,'dong',n=8)); L+= [thanh((.07,y+.03,z+q),(.07,y+.075,z+q),.006,'dong',n=6,nap=False) for q in(.95,1.19)]
    C.them('cua-sau',L)
# ------------------------------------------------ nhom den
def nhom_den():
    am=(1.0,.76,.50); D=[]
    for s,y in DEN:
        x=s*(X-.165); z=1.92
        D.append(dict(kieu='SPOT',vt=(x-s*.02,y,z+.095),huong=(-s*.12,0,1),w=60,r=.04,mo=100,nhoe=.7,mau=am)); D.append(dict(kieu='SPOT',vt=(x-s*.02,y,z+.085),huong=(-s*.12,0,-1),w=74,r=.04,mo=116,nhoe=.75,mau=am))
        D.append(dict(kieu='POINT',vt=(x,y,z+.10),w=.5,r=.03,mau=(1.0,.72,.44)))                     # bong trong chao: chao sang dan ra tu giua
        D.append(dict(kieu='POINT',vt=(x-s*.42,y,z+.12),w=46,r=.12,mau=(1.0,.76,.50)))                 # anh sang loc qua chao vai toa ra phong
    C.nhom('den-tuong',*D)
    w,h,z0=1.62,2.88,.34
    for i,t in enumerate(('man-duoi','man-giua','man-tren')): C.nhom(t,dict(kieu='AREA',vt=(0,-.068,z0+h/3*(i+.5)),huong=(0,-1,0),ngang=(1,0,0),co=(w,h/3),w=4*w*h/3,mau=(1,1,1)))
    C.den={k:C.den[k] for k in('den-tuong','man-tren','man-giua','man-duoi')}
def phim():
    """Khung phim mau 9:16 cat tu anh ung dung CocoDrama trong kho ma (chi de xem thu)."""
    from PIL import Image
    im=Image.open(os.path.join(GOC,'..','..','public','cocodrama','app-player-vi.webp')).convert('RGB'); w,h=im.size; hh=int(w*16/9); im=im.crop((0,72,w,72+hh)).resize((540,960),Image.LANCZOS); os.makedirs(RA,exist_ok=True); im.save(PHIM,'WEBP',quality=84)
    a=lin(np.asarray(im).astype(float)/255); return {t:a[i*320:(i+1)*320].reshape(-1,3).mean(0) for i,t in enumerate(('man-tren','man-giua','man-duoi'))}
VA=True      # them mat sau cho cac khe ho (mat-lung-phong.json, do bang va_lung.py phong)
def dung():
    os.makedirs(RA,exist_ok=True); be_mat.bo_phong(RA); f=phim(); vat_lieu(); vo(); vien_go(); man_hinh(); cac_ghe(); den_tuong(); cua(); C.them('coc',KINH,loai='kinh'); C.cat_khuat(); VA and C.va_lung(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mat-lung-phong.json')); nhom_den()
    C.moc=[dict(ten='cuoi-phong',mat=[.35,-6.9,1.7],nhin=[0,0,1.75],gocNgang=74),dict(ten='loi-giua',mat=[0,-4,1.5],nhin=[0,0,1.75],gocNgang=68),dict(ten='sat-man',mat=[0,-1.9,1.78],nhin=[0,0,1.78],gocNgang=70)]
    hs={'den-tuong':1.0}; hs.update({t:[round(float(x)*9,4) for x in v] for t,v in f.items()}); C.hs=hs; return hs
if __name__=='__main__':
    a=sys.argv[1:] or ['nuong','xuat','ve']; hs=dung()
    v=sum(len(p.V) for m in C.mon if m['khoi']=='dinh' for p in m['phan']); print('DINH',v,{m['ten']:sum(len(p.V) for p in m['phan']) for m in C.mon if m['khoi']=='dinh'})
    if 'chieu' in a: C.lap(); C.kiem_chieu()
    if 'thu' in a:
        C.lap(); 
        ch=os.environ.get('MOC','').split(); cam=os.environ.get('CAM')
        if cam:
            for i,c in enumerate(cam.split(';')): q=[float(x) for x in c.split(',')]; C.ve(os.path.join(TAM,'cam-%d.png'%i),dict(mat=q[:3],nhin=q[3:6],gocNgang=q[6]),hs,spp=int(os.environ.get('SPP',24)),w=int(os.environ.get('W',960)),h=int(os.environ.get('W',960))*5//8)
        for m in ([] if cam else C.moc):
            if not ch or m['ten'] in ch: C.ve(os.path.join(TAM,'thu-%s.png'%m['ten']),m,hs,spp=int(os.environ.get('SPP',24)),w=int(os.environ.get('W',960)),h=int(os.environ.get('W',960))*5//8)
    if 'nuong' in a: C.nuong(spp_mat=int(os.environ.get('SM',64)),spp_dinh=int(os.environ.get('SD',160)))
    elif 'xuat' in a: C.lap()
    if 'xuat' in a: C.them_dinh=int(os.environ.get('THEM',300)); C.xuat()
    if 've' in a:
        C.lap()
        for m in C.moc: C.ve(os.path.join(TAM,'cycles-%s.png'%m['ten']),m,hs,spp=int(os.environ.get('SPP',128)))
