"""Vo nha Hy Garden: dat, san, tuong, cua kinh, mai. Moi mat lon la mot mieng cua ban do anh sang (`mat`).
Cau hinh nuong: A = dong mai (ngoai that, san, mai), B = bo mai va tang tren (quan, hanh lang, van phong), C = bo mai tren (trong tang tren)."""
import numpy as np, math
from luoi import *
T3=3.3            # san tang tren
G3=1.6            # tuong gach tang tren: hang 6,7 cm
G1=2.0            # mot lan lap gach the (hang gach 8,3 cm nhu do tren anh van phong)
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
    A=M[:3,:3]; q.V=q.V@A.T+M[:3,3]; q.N=q.N@A.T; q.T=sua_chieu(q.V,q.N,q.T); return q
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
def luoi_mieng(q,nu=2,nv=2):
    """Doi mot mieng chu nhat (4 dinh) thanh luoi nu x nv cho `dinh`: mieng tuong nho lo ra, khong dang mot cho trong ban do."""
    s,t=[z.ravel() for z in np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1))]; W=np.stack([(1-s)*(1-t),s*(1-t),(1-s)*t,s*t],1); return Phan(W@q.V,np.tile(q.N[0],(len(s),1)),W@q.U,luoi_o(nu,nv),q.m)
def mu(x0,x1,y0,y1,z,m='mu-tuong',chia=.6):
    """Mat tren dau tuong: chi mot mat, ngang mep tuong, nen luc dong mai khong lo vien sang duoi tran."""
    nx,ny=max(1,math.ceil((x1-x0)/chia)),max(1,math.ceil((y1-y0)/chia)); V=[(x,y,z+.0004) for y in np.linspace(y0,y1,ny+1) for x in np.linspace(x0,x1,nx+1)]; T=[]
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; T+=[(a,a+1,a+nx+2),(a,a+nx+2,a+nx+1)]
    return Phan(V,[(0,0,1)]*len(V),[v[:2] for v in V],T,m)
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
    d=.28; L=[tz(-.12,-15,15,-13,13,1,'dat-giay',do=d,lo=[(-9,8.9,-7.3,7.2)])]; C.them('dat',L,'mat')
    q=tz(-.12,-9.,1.06,4.84,7.2,1,'dat-giay',do=d); q.sau=True; C.them('dat-sau',[q],'mat')      # khoang dat sau lung quan, trong lo chua cua mieng tren
    L=[tz(0,-9,3,-7.5,-4.8,1,'san-go',1.96)]; C.them('san-go',L,'mat')
    P=[tz(-.03,-4.1,4.75,-3.4,-1.5,1,'da-lat',1.8,lo=[(1.93,2.67,-2.07,-1.5)]),tz(-.03,-3.3,4.75,-4.8,-3.4,1,'da-lat',1.8),tz(-.03,3,4.75,-7.5,-4.8,1,'da-lat',1.8),tz(-.03,1.05,4.75,-1.5,-.62,1,'da-lat',1.8,lo=[(1.93,2.67,-1.5,-1.33)])]; C.them('loi-da',P,'mat')
    B=[tz(-.05,-9,-3.3,-4.8,-3.4,1,'dat-vuon',1.7,do=.7),tz(-.05,-9,-4.1,-3.4,-1.6,1,'dat-vuon',1.7,do=.7),tz(-.05,4.85,5.75,-7.5,-.62,1,'dat-vuon',1.7,do=.7),tz(-.045,5.75,8.05,-7.5,-.62,1,'co',1.3,do=.7),tz(-.05,8.05,9,-7.5,-.62,1,'dat-vuon',1.7,do=.7),tz(-.06,1.93,2.67,-2.07,-1.33,1,'dat-vuon',1.7)]; C.them('dat-vuon',B,'mat')
    # vien quanh nen
    v=[]
    v+=[hop(-9.06,3.0,-7.56,-7.49,-.12,.002,'go-vien',r=.006,go=0,chia=.8,bo='-z'),hop(-9.06,-8.99,-7.5,-4.8,-.12,.002,'go-vien',r=.006,go=1,chia=.8,bo='-z')]      # an vao san go 1 cm cho mep vat nam duoi mat san
    v+=[hop(3.0,9.06,-7.56,-7.5,-.12,-.02,'da-vien',r=.006,chia=.9,bo='-z'),hop(9.0,9.06,-7.5,-.62,-.12,-.02,'da-vien',r=.006,chia=.9,bo='-z'),hop(4.75,4.85,-7.5,-.62,-.12,.0,'da-vien',r=.008,chia=.6,bo='-z')]+[hop(x-.012,x+.012,-7.5,-.62,-.08,-.030,'thep-den',r=.003,chia=1.,bo='-z') for x in(5.75,8.05)]
    v+=[hop(-9.06,-9.0,-4.8,-1.6,-.12,-.02,'da-vien',r=.006,chia=.9,bo='-z'),hop(-4.14,-4.06,-3.40,-1.6,-.10,.0,'da-vien',r=.008,chia=.6,bo='-z'),hop(-4.14,-3.26,-3.44,-3.36,-.10,.0,'da-vien',r=.008,chia=.6,bo='-z'),hop(-3.34,-3.26,-4.8,-3.44,-.10,.0,'da-vien',r=.008,chia=.6,bo='-z')]
    for a in((1.90,1.95,-2.10,-1.30),(2.65,2.70,-2.10,-1.30)): v.append(hop(*a,-.06,-.012,'thep-den',r=.003,chia=.8,bo='-z'))
    for a in((1.95,2.65,-2.10,-2.05),(1.95,2.65,-1.35,-1.30)): v.append(hop(*a,-.06,-.012,'thep-den',r=.003,chia=.8,bo='-z'))
    v+=[hop(-9.0,3.0,-4.815,-4.776,-.10,.002,'go-vien',r=.005,go=0,chia=1.5,bo='-z -y'),hop(2.985,3.026,-7.5,-4.776,-.10,.0025,'go-vien',r=.005,go=1,chia=1.5,bo='-z -x')]      # nep che mep sau va mep phai san go, truoc day ho 3 cm
    # ranh thoat nuoc nap thep doc loi da
    v.append(hop(4.60,4.72,-7.5,-.62,-.05,-.024,'thep-den',r=.003,chia=.8,bo='-z'))
    C.them('vien-san',v)
