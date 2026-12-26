"""Vo nha Hy Garden: dat, san, tuong, cua kinh, mai. Moi mat lon la mot mieng cua ban do anh sang (`mat`).
Cau hinh nuong: A = dong mai (ngoai that, san, mai), B = bo mai va tang tren (quan, hanh lang, van phong), C = bo mai tren (trong tang tren)."""
import numpy as np, math
from luoi import *
T3=3.3            # san tang tren
G1=1.76           # mot lan lap gach the
# ------------------------------------------------ mat phang theo huong, uv bam theo toa do that de hang gach lien nhau
def _t(goc,u,v,w,h,m,uv,o,lo,do,xo): return tam(goc,u,v,w,h,m,uv=uv,lo=lo,do=do,lech=o,xoay_uv=xo)
def _uv(uv): return uv if isinstance(uv,tuple) else (uv,uv)
def ty(Y,x0,x1,z0,z1,p,m,uv=1.,lo=(),do=1.,le=(0,0)):
    """Tuong Y=const, mat quay ve p (-1 hoac +1). lo: o trong (x0,x1,z0,z1)."""
    a,b=_uv(uv); w,h=x1-x0,z1-z0
    if p<0: return _t((x0,Y,z0),(1,0,0),(0,0,1),w,h,m,uv,(x0/a+le[0],z0/b+le[1]),[(q[0]-x0,q[1]-x0,q[2]-z0,q[3]-z0) for q in lo],do,False)
    return _t((x1,Y,z0),(-1,0,0),(0,0,1),w,h,m,uv,(-x1/a+le[0],z0/b+le[1]),[(x1-q[1],x1-q[0],q[2]-z0,q[3]-z0) for q in lo],do,False)
def tx(X,y0,y1,z0,z1,p,m,uv=1.,lo=(),do=1.,le=(0,0)):
    a,b=_uv(uv); w,h=y1-y0,z1-z0
    if p>0: return _t((X,y0,z0),(0,1,0),(0,0,1),w,h,m,uv,(y0/a+le[0],z0/b+le[1]),[(q[0]-y0,q[1]-y0,q[2]-z0,q[3]-z0) for q in lo],do,False)
    return _t((X,y1,z0),(0,-1,0),(0,0,1),w,h,m,uv,(-y1/a+le[0],z0/b+le[1]),[(y1-q[1],y1-q[0],q[2]-z0,q[3]-z0) for q in lo],do,False)
def tz(Z,x0,x1,y0,y1,p,m,uv=1.,lo=(),do=1.,le=(0,0),goc45=False):
    """San (p>0) hoac mat duoi (p<0)."""
    a,b=_uv(uv); w,h=x1-x0,y1-y0
    if p>0: q=_t((x0,y0,Z),(1,0,0),(0,1,0),w,h,m,uv,(x0/a+le[0],y0/b+le[1]),[(q[0]-x0,q[1]-x0,q[2]-y0,q[3]-y0) for q in lo],do,False)
    else: q=_t((x0,y1,Z),(1,0,0),(0,-1,0),w,h,m,uv,(x0/a+le[0],-y1/b+le[1]),[(q[0]-x0,q[1]-x0,y1-q[3],y1-q[2]) for q in lo],do,False)
    if goc45: c=math.sqrt(.5); q.U=np.stack([(q.U[:,0]-q.U[:,1])*c,(q.U[:,0]+q.U[:,1])*c],1)
    return q
def quay_mieng(q,M):
    A=M[:3,:3]; q.V=q.V@A.T+M[:3,3]; q.N=q.N@A.T; return q
def song_dung(x0,x1,buoc,sau,ty_le,phang=True):
    """Ho so song dung (canh vuong bo nhe): tra ve diem (doc, nho ra) va phap tuyen (doc, ra)."""
    n=max(1,int(round((x1-x0)/buoc))); b=(x1-x0)/n; P=[];N=[]
    for i in range(n):
        a=x0+i*b; w=b*ty_le; g=(b-w)/2; e=min(.18*b,sau*.8)
        for s,d,nn in((a,0,(0,1)),(a+g-e,0,(0,1)),(a+g,sau,(-.0,1)),(a+g+w,sau,(0,1)),(a+g+w+e,0,(0,1))): P.append((s,d)); N.append(nn)
        # phap tuyen nghieng o suon: chen hai diem
    P.append((x1,0));N.append((0,1)); return np.array(P),np.array(N,float)