# ------------------------------------------------ quan
XQ,YQ0,YQ1=-9.,-1.5,4.72; VOM=.33      # VOM: truc dinh vom cam, noi tam song xam bat dau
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
    A.append(dat_song(tam_song(VOM,1.0,.045,.012,'song-xam',3.2,0,uv=1.,tron=True),'-y',YQ1))
    q=tam_song(-1.16,VOM,.045,.010,'song-xam',2.72-1.18,1.18,uv=1.,tron=True); tren=1.58+1.22*np.sqrt(np.clip(1-((VOM-q.V[:,0])/1.575)**2,0,1)); q.V[:,2]=1.18+(q.V[:,2]-1.18)/(2.72-1.18)*(tren-1.18); A.append(dat_song(q,'-y',YQ1-.002))      # mep tren cong theo long vom, nam sau dai cam
    C.them('tam-song',A,'mat',ch='B')
    # dai ton song xanh phia tren kinh (mat trong)
    s=tam_song(2.68,3.18,.0625,.022,'ton-xanh',4.35,0,uv=1.,tron=True); M=np.eye(4); M[:3,:3]=np.array([[0,0,-1.],[0,-1.,0],[1.,0,0]]); s=quay_mieng(s,M@np.eye(4)); s.V[:,0]+=.30; s.V[:,1]+=YQ0+.06; C.them('ton-xanh',[s],'mat',ch='B')
    # ngoai: tuong be tong truoc, tru gach goc, tuong bac, tuong dong
    N=[ty(-1.60,-9.1,-4.05,-.12,3.2,-1,'be-tong',2.6,do=.75),tx(-4.05,-1.60,-1.45,0,2.7,1,'be-tong',2.6)]
    N+=[ty(-1.75,.30,1.05,-.03,3.2,-1,'gach',G1),tx(1.05,-1.75,-.62,-.03,3.2,1,'gach',G1),tx(.30,-1.75,-1.45,-.03,2.95,-1,'gach',G1),ty(-1.45,.30,1.05,0,3.2,1,'gach',G1)]
    N+=[ty(4.9,-9.1,1.12,-.12,3.2,1,'be-tong',2.6,do=.4)]
    C.them('ngoai-quan',N,'mat')
    # dau tuong lo ra khi nhac mai
    v=[mu(-9.1,-4.05,-1.6,-1.45,3.2),mu(-9.1,1.12,4.72,4.9,3.2),mu(.985,1.25,-1.46,-.55,3.2),mu(1.,1.25,-.55,4.72,3.2),mu(VOM,1.,4.705,4.72,3.2),mu(1.12,1.25,4.72,4.9,3.2),mu(.30,1.05,-1.75,-1.45,3.2),mu(-9.1,-8.92,-1.45,4.72,3.2),hop(-4.05,.30,-1.60,-1.44,2.95,3.202,'thep-den',r=.005,chia=1.,uv=1.),luoi_mieng(tx(.30,-1.75,-1.60,2.95,3.2,-1,'gach',G1)),luoi_mieng(ty(-1.45,-8.92,-8.85,0,3.2,1,'vua-trang',2.2),1,8)]
    C.them('mu-quan',v,ch='B')
def cua_quan(C):
    """Vach kinh khung den mat truoc va dau hoi phia trai."""
    k=dict(r=.004,chia=.9); T='thep-den'; L=[];K=[]
    xs=[-4.02,-3.28,-2.42,-.63,.27]
    for x in xs: L.append(hop(x-.025,x+.025,-1.55,-1.485,0,2.68,T,**k))
    L+=[hop(-4.05,.30,-1.555,-1.48,2.62,2.95,T,r=.004,chia=.9,uv=1.),hop(-4.05,.30,-1.555,-1.48,-.07,.05,T,**k)]
    for a,b in zip(xs,xs[1:]): K.append(kinh_o(a+.025,b-.025,.05,2.62,-1.518))
    L+=[luoi_mieng(tx(-4.05,a,b,2.70,2.95,1,'be-tong',2.6),1,2) for a,b in((-1.60,-1.555),(-1.48,-1.45))]      # dau tuong hai ben dam cua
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
    X0,X1,Y0,Y1=-9.35,1.13,-1.9,5.05; Z0,Z1=2.93,3.68
    A=[tz(3.35,X0+.06,X1-.06,Y0+.06,Y1-.06,1,'mai-be-tong',2.6,do=.4),tz(3.2,X0+.06,X1-.06,Y0+.06,Y1-.06,-1,'tran-den',1.4,do=.45)]
    b=.105
    A.append(dat_song(tam_song(X0,X1,b,.016,'diem-xanh',Z1-Z0-.05,Z0+.02,do=.62),'-y',Y0))
    A.append(dat_song(tam_song(-X1,-X0,b,.016,'diem-xanh',Z1-Z0-.05,Z0+.02,do=.4),'+y',Y1))
    A.append(dat_song(tam_song(-Y1,-Y0,b,.016,'diem-xanh',Z1-Z0-.05,Z0+.02,do=.5),'-x',X0)); A.append(dat_song(tam_song(Y0,-.63,b,.016,'diem-xanh',Z1-Z0-.05,Z0+.02,do=.6),'+x',X1))
    # mat trong diem mai va mat duoi
    A+=[ty(Y0+.06,X0+.06,X1-.06,3.35,Z1-.03,1,'diem-trong',do=.3),ty(Y1-.06,X0+.06,X1-.06,3.35,Z1-.03,-1,'diem-trong',do=.3),tx(X0+.06,Y0+.06,Y1-.06,3.35,Z1-.03,1,'diem-trong',do=.3),tx(X1-.06,Y0+.06,Y1-.06,3.35,Z1-.03,-1,'diem-trong',do=.3)]
    A+=[ty(Y0+.06,X0+.06,X1-.06,Z0+.02,3.2,1,'diem-trong',do=.3),tx(X1,-.63,Y1,3.2,Z1-.03,1,'diem-trong',do=.3)]
    C.them('mai-cafe',A,'mat',roi='mai-cafe')
    k=dict(r=.006,chia=1.1); L=[]
    for z0,z1,e in((Z1-.035,Z1+.005,.022),(Z0,Z0+.03,.020)):
        L+=[hop(X0-e,X1+e,Y0-e,Y0+.07,z0,z1,'diem-vien',**k),hop(X0-e,X1+e,Y1-.07,Y1+e,z0,z1,'diem-vien',**k),hop(X0-e,X0+.07,Y0+.07,Y1-.07,z0,z1,'diem-vien',**k),hop(X1-.07,X1+e,Y0+.07,Y1-.07,z0,z1,'diem-vien',**k)]
    L+=[luoi_mieng(ty(Y1-.02,X0+.06,X1,Z0+.02,3.2,-1,'diem-trong'),12,1),luoi_mieng(tz(3.2,X1-.07,X1,-.63,Y1,-1,'diem-trong'),1,6)]      # khep mat trong diem mai phia sau va phia giap nha
    # do tren mai: cuc nong may lanh, ong, o lay sang
    for x,y in((-1.2,3.6),(-2.35,3.6)): L+=cuc_nong(x,y,3.35)
    L+=[ong(muot([(-1.2,3.95,3.62),(-1.2,4.4,3.55),(-1.2,4.4,3.36)],3),.022,'xam-nhat',n=6),hop(-7.4,-5.4,1.0,2.6,3.35,3.47,'diem-vien',r=.008,chia=1.,bo='-z'),hop(-7.32,-5.48,1.08,2.52,3.47,3.485,'kinh-mo',r=.004,chia=1.,bo='-z')]
    C.them('mai-cafe',L,roi='mai-cafe')