def tam_song(x0,x1,buoc,sau,m,h,z0,uv=1.,do=1.,ty_le=.55,tron=False):
    """Tam song dung trong he toa do (doc, ra, z). Tra ve Mieng voi V=(doc,-ra,z), quay mat ve -Y."""
    n=max(1,int(round((x1-x0)/buoc))); b=(x1-x0)/n; P=[];N=[]
    if tron:
        K=4
        for i in range(n):
            for j in range(K): t=j/K*2*math.pi; P.append((x0+(i+j/K)*b,sau*(.5-.5*math.cos(t)))); d=sau*.5*math.sin(t)*2*math.pi/b; q=math.hypot(1,d); N.append((-d/q,1/q))
        P.append((x1,0.));N.append((0,1))
    else:
        w=b*ty_le; e=min(.12*b,.6*sau)
        for i in range(n):
            a=x0+i*b+(b-w)/2; s=chuan2_((-sau,e)); s2=chuan2_((sau,e))
            for p,nn in(((a-e,0),(0,1)),((a-e,0),s),((a,sau),s),((a,sau),(0,1)),((a+w,sau),(0,1)),((a+w,sau),s2),((a+w+e,0),s2),((a+w+e,0),(0,1))): P.append(p);N.append(nn)
        P=[(x0,0)]+P+[(x1,0)]; N=[(0,1)]+N+[(0,1)]
    P=np.array(P,float);N=np.array(N,float); return trai_dai(np.stack([P[:,0],-P[:,1]],1),np.stack([N[:,0],-N[:,1]],1),h,m,z0=z0,uv=uv,do=do)
def chuan2_(v): q=math.hypot(*v); return (v[0]/q,v[1]/q)
def dat_song(q,truc,vt):
    """Dat tam song len tuong. truc: '-y','+y','-x','+x' la huong mat; vt: toa do mat tuong."""
    M={'-y':np.eye(4),'+y':quay('z',180),'-x':quay('z',-90),'+x':quay('z',90)}[truc]; q=quay_mieng(q,M)
    k=1 if 'y' in truc else 0; q.V[:,k]+=vt; return q
def mu(x0,x1,y0,y1,z,m='mu-tuong',day=.03,lo=.004,chia=1.2):
    """Mu dau tuong: tam mong phu len dinh tuong, vat canh."""
    return hop(x0-lo,x1+lo,y0-lo,y1+lo,z-day,z+.002,m,r=.006,chia=chia,uv=1.)
def ma(x0,x1,y0,y1,z0,z1,m,uv=1.,bo='',do=1.):
    """Bon ma cua (be day tuong o lo cua) hoac than cot: hop ghep tu cac mieng `mat`, bo cac mat trong `bo`."""
    L=[]; bo=bo.split()
    if '-y' not in bo: L.append(ty(y0,x0,x1,z0,z1,-1,m,uv,do=do))
    if '+y' not in bo: L.append(ty(y1,x0,x1,z0,z1,1,m,uv,do=do))
    if '-x' not in bo: L.append(tx(x0,y0,y1,z0,z1,-1,m,uv,do=do))
    if '+x' not in bo: L.append(tx(x1,y0,y1,z0,z1,1,m,uv,do=do))
    if '+z' not in bo and '+z' in ('+z',) and 'nap' not in bo: L.append(tz(z1,x0,x1,y0,y1,1,m,uv,do=do))
    if '-z' not in bo: L.append(tz(z0,x0,x1,y0,y1,-1,m,uv,do=do))
    return L