def cuc_nong(x,y,z):
    """Cuc nong may lanh: hop thep, luoi quat."""
    L=[hop(x-.42,x+.42,y-.15,y+.15,z+.10,z+.68,'xam-nhat',r=.012,chia=.85,bo='-z')]+[hop(x+s*.30-.03,x+s*.30+.03,y-.19,y+.19,z,z+.10,'thep-den',r=.003,chia=.8,bo='-z') for s in(-1,1)]
    L.append(xoay([(.235,0),(.23,.018),(.20,.022),(0,.022)],16,'xam-dam',goc=95).bien(dich(x-.10,y-.15,z+.39)@quay('x',90)))
    for r in(.12,): L.append(ong([(x-.10+r*math.cos(t),y-.176,z+.39+r*math.sin(t)) for t in np.linspace(0,2*math.pi,12,endpoint=False)],.005,'xam-nhat',n=3,kin=True))
    return L
# ------------------------------------------------ hanh lang + van phong
YV0,YV1=-.5,7.3
CUA=(5.24,7.93,0,2.70); CONG=(2.50,3.42,0,2.14)
HOC=(1.25,1.35,1.74,2.25)            # hoc tuong trang hanh lang: X day hoc, X mat gach, Y cuoi hoc, Z mep duoi dai gach
BP=(2.70,3.355,.375,.425,2.42)       # binh phong trang ngay sau cong: x0 x1 y0 y1 dinh
THAP=2.59                            # tran hanh lang ha thap, di cung tang-tren
def vo_van_phong(C):
    C.them('san-hanh-lang',[tz(0,1.25,3.4,YV0,YV1,1,'san-mai',2.6)],'mat',ch='B')
    C.them('san-van-phong',[tz(0,3.4,9.,YV0,YV1,1,'san-xuong-ca',3.0,goc45=True)],'mat',ch='B')
    L=[tx(9.,YV0,YV1,0,3.2,-1,'gach',G1),ty(YV0,3.4,9.,0,3.2,1,'gach',G1,lo=[(5.24,7.93,0,2.70),(3.4,3.42,0,2.14)]),ty(YV1,3.4,9.,0,3.2,-1,'be-tong',2.6)]
    XH,XG,YH,ZH=HOC; YT=YV0+.08; L+=[tx(XH,YV0,YH,0,ZH,1,'vua-trang',2.2),tx(XG,YT,YH,ZH,3.2,1,'gach',G1),tx(XG,YH,YV1,0,3.2,1,'gach',G1),ty(YH,XH,XG,0,ZH,-1,'gach',G1),tz(ZH,XH,XG,YV0,YH,-1,'vua-trang',2.2)]
    a,b=1.77,2.21; L+=[ty(YV0,XH,a,0,ZH,1,'vua-trang',2.2),ty(YT,XG,a,ZH,3.2,1,'gach',G1),ty(YT,a,b,0,3.2,1,'gach',G1),tx(a,YV0,YT,0,ZH,-1,'gach',G1),tx(b,YV0,YT,0,3.2,1,'gach',G1),tz(ZH,XG,a,YV0,YT,-1,'vua-trang',2.2),ty(YV0,b,3.4,0,3.2,1,'vua-trang',2.2,lo=[(2.50,3.4,0,2.14)]),ty(YV1,XG,3.4,0,3.2,-1,'vua-trang',2.2)]
    a,b,c,d,z1=BP; L+=[ty(d,a,b,0,z1,1,'vua-trang',2.2),ty(c,a,b,0,z1,-1,'vua-trang',2.2)]
    # ma cua
    x0,x1,_,z1=CUA; L+=[tx(x0,-.62,YV0,0,z1,1,'gach',G1),tx(x1,-.62,YV0,0,z1,-1,'gach',G1),tz(z1,x0,x1,-.62,YV0,-1,'gach',G1)]
    x0,x1,_,z1=CONG; L+=[tx(x0,-.62,YV0,0,z1,1,'gach',G1),tx(x1,-.62,YV0,0,z1,-1,'gach',G1),tz(z1,x0,x1,-.62,YV0,-1,'gach',G1)]
    C.them('tuong-van-phong',L,'mat',ch='B')
    # ngoai
    N=[ty(-.62,2.5,9.15,-.12,3.2,-1,'gach',G1,lo=[CUA,CONG]),ty(-.62,1.05,2.5,-.12,3.2,-1,'be-tong',2.6),tx(9.15,-.62,7.45,-.12,3.2,1,'gach',G1,do=.5),ty(7.45,1.0,9.15,-.12,3.2,1,'gach',G1,do=.4),tx(1.0,4.9,7.45,-.12,3.2,-1,'gach',G1,do=.4)]
    C.them('ngoai-van-phong',N,'mat')
    v=[mu(1.0,2.5,-.62,-.5,3.2),mu(2.5,9.15,-.62,-.5,3.2),mu(9.,9.15,-.5,7.3,3.2),mu(1.0,9.15,7.3,7.45,3.2),mu(1.0,1.35,4.9,7.3,3.2),mu(1.25,1.35,-.5,4.9,3.2),mu(1.35,2.21,-.5,-.42,3.2)]; C.them('mu-van-phong',v,ch='B')