# ------------------------------------------------ dat va san truoc
def san_ngoai(C):
    """San go keo ra Y=-16, loi da, bon cay, vien."""
    C.them('san-go-khoi',[tz(0,-4.72,3.1,-16.5,-4.8,1,'san-go',1.96)],ve=False); r=np.random.default_rng(12); V=[]; b=.143; n=int(round(11.7/b)); b=11.7/n      # vẽ từng thanh ván hở khe 5 mm; khối giao là mặt phẳng ngang mặt ván
    for i in range(n):
        x=-4.72-r.uniform(0,2.4); y=-16.5+i*b
        while x<3.1:
            e=x+r.uniform(2.2,3.6); a0,a1=max(x,-4.72),min(e,3.1)
            if a1-a0>.05: p=hop(a0+.0012,a1-.0012,y+.0025,y+b-.0025,-.024,-r.uniform(0,.0012),'van-san-go',r=.0028,go=0,uv=1.1,lech=(r.uniform(),r.uniform()),bo='-z'); p.sac=np.full(len(p.V),r.uniform()); V.append(p)
            x=e
    C.them('san-go',V,xuat=False); C.them('san-go-day',[tz(-.026,-4.72,3.1,-16.5,-4.8,1,'nhua-den',1.)],xuat=False)
    P=[tz(-.03,-4.1,4.75,-3.4,-1.5,1,'da-lat',1.8,lo=[(1.93,2.67,-2.07,-1.5)]),tz(-.03,-3.3,4.75,-4.8,-3.4,1,'da-lat',1.8),tz(-.03,3.1,4.75,-16.5,-4.8,1,'da-lat',1.8),tz(-.03,1.05,4.75,-1.5,-.62,1,'da-lat',1.8,lo=[(1.93,2.67,-1.5,-1.33)]),tz(-.03,5.75,9.,-16.5,-.62,1,'da-lat',1.8)]; C.them('loi-da',P)
    B=[tz(-.05,-9,-3.3,-4.8,-3.4,1,'dat-vuon',1.7),tz(-.05,-9,-4.1,-3.4,-1.6,1,'dat-vuon',1.7),tz(-.05,-6.3,-4.7,-16.5,-4.8,1,'dat-vuon',1.7),tz(-.05,4.85,5.75,-16.5,-.62,1,'dat-vuon',1.7),tz(-.06,1.93,2.67,-2.07,-1.33,1,'dat-vuon',1.7)]; C.them('dat-vuon',B)
    v=[hop(-4.78,-4.72,-16.5,-4.8,-.12,.004,'go-vien',r=.006,go=1,chia=.8,bo='-z'),hop(-4.78,3.1,-4.80,-4.74,-.12,.004,'go-vien',r=.006,go=0,chia=.8,bo='-z'),hop(3.1,3.16,-16.5,-4.74,-.12,.004,'go-vien',r=.006,go=1,chia=.8,bo='-z')]
    v+=[hop(4.75,4.85,-16.5,-.62,-.12,.03,'da-vien',r=.008,chia=.6,bo='-z'),hop(5.70,5.80,-16.5,-.62,-.12,.03,'da-vien',r=.008,chia=.6,bo='-z')]
    v+=[hop(-4.14,-4.06,-3.40,-1.6,-.10,.0,'da-vien',r=.008,chia=.6,bo='-z'),hop(-4.14,-3.26,-3.44,-3.36,-.10,.0,'da-vien',r=.008,chia=.6,bo='-z'),hop(-3.34,-3.26,-4.74,-3.44,-.10,.0,'da-vien',r=.008,chia=.6,bo='-z')]
    for a in((1.90,1.95,-2.10,-1.30),(2.65,2.70,-2.10,-1.30)): v.append(hop(*a,-.06,-.012,'thep-den',r=.003,chia=.8,bo='-z'))
    for a in((1.95,2.65,-2.10,-2.05),(1.95,2.65,-1.35,-1.30)): v.append(hop(*a,-.06,-.012,'thep-den',r=.003,chia=.8,bo='-z'))
    v.append(hop(4.60,4.72,-16.5,-.62,-.05,-.024,'thep-den',r=.003,chia=.8,bo='-z'))
    C.them('vien-san',v)
# ------------------------------------------------ quan
XQ,YQ0,YQ1=-9.,-1.5,4.72
def kinh_o(x0,x1,z0,z1,Y,p=None): return Phan([(x0,Y,z0),(x1,Y,z0),(x1,Y,z1),(x0,Y,z1)],[(0,-1,0)]*4,None,[(0,1,2),(0,2,3)],'kinh')
def kinh_x(X,y0,y1,z0,z1): return Phan([(X,y0,z0),(X,y1,z0),(X,y1,z1),(X,y0,z1)],[(-1,0,0)]*4,None,[(0,2,1),(0,3,2)],'kinh')
def vo_quan(C):
    # san gach khoi ba mau, khop vi tri nut gach do duoc trong anh
    q=tz(0,XQ,1.,YQ0,YQ1,1,'qua-tram',(1.072,1.12)); px,py=-4.706,-.13; q.U=np.stack([(q.V[:,0]-px)/1.072,(q.V[:,1]-py)/1.12],1); C.them('san-quan',[q],'mat',ch='B')
    L=[ty(YQ1,XQ,1.,0,3.2,-1,'vua-trang',2.2)]
    # tuong cuoi phong: trang, chua o cua go
    L.append(tx(1.,-.55,YQ1,0,3.2,-1,'vua-trang',2.2,lo=[(3.12,4.0,0,2.56)]))
    L.append(ty(-1.45,XQ+.15,-4.05,0,3.2,1,'vua-trang',2.2))          # mat trong doan tuong truoc
    C.them('tuong-quan',L,'mat',ch='B')
    # tam song: xanh dem canh cua so, xam trong vom va canh vom
    A=[dat_song(tam_song(.55,1.46,.05,.011,'song-dem',3.2,0,uv=1.),'-x',1.0)]                                     # Y -1.46..-.55
    A.append(dat_song(tam_song(-.19,1.0,.045,.012,'song-xam',3.2,0,uv=1.,tron=True),'-y',YQ1))
    A.append(dat_song(tam_song(-1.50,-.41,.045,.010,'song-xam',2.61-1.18,1.18,uv=1.,tron=True),'-y',YQ1-.002))
    C.them('tam-song',A,'mat',ch='B')
    # nep tran: che dau tam song va mu tuong o cho giap tran
    C.them('nep-tran',[hop(.976,.9995,-1.449,-.55,3.150,3.1994,'song-dem',r=.003,chia=.6,uv=1.),hop(-.19,.9995,4.698,4.7195,3.150,3.1994,'song-xam',r=.003,chia=.6,uv=1.)],ch='B')
    # dai ton song xanh phia tren kinh (mat trong)
    s=tam_song(2.68,3.18,.0625,.022,'ton-cuon',4.35,0,uv=1.,tron=True); M=np.eye(4); M[:3,:3]=np.array([[0,0,-1.],[0,-1.,0],[1.,0,0]]); s=quay_mieng(s,M@np.eye(4)); s.T=s.T[:,::-1]; s.V[:,0]+=.30; s.V[:,1]+=YQ0+.06; C.them('ton-xanh',[s],'mat',ch='B')          # hộp cửa cuốn trên khung kính, nhìn từ trong quán; M là phép lật nên phải đảo chiều tam giác
    # ngoai: tuong be tong truoc, tru gach goc, tuong bac, tuong dong
    N=[ty(-1.60,-9.1,-4.05,-.12,3.2,-1,'be-tong-rao',2.6,do=.75),tx(-4.05,-1.60,-1.45,0,2.95,1,'be-tong-rao',2.6)]
    N+=[ty(-1.75,.30,1.05,-.03,3.2,-1,'gach',G1),tx(1.05,-1.75,-.62,-.03,3.2,1,'gach',G1),tx(.30,-1.75,-1.45,-.03,2.95,-1,'gach',G1),ty(-1.45,.30,1.05,0,3.2,1,'gach',G1)]
    N+=[ty(4.9,-9.1,1.12,-.12,3.2,1,'be-tong',2.6,do=.4)]
    C.them('ngoai-quan',N,'mat')
    # dau tuong lo ra khi nhac mai
    v=[mu(-9.1,-4.05,-1.6,-1.45,3.2),mu(-9.1,1.12,4.72,4.9,3.2),mu(1.,1.25,-1.45,4.72,3.2),mu(.30,1.05,-1.75,-1.45,3.2),mu(-9.1,-8.92,-1.45,4.72,3.2),hop(-4.05,.30,-1.60,-1.44,2.95,3.202,'thep-den',r=.005,chia=1.,uv=1.)]
    C.them('mu-quan',v,ch='B')