def cua_luoi(C):
    """Cua luoi thep xanh cua van phong va cong vao hanh lang."""
    X='thep-xanh'; k=dict(r=.004,chia=.9); L=[];K=[]
    xs=(5.27,6.10,6.99,7.90); zs=(.61,1.13,1.67,2.18)
    for x in xs: L.append(hop(x-.032,x+.032,-.595,-.525,0,2.70,X,**k))
    L+=[hop(5.24,7.93,-.595,-.525,2.64,2.70,X,**k),hop(5.24,7.93,-.595,-.525,0,.07,X,**k)]+[hop(5.27,7.90,-.585,-.535,z-.024,z+.024,X,**k) for z in zs]
    for a,b in zip(xs,xs[1:]): K.append(kinh_o(a+.03,b-.03,.07,2.64,-.56))
    for x in(6.93,7.05): L.append(thanh((x,-.50,.92),(x,-.50,1.22),.009,'thep-den',n=6))
    xs=(2.53,2.96,3.39)
    for x in xs: L.append(hop(x-.028,x+.028,-.59,-.53,0,2.14,X,**k))
    L+=[hop(2.50,3.42,-.59,-.53,2.08,2.14,X,**k),hop(2.50,3.42,-.59,-.53,0,.06,X,**k)]+[hop(2.53,3.39,-.58,-.54,z-.02,z+.02,X,**k) for z in(.50,1.02,1.55)]
    for a,b in zip(xs,xs[1:]): K.append(kinh_o(a+.026,b-.026,.06,2.08,-.56))
    L+=[thanh((x,-.64,.92),(x,-.64,1.20),.009,'inox',n=6) for x in(2.91,3.01)]
    L+=[hop(a,b,-.622,-.498,-.125,-.0015,'da-vien',r=.004,chia=1.,bo='-z +y') for a,b in((5.24,7.93),(2.50,3.42))]      # nguong cua
    C.them('cua-luoi',L); C.them('kinh-cua-luoi',K,loai='kinh')