def cua_quan(C):
    """Vach kinh khung den mat truoc va dau hoi phia trai."""
    k=dict(r=.004,chia=.9); T='thep-den'; L=[];K=[]
    xs=[-4.02,-3.28,-2.42,-.63,.27]
    for x in xs: L.append(hop(x-.025,x+.025,-1.55,-1.485,0,2.68,T,**k))
    L+=[hop(-4.05,.30,-1.555,-1.48,2.62,2.95,T,r=.004,chia=.9,uv=1.),hop(-4.05,.30,-1.555,-1.48,0,.05,T,**k)]
    for a,b in zip(xs,xs[1:]): K.append(kinh_o(a+.025,b-.025,.05,2.62,-1.518))
    # tay nam inox doi o canh cua giua
    for x in(-2.34,): L+=[thanh((x,-1.60,.75),(x,-1.60,1.85),.013,'inox',n=8,chia=.6)]+[thanh((x,-1.60,z),(x,-1.50,z),.008,'inox',n=6,nap=False) for z in(.9,1.7)]
    # dau hoi X=-9: hai tru gach, khung kinh ba o, da kieng
    ys=[-.86,.98,2.36,4.12]
    for a,b in((-1.6,-.86),(4.12,4.9)):
        for q in ma(-9.1,-8.92,a,b,-.12,3.2,'gach',uv=G1,bo='+z -z'+(' -y' if a<0 else ' +y')): C.them('tru-hoi',[q],'mat',ch='A' if q.V[:,0].max()<-9.05 or abs(q.N[0,1])>.5 else 'B')
    for y in ys: L.append(hop(-9.04,-8.98,y-.028,y+.028,.30,2.86,T,**k))
    L+=[hop(-9.05,-8.97,-.86,4.12,2.80,3.2,T,**k),hop(-9.05,-8.97,-.86,4.12,.28,.34,T,**k)]
    for a,b in zip(ys,ys[1:]): K.append(kinh_x(-9.01,a+.028,b-.028,.34,2.80))
    C.them('be-kinh',[tx(-9.1,-.86,4.12,-.12,.30,-1,'be-tong',2.6,do=.6),tz(.30,-9.1,-8.92,-.86,4.12,1,'be-tong',2.6)],'mat'); C.them('be-kinh-trong',[tx(-8.92,-.86,4.12,0,.30,1,'vua-trang',2.2)],'mat',ch='B')
    C.them('khung-quan',L); C.them('kinh-quan',K,loai='kinh')
def mai_cafe(C):
    X0,X1,Y0,Y1=-9.35,1.25,-1.9,5.05; Z0,Z1=2.93,3.68
    A=[tz(3.35,X0+.06,X1-.06,Y0+.06,Y1-.06,1,'mai-be-tong',2.6,do=.4),tz(3.2,X0+.06,X1-.06,Y0+.06,Y1-.06,-1,'tran-den',1.4,do=.45)]
    b=.105
    A.append(dat_song(tam_song(X0,X1,b,.016,'diem-xanh',Z1-Z0-.05,Z0+.02,do=.62),'-y',Y0))
    A.append(dat_song(tam_song(-X1,-X0,b,.016,'diem-xanh',Z1-Z0-.05,Z0+.02,do=.4),'+y',Y1))
    A.append(dat_song(tam_song(-Y1,-Y0,b,.016,'diem-xanh',Z1-Z0-.05,Z0+.02,do=.5),'-x',X0)); A.append(dat_song(tam_song(Y0,-.63,b,.016,'diem-xanh',Z1-Z0-.05,Z0+.02,do=.6),'+x',X1))
    # mat trong diem mai va mat duoi
    A+=[ty(Y0+.06,X0+.06,X1-.06,3.35,Z1-.03,1,'diem-trong',do=.3),ty(Y1-.06,X0+.06,X1-.06,3.35,Z1-.03,-1,'diem-trong',do=.3),tx(X0+.06,Y0+.06,Y1-.06,3.35,Z1-.03,1,'diem-trong',do=.3),tx(X1-.06,Y0+.06,Y1-.06,3.35,Z1-.03,-1,'diem-trong',do=.3)]
    A+=[ty(Y0+.06,X0+.06,X1-.06,Z0+.02,3.2,1,'diem-trong',do=.3)]
    C.them('mai-cafe',A,'mat',roi='mai-cafe')
    k=dict(r=.006,chia=1.1); L=[]
    for z0,z1,e in((Z1-.035,Z1+.005,.022),(Z0,Z0+.03,.020)):
        L+=[hop(X0-e,X1+e,Y0-e,Y0+.07,z0,z1,'diem-vien',**k),hop(X0-e,X1+e,Y1-.07,Y1+e,z0,z1,'diem-vien',**k),hop(X0-e,X0+.07,Y0+.07,Y1-.07,z0,z1,'diem-vien',**k),hop(X1-.07,X1+e,Y0+.07,Y1-.07,z0,z1,'diem-vien',**k)]
    # do tren mai: cuc nong may lanh, ong, o lay sang
    for x,y in((-1.2,3.6),(-2.35,3.6)): L+=cuc_nong(x,y,3.35)
    L+=[ong(muot([(-1.2,3.95,3.62),(-1.2,4.4,3.55),(-1.2,4.4,3.36)],3),.022,'xam-nhat',n=6),hop(-7.4,-5.4,1.0,2.6,3.35,3.47,'diem-vien',r=.008,chia=1.,bo='-z'),hop(-7.32,-5.48,1.08,2.52,3.47,3.485,'kinh-mo',r=.004,chia=1.,bo='-z')]
    C.them('mai-cafe',L,roi='mai-cafe')
def cuc_nong(x,y,z):
    """Cuc nong may lanh: hop thep, luoi quat."""
    L=[hop(x-.42,x+.42,y-.15,y+.15,z+.10,z+.68,'xam-nhat',r=.012,chia=.8)]+[hop(x+s*.30-.03,x+s*.30+.03,y-.19,y+.19,z,z+.10,'thep-den',r=.003,chia=.8,bo='-z') for s in(-1,1)]
    L.append(xoay([(0,0),(.20,0),(.23,.006),(.235,.022),(0,.022)],18,'xam-dam',vat=.002).bien(dich(x-.10,y-.15,z+.39)@quay('x',90)))
    for r in(.09,.16): L.append(ong([(x-.10+r*math.cos(t),y-.176,z+.39+r*math.sin(t)) for t in np.linspace(0,2*math.pi,14,endpoint=False)],.004,'xam-nhat',n=3,kin=True))
    return L