def vach_kinh(C):
    """Vach kinh suot ngan van phong voi hanh lang, ray den tren duoi, canh cua tay nam inox."""
    T='thep-den'; k=dict(r=.004,chia=1.); L=[hop(3.365,3.435,YV0,YV1,3.10,3.2,T,**k),hop(3.37,3.43,YV0,YV1,0,.055,T,**k)]; K=[]; ys=[YV0,.56,1.37,2.29,3.31,4.28,5.30,6.30,YV1]
    for y in ys[1:-1]: L.append(hop(3.392,3.408,y-.008,y+.008,.05,3.10,'nep-kinh',r=.002,chia=1.6,bo='-z +z'))
    for a,b in zip(ys,ys[1:]): K.append(kinh_x(3.40,a+.008,b-.008,.055,3.10))
    for X in(3.34,3.46): L+=[thanh((X,3.56,.90),(X,3.56,1.58),.0135,'inox',n=8,chia=.5)]
    L+=[thanh((3.34,3.56,z),(3.46,3.56,z),.009,'inox',n=6,nap=False) for z in(1.0,1.48)]
    C.them('vach-kinh',L,ch='B'); C.them('kinh-vach',K,loai='kinh',ch='B')
# ------------------------------------------------ tang tren
YK=2.66; X0T,X1T=1.12,9.15
H3=6.40           # dinh tuong tang tren: cao hon de bai 20 cm de mep gach va dam kinh khop anh
CSO=(7.55,8.72,6.86,7.42)
HOP=(5.80,9.22,2.56,7.52,7.78)      # hop cau thang: x0 x1 y0 y1 dinh. Tuong bac va dong thuoc tang-tren, tuong nam, tay va mai kinh thuoc mai-tren
def vo_tang_tren(C):
    R='tang-tren'; Z=T3; H=H3
    C.them('san-tren',[tz(Z,1.2,9.,YV0,YV1,1,'san-xuong-ca',1.85,goc45=True)],'mat',roi=R,ch='C')
    L=[ty(YV1,1.2,9.,Z,H,-1,'gach',G3,le=(.13,.2)),tx(9.,-.62,YV1,Z,H,-1,'be-tong',2.6)]
    x0,x1,y0,y1,zz=HOP; cs=CSO; bt=lambda f,*q,**k:f(*q,'be-tong',2.6,**k)
    L+=[bt(ty,YV1,x0,9.,H,zz,-1,do=.7,lo=[cs]),bt(tx,9.,y0,YV1,H,zz,-1,do=.7),bt(tz,cs[2],cs[0],cs[1],YV1,y1,1,do=.7),bt(tz,cs[3],cs[0],cs[1],YV1,y1,-1,do=.7),bt(tx,cs[0],YV1,y1,cs[2],cs[3],1,do=.7),bt(tx,cs[1],YV1,y1,cs[2],cs[3],-1,do=.7)]
    C.them('tuong-tren',L,'mat',roi=R,ch='C')
    e=.035; k2=dict(r=.004,chia=1.); C.them('cua-so-tren',[hop(cs[0],cs[1],y1-.08,y1-.04,cs[2],cs[2]+e,'thep-xanh',**k2),hop(cs[0],cs[1],y1-.08,y1-.04,cs[3]-e,cs[3],'thep-xanh',**k2)]+[hop(x-e/2,x+e/2,y1-.08,y1-.04,cs[2],cs[3],'thep-xanh',**k2) for x in(cs[0]+e/2,(cs[0]+cs[1])/2,cs[1]-e/2)],roi=R,ch='C')
    N=[ty(7.45,X0T,X1T,3.2,H,1,'gach',G1,do=.4),tx(X1T,-.62,7.45,3.2,H,1,'be-tong',2.6,do=.4),ty(-.62,X0T,X1T,3.2,Z+.10,-1,'thep-den',do=.4),tx(X0T,-.62,7.45,3.2,Z+.10,-1,'thep-den',do=.4),tz(3.2,X0T,X1T,-.62,7.45,-1,'tran-den',1.4,do=.45),ty(-.62,9.,X1T,Z+.10,H,-1,'be-tong',2.6,do=.4)]+[bt(ty,y1,x0,x1,H,zz,1,do=.4,lo=[cs]),bt(tx,x1,y0,y1,H,zz,1,do=.4),bt(tx,x0,YV1,y1,H,zz,-1,do=.4),bt(ty,y0,9.,x1,H,zz,-1,do=.4),bt(tz,H,x0,x1,7.45,y1,-1,do=.4),bt(tz,H,X1T,x1,y0,7.45,-1,do=.4)]
    for q in N: q.day=((1,7.45,.002),(0,9.15,.002),(1,-.62,-.002),(2,3.2,-.003))      # luc xuat noi vo tang tren ra 2 mm va xuong 3 mm: trum len dau tuong tang duoi, khong trung mat voi no
    C.them('ngoai-tren',N,'mat',roi=R)
    a=1.36; C.them('tran-hanh-lang',[tz(THAP,a,3.355,-.41,7.29,-1,'tran-den',1.4,do=.45),tx(3.355,-.41,7.29,THAP,3.2,1,'tran-den',1.4,do=.45),tx(a,-.41,7.29,THAP,3.2,-1,'tran-den',1.4,do=.3),ty(-.41,a,3.355,THAP,3.2,-1,'tran-den',1.4,do=.3),ty(7.29,a,3.355,THAP,3.2,1,'tran-den',1.4,do=.3)],'mat',roi=R)
    C.them('mu-tren',[mu(X0T,x0,7.3,7.45,H),mu(9.,X1T,-.62,y0,H),mu(x0,x1,7.3,y1,zz),mu(9.,x1,y0,7.3,zz)],roi=R,ch='C')