# ------------------------------------------------ hanh lang + van phong
YV0,YV1=-.5,7.3
CUA=(5.24,7.93,0,2.70); CONG=(2.50,3.42,0,2.14)
def vo_van_phong(C):
    C.them('san-hanh-lang',[tz(0,1.25,3.4,YV0,YV1,1,'san-mai',2.6)],'mat',ch='B')
    C.them('san-van-phong',[tz(0,3.4,9.,YV0,YV1,1,'san-xuong-ca',2.3,goc45=True)],'mat',ch='B')
    L=[tx(9.,YV0,YV1,0,3.2,-1,'gach-vp',G1),ty(YV0,3.4,9.,0,3.2,1,'gach-vp',G1,lo=[(5.24,7.93,0,2.70),(3.4,3.42,0,2.14)]),ty(YV1,3.4,9.,0,3.2,-1,'be-tong',2.6)]
    L+=[tx(1.25,YV0,2.0,0,2.38,1,'vua-trang',2.2,lo=[(-.42,.36,0,2.10)]),tx(1.25,YV0,2.0,2.38,3.2,1,'gach-vp',G1),tx(1.25,2.0,YV1,0,3.2,1,'gach-vp',G1,lo=[(3.12,4.0,0,2.56)])]
    L+=[ty(YV0,1.75,3.4,0,3.2,1,'vua-trang',2.2,lo=[(2.50,3.4,0,2.14)]),ty(YV0+.06,1.25,1.75,0,3.2,1,'gach-vp',G1),tx(1.75,YV0,YV0+.06,0,3.2,1,'gach-vp',G1),ty(YV1,1.25,3.4,0,3.2,-1,'vua-trang',2.2)]
    # ma cua
    x0,x1,_,z1=CUA; L+=[tx(x0,-.62,YV0,0,z1,1,'gach-vp',G1),tx(x1,-.62,YV0,0,z1,-1,'gach-vp',G1),tz(z1,x0,x1,-.62,YV0,-1,'gach-vp',G1)]
    x0,x1,_,z1=CONG; L+=[tx(x0,-.62,YV0,0,z1,1,'gach-vp',G1),tx(x1,-.62,YV0,0,z1,-1,'gach-vp',G1),tz(z1,x0,x1,-.62,YV0,-1,'gach-vp',G1)]
    C.them('tuong-van-phong',L,'mat',ch='B')
    # ngoai
    N=[ty(-.62,2.5,9.15,-.12,3.2,-1,'gach',G1,lo=[CUA,CONG]),ty(-.62,1.05,2.5,-.12,3.2,-1,'be-tong-rao',2.6),tx(9.15,-.62,7.45,-.12,3.2,1,'gach',G1,do=.5),ty(7.45,1.0,9.15,-.12,3.2,1,'gach',G1,do=.4),tx(1.0,4.9,7.45,-.12,3.2,-1,'gach',G1,do=.4)]
    C.them('ngoai-van-phong',N,'mat')
    v=[mu(1.03,2.5,-.62,-.5,3.2),mu(2.5,9.15,-.62,-.5,3.2),mu(9.,9.15,-.5,7.3,3.2),mu(1.0,9.15,7.3,7.45,3.2),mu(1.0,1.25,4.9,7.3,3.2)]; C.them('mu-van-phong',v,ch='B')
def cua_luoi(C):
    """Cua luoi thep xanh cua van phong va cong vao hanh lang."""
    X='thep-xanh'; k=dict(r=.004,chia=.9); L=[];K=[]
    xs=(5.27,6.10,6.99,7.90); zs=(.61,1.13,1.67,2.18)
    for x in xs: L.append(hop(x-.032,x+.032,-.595,-.525,0,2.70,X,**k))
    L+=[hop(5.24,7.93,-.5938,-.5262,2.64,2.70,X,**k),hop(5.24,7.93,-.5938,-.5262,0,.07,X,**k)]+[hop(5.27,7.90,-.585,-.535,z-.024,z+.024,X,**k) for z in zs]
    for a,b in zip(xs,xs[1:]): K.append(kinh_o(a+.03,b-.03,.07,2.64,-.56))
    for x in(6.93,7.05): L.append(thanh((x,-.50,.92),(x,-.50,1.22),.009,'thep-den',n=6))
    xs=(2.53,2.96,3.39)
    for x in xs: L.append(hop(x-.028,x+.028,-.59,-.53,0,2.14,X,**k))
    L+=[hop(2.50,3.42,-.5888,-.5312,2.08,2.14,X,**k),hop(2.50,3.42,-.5888,-.5312,0,.06,X,**k)]+[hop(2.53,3.39,-.58,-.54,z-.02,z+.02,X,**k) for z in(.50,1.02,1.55)]
    for a,b in zip(xs,xs[1:]): K.append(kinh_o(a+.026,b-.026,.06,2.08,-.56))
    L+=[thanh((x,-.64,.92),(x,-.64,1.20),.009,'inox',n=6) for x in(2.91,3.01)]
    C.them('cua-luoi',L); C.them('kinh-cua-luoi',K,loai='kinh')
MO=(3.31,4.42)      # o cua kinh mo san tren vach X=3,4
def vach_kinh(C):
    """Vach kinh suot ngan van phong voi hanh lang, ray den tren duoi; canh cua tay nam inox mo 86 do vao phong."""
    T='thep-den'; k=dict(r=.004,chia=1.); L=[hop(3.365,3.435,YV0,YV1,3.10,3.2,T,**k),hop(3.37,3.43,YV0,MO[0],0,.055,T,**k),hop(3.37,3.43,MO[1],YV1,0,.055,T,**k)]; K=[]; ys=[YV0,.56,1.37,2.29,3.31,4.42,5.36,6.32,YV1]
    for y in ys[1:-1]: L.append(hop(3.392,3.408,y-.008,y+.008,.05,3.10,'nep-kinh',r=.002,chia=1.6,bo='-z +z'))
    for a,b in zip(ys,ys[1:]):
        if a!=MO[0]: K.append(kinh_x(3.40,a+.008,b-.008,.055,3.10))
    M=dat(3.40,MO[0]+.012,0,-4)          # canh mo: ban le o Y=3,31, vuon theo +X
    w=MO[1]-MO[0]-.03; K+=[p.bien(M) for p in(kinh_o(0,w,.012,3.085,0.),)]
    for Y in(-.055,.055): L+=[p.bien(M) for p in(thanh((w-.10,Y,.78),(w-.10,Y,1.58),.0135,'inox',n=10,chia=.5),)]
    L+=[thanh((w-.10,-.055,z),(w-.10,.055,z),.009,'inox',n=8,nap=False).bien(M) for z in(.90,1.46)]+[hop(-.02,.10,-.016,.016,z,z+.05,'inox',r=.003,chia=.5).bien(M) for z in(.012,3.03)]
    C.them('vach-kinh',L); C.them('kinh-vach',K,loai='kinh')
# ------------------------------------------------ tang tren
YK=2.66; X0T,X1T=1.12,9.15
H3=6.40           # dinh tuong tang tren: cao hon de bai 20 cm de mep gach va dam kinh khop anh
CSO=(7.55,8.72,6.86,7.42)
def vo_tang_tren(C):
    R='tang-tren'; Z=T3; H=H3
    C.them('san-tren',[tz(Z,1.2,9.,YV0,YV1,1,'san-xuong-ca',1.85,goc45=True)],'mat',roi=R,ch='C')
    L=[ty(YV1,1.2,9.,Z,H,-1,'gach',G1,le=(.13,.2)),tx(9.,YV0,YV1,Z,H,-1,'be-tong',2.6)]
    C.them('tuong-tren',L,'mat',roi=R,ch='C')
    N=[ty(7.45,X0T,X1T,3.2,H,1,'gach',G1,do=.4),tx(X1T,-.62,7.45,3.2,H,1,'be-tong',2.6,do=.4),ty(-.62,X0T,X1T,3.2,Z+.10,-1,'thep-den',do=.4),tx(X0T,-.62,7.45,3.2,Z+.10,-1,'thep-den',do=.4),tz(3.2,X0T,X1T,-.62,7.45,-1,'tran-den',1.4,do=.45)]
    C.them('ngoai-tren',N,'mat',roi=R)
    C.them('mu-tren',[mu(X0T,X1T,7.3,7.45,H),mu(9.,X1T,-.62,7.3,H)],roi=R,ch='C')
def kinh_tang_tren(C):
    """Vach kinh khung den mat truoc va ben trai tang tren; vach kinh trong."""
    R='tang-tren'; T='thep-den'; Z=T3; k=dict(r=.004,chia=1.); L=[];K=[]
    xs=[1.16,2.72,4.28,5.84,7.40,8.96]
    for x in xs: L.append(hop(x-.032,x+.032,-.595,-.525,Z+.02,H3-.08,T,**k))
    L+=[hop(X0T,9.,-.61,-.51,H3-.12,H3+.002,T,**k),hop(X0T,9.,-.61,-.51,Z,Z+.10,T,**k),hop(1.16,8.96,-.585,-.535,Z+.98,Z+1.02,T,**k)]
    for a,b in zip(xs,xs[1:]): K.append(kinh_o(a+.03,b-.03,Z+.10,H3-.12,-.56))
    ys=[-.56,1.02,2.60,4.18,5.76,7.26]
    for y in ys: L.append(hop(1.13,1.20,y-.032,y+.032,Z+.02,H3-.08,T,**k))
    L+=[hop(X0T,1.21,-.51,7.3,H3-.12,H3+.002,T,**k),hop(X0T,1.21,-.61,7.3,Z,Z+.10,T,**k),hop(1.14,1.19,-.56,7.26,Z+.98,Z+1.02,T,**k)]
    for a,b in zip(ys,ys[1:]): K.append(kinh_x(1.165,a+.03,b-.03,Z+.10,H3-.12))
    C.them('khung-kinh-tren',L,roi=R); C.them('kinh-tren',K,loai='kinh',roi=R)
    # vach trong Y=2.66: ray san, dam tren den, ba nep, canh cua hai tay nam
    L=[hop(3.1,9.,YK-.045,YK+.045,Z,Z+.045,T,**k),hop(3.1,9.,YK-.07,YK+.07,Z+2.86,Z+3.10,T,**k)]; K=[]; xs=[3.12,4.30,5.92,7.50,8.98]
    for x in xs: L.append(hop(x-.012,x+.012,YK-.014,YK+.014,Z+.045,Z+2.86,'nep-kinh',r=.002,chia=1.4,bo='-z +z'))
    L.append(hop(3.08,3.14,YK-.05,YK+.05,Z,Z+3.10,T,**k))
    for a,b in zip(xs,xs[1:]): K.append(kinh_o(a+.012,b-.012,Z+.045,Z+2.86,YK))
    for x in(8.66,6.78):
        for y in(YK-.055,YK+.055): L.append(thanh((x,y,Z+.74),(x,y,Z+1.38),.0125,'inox',n=8,chia=.4))
        L+=[thanh((x,YK-.055,Z+z),(x,YK+.055,Z+z),.008,'inox',n=6,nap=False) for z in(.86,1.26)]
    for x in(7.50,8.98): L+=[hop(x-.05,x+.05,YK-.018,YK+.018,Z+z,Z+z+.07,'inox',r=.003,chia=.5) for z in(.10,2.70)]
    C.them('vach-kinh-tren',L,roi=R,ch='C'); C.them('kinh-vach-tren',K,loai='kinh',roi=R,ch='C')