def kinh_tang_tren(C):
    """Vach kinh khung den mat truoc va ben trai tang tren; vach kinh trong."""
    R='tang-tren'; T='thep-den'; Z=T3; k=dict(r=.004,chia=1.); L=[];K=[]
    xs=[1.16,2.72,4.28,5.84,7.40,8.96]
    for x in xs: L.append(hop(x-.032,x+.032,-.595,-.525,Z+.02,H3-.08,T,**k))
    L+=[hop(X0T,9.,-.61,-.51,H3-.12,H3+.002,T,**k),hop(X0T,9.,-.619,-.495,Z,Z+.104,T,**k),hop(1.16,8.96,-.585,-.535,Z+.98,Z+1.02,T,**k)]
    for a,b in zip(xs,xs[1:]): K.append(kinh_o(a+.03,b-.03,Z+.10,H3-.12,-.56))
    ys=[-.56,1.02,2.60,4.18,5.76,7.26]
    for y in ys: L.append(hop(1.13,1.20,y-.032,y+.032,Z+.02,H3-.08,T,**k))
    L+=[hop(X0T,1.21,-.51,7.3,H3-.12,H3+.002,T,**k),hop(X0T-.003,1.21,-.61,7.3,Z,Z+.10,T,**k),hop(1.14,1.19,-.56,7.26,Z+.98,Z+1.02,T,**k)]
    for a,b in zip(ys,ys[1:]): K.append(kinh_x(1.165,a+.03,b-.03,Z+.10,H3-.12))
    L.append(hop(X0T-.006,1.20,7.29,7.456,Z-.10,H3,T,r=.004,chia=1.1))      # nep goc che dau tuong gach phia tay
    C.them('khung-kinh-tren',L,roi=R); C.them('kinh-tren',K,loai='kinh',roi=R)
    # vach trong Y=2.66: ray san, dam tren den, ba nep, canh cua hai tay nam
    L=[hop(3.1,9.,YK-.045,YK+.045,Z,Z+.045,T,**k),hop(3.1,9.,YK-.07,YK+.07,Z+2.86,Z+3.10,T,**k)]; K=[]; xs=[3.12,4.30,5.92,7.50,8.98]
    for x in xs: L.append(hop(x-.012,x+.012,YK-.014,YK+.014,Z+.045,Z+2.86,'nep-kinh',r=.002,chia=1.4,bo='-z +z'))
    L.append(hop(3.08,3.14,YK-.05,YK+.05,Z,Z+3.10,T,**k))
    for a,b in zip(xs,xs[1:]): K.append(kinh_o(a+.012,b-.012,Z+.045,Z+2.86,YK).son('kinh-khoi'))
    for x in(8.66,6.78):
        for y in(YK-.055,YK+.055): L.append(thanh((x,y,Z+.74),(x,y,Z+1.38),.0125,'inox',n=8,chia=.4))
        L+=[thanh((x,YK-.055,Z+z),(x,YK+.055,Z+z),.008,'inox',n=6,nap=False) for z in(.86,1.26)]
    for x in(7.50,8.98): L+=[hop(x-.05,x+.05,YK-.018,YK+.018,Z+z,Z+z+.07,'inox',r=.003,chia=.5) for z in(.10,2.70)]
    C.them('vach-kinh-tren',L,roi=R,ch='C'); C.them('kinh-vach-tren',K,loai='kinh',roi=R,ch='C')