def mai_tren(C):
    R='mai-tren'; X0,X1,Y0,Y1=.92,9.30,-.82,7.60; Z=H3; hx,hy=5.90,2.66
    A=[tz(Z+.16,X0,X1,Y0,hy,1,'mai-be-tong',2.6,do=.4),tz(Z+.16,X0,hx,hy,Y1,1,'mai-be-tong',2.6,do=.4),tz(Z,X0,X1,Y0,hy,-1,'tran-den',1.4,do=.45),tz(Z,X0,hx,hy,Y1,-1,'tran-den',1.4,do=.45)]
    # hop thang: tuong be tong, long hop, mai kinh lay sang
    zz=7.78; x0,x1,y0,y1=hx-.10,9.22,hy-.10,7.52; cs=CSO
    A+=[ty(y0,x0,x1,Z+.16,zz,-1,'be-tong',2.6,do=.5),ty(y1,x0,x1,Z,zz,1,'be-tong',2.6,do=.4,lo=[cs]),tx(x0,y0,y1,Z+.16,zz,-1,'be-tong',2.6,do=.4),tx(x1,y0,y1,Z,zz,1,'be-tong',2.6,do=.4)]
    A+=[ty(y0+.12,x0+.12,x1-.12,Z,zz,1,'be-tong',2.6,do=.6),ty(y1-.12,x0+.12,x1-.12,Z,zz,-1,'be-tong',2.6,do=.6,lo=[cs]),tz(cs[2],cs[0],cs[1],y1-.12,y1,1,'be-tong',2.6,do=.6),tz(cs[3],cs[0],cs[1],y1-.12,y1,-1,'be-tong',2.6,do=.6),tx(cs[0],y1-.12,y1,cs[2],cs[3],1,'be-tong',2.6,do=.6),tx(cs[1],y1-.12,y1,cs[2],cs[3],-1,'be-tong',2.6,do=.6),tx(x0+.12,y0+.12,y1-.12,Z,zz,1,'be-tong',2.6,do=.6),tx(x1-.12,y0+.12,y1-.12,Z,zz,-1,'be-tong',2.6,do=.6)]
    C.them('mai-tren',A,'mat',roi=R)
    k=dict(r=.007,chia=1.1); L=[]
    # vien mai den quanh
    z0,z1=Z-.04,Z+.30; L+=[hop(X0-.03,X1+.03,Y0-.03,Y0+.09,z0,z1,'thep-den',**k),hop(X0-.03,X0+.09,Y0+.09,Y1-.09,z0,z1,'thep-den',**k),hop(X1-.09,X1+.03,Y0+.09,hy-.1,z0,z1,'thep-den',**k),hop(X0-.03,x0,Y1-.09,Y1+.03,z0,z1,'thep-den',**k)]
    # vanh hop thang va do kinh
    L+=[hop(x0-.03,x1+.03,y0-.03,y0+.15,zz,zz+.05,'thep-den',**k),hop(x0-.03,x1+.03,y1-.15,y1+.03,zz,zz+.05,'thep-den',**k),hop(x0-.03,x0+.15,y0+.15,y1-.15,zz,zz+.05,'thep-den',**k),hop(x1-.15,x1+.03,y0+.15,y1-.15,zz,zz+.05,'thep-den',**k)]
    for y in np.linspace(y0+.15,y1-.15,6)[1:-1]: L.append(hop(x0+.12,x1-.12,y-.03,y+.03,zz-.03,zz+.045,'thep-den',**k))
    e=.035; k2=dict(r=.004,chia=1.); L+=[hop(cs[0],cs[1],y1-.08,y1-.04,cs[2],cs[2]+e,'thep-xanh',**k2),hop(cs[0],cs[1],y1-.08,y1-.04,cs[3]-e,cs[3],'thep-xanh',**k2)]+[hop(x-e/2,x+e/2,y1-.08,y1-.04,cs[2],cs[3],'thep-xanh',**k2) for x in(cs[0]+e/2,(cs[0]+cs[1])/2,cs[1]-e/2)]
    L+=cuc_nong(3.0,5.8,Z+.16)+cuc_nong(4.15,5.8,Z+.16)
    C.them('mai-tren',L,roi=R)
    C.them('kinh-mai',[Phan([(x0+.12,y0+.12,zz+.03),(x1-.12,y0+.12,zz+.03),(x1-.12,y1-.12,zz+.03),(x0+.12,y1-.12,zz+.03)],[(0,0,1)]*4,None,[(0,1,2),(0,2,3)],'kinh-trang')],loai='kinh',roi=R)