def mai_tren(C):
    R='mai-tren'; X0,X1,Y0,Y1=.92,9.30,-.82,7.60; Z=H3; hx,hy=5.90,2.66
    A=[tz(Z+.16,X0,X1,Y0,hy,1,'mai-be-tong',2.6,do=.4),tz(Z+.16,X0,hx,hy,Y1,1,'mai-be-tong',2.6,do=.4),tz(Z,X0,X1,Y0,hy,-1,'tran-den',1.4,do=.45),tz(Z,X0,hx,hy,Y1,-1,'tran-den',1.4,do=.45)]
    # hop thang: tuong nam va tay bay theo mai cung mai kinh; hai tuong kia dung lai voi tang tren
    x0,x1,y0,y1,zz=HOP; bt=lambda f,*q,**k:f(*q,'be-tong',2.6,**k)
    A+=[bt(ty,y0,x0,9.,Z+.16,zz,-1,do=.5),bt(tx,x0,y0,YV1,Z+.16,zz,-1,do=.4),bt(ty,y0+.12,x0+.12,9.,Z,zz,1,do=.6),bt(tx,x0+.12,y0+.12,YV1,Z,zz,1,do=.6),bt(tx,9.,y0,y0+.12,Z,zz,1,do=.4),bt(ty,YV1,x0,x0+.12,Z,zz,1,do=.4)]
    C.them('mai-tren',A,'mat',roi=R)
    k=dict(r=.007,chia=1.1); L=[]
    # vien mai den quanh
    z0,z1=Z-.04,Z+.30; L+=[hop(X0-.03,X1+.03,Y0-.03,Y0+.09,z0,z1,'thep-den',**k),hop(X0-.03,X0+.09,Y0+.09,Y1-.09,z0,z1,'thep-den',**k),hop(X1-.09,X1+.03,Y0+.09,hy+.004,z0,z1,'thep-den',**k),hop(X0-.03,hx+.004,Y1-.09,Y1+.03,z0,z1,'thep-den',**k)]
    # vanh hop thang va do kinh
    L+=[hop(x0-.03,x1+.03,y0-.03,y0+.15,zz,zz+.05,'thep-den',**k),hop(x0-.03,x1+.03,y1-.15,y1+.03,zz,zz+.05,'thep-den',**k),hop(x0-.03,x0+.15,y0+.15,y1-.15,zz,zz+.05,'thep-den',**k),hop(x1-.15,x1+.03,y0+.15,y1-.15,zz,zz+.05,'thep-den',**k)]
    for y in np.linspace(y0+.15,y1-.15,6)[1:-1]: L.append(hop(x0+.12,x1-.12,y-.03,y+.03,zz-.03,zz+.045,'thep-den',**k))
    L+=cuc_nong(3.0,5.8,Z+.16)+cuc_nong(4.15,5.8,Z+.16)
    C.them('mai-tren',L,roi=R)
    C.them('kinh-mai',[Phan([(x0+.12,y0+.12,zz+.03),(x1-.12,y0+.12,zz+.03),(x1-.12,y1-.12,zz+.03),(x0+.12,y1-.12,zz+.03)],[(0,0,1)]*4,None,[(0,1,2),(0,2,3)],'kinh-trang')],loai='kinh',roi=R)
