# -*- coding: utf-8 -*-
"""Chi tiết dùng khi bày đồ: khung dán tường, viền vòm, cửa gỗ, thảm quán, biển TRIEU HY MEDIA, bàn họp, cầu thang. Phần bày đồ nằm ở bay.py."""
import numpy as np, math
from luoi import *
from do_dac import *
from do_nho import chi_hinh
import chu
from nha_vo import T3,tx,ty,tz,YK
def D(ds,x,y,z=0,goc=0): return bien(ds,dat(x,y,z,goc))
def khung_he(huong,vt):
    """He toa do dan tren tuong: a ngang, b dung, c nho ra. huong: '-x','-y','+x','+y'."""
    c={'-x':(-1,0,0),'+x':(1,0,0),'-y':(0,-1,0),'+y':(0,1,0)}[huong]; b=np.array([0,0,1.]); a=np.cross(b,c); M=np.eye(4); M[:3,0]=a;M[:3,1]=b;M[:3,2]=c;M[:3,3]=vt; return M
def dai_khung(A,B,c0,c1,m,m_trong=None,vat=.004,kin=False,ngoai=True,uv=1.,day=False):
    """Khung vanh giua hai duong A (ngoai) va B (trong) cung so diem; mat truoc o c1, hai suon, mep vat."""
    A=np.asarray(A,float);B=np.asarray(B,float);K=len(A); ra=[]
    def tg(P):
        q=np.roll(P,-1,0)-np.roll(P,1,0) if kin else np.gradient(P,axis=0); return q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9)
    def phap(P,Q): t=tg(P); n=np.stack([t[:,1],-t[:,0]],1); s=np.sign(((P-Q)*n).sum()); return n*s
    na,nb=phap(A,B),phap(B,A); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]); 
    r=range(K if kin else K-1); T2=lambda o1,o2:[t for i in r for t in((o1+i,o1+(i+1)%K,o2+(i+1)%K),(o1+i,o2+(i+1)%K,o2+i))]
    e=lambda P,c:np.concatenate([P,np.full((K,1),c)],1); z=lambda n,s:np.concatenate([n,np.zeros((K,1))+s],1)
    V=np.concatenate([e(A-na*vat,c1),e(B-nb*vat,c1),e(A,c1-vat),e(A,c0)]); N=np.concatenate([z(na*0,1),z(na*0,1),z(na,0),z(na,0)]); U=np.concatenate([np.stack([L,L*0],1),np.stack([L,L*0+np.linalg.norm(A-B,axis=1)],1),np.stack([L,L*0-.02],1),np.stack([L,L*0-.02-(c1-c0)],1)])/uv; T=T2(0,K)+T2(0,2*K)+(T2(2*K,3*K) if ngoai else [])
    ra.append(Phan(V,N,U,sua_chieu(V,N,np.array(T)),m)); V=np.concatenate([e(B-nb*vat,c1),e(B,c1-vat),e(B,c0)]);N=np.concatenate([z(nb*0,1),z(nb,0),z(nb,0)]); U=np.concatenate([np.stack([L,L*0],1),np.stack([L,L*0+.01],1),np.stack([L,L*0+(c1-c0)],1)])/uv; ra.append(Phan(V,N,U,sua_chieu(V,N,np.array(T2(0,K)+T2(K,2*K))),m_trong or m)); return ra
def vom(x0,x1,z0,z1,r,seg=6,q=0):
    """Duong vien hinh vom hai goc tren bo ban kinh r, di tu chan trai len, sang phai, xuong; q diem chia tren canh thang."""
    P=[(x0,z0)]+[(x0,z0+(z1-r-z0)*t) for t in np.linspace(0,1,q+2)[1:-1]]
    P+=[(x0+r-r*math.cos(a),z1-r+r*math.sin(a)) for a in np.linspace(0,math.pi/2,seg+1)]+[(x0+r+(x1-x0-2*r)*t,z1) for t in (np.linspace(0,1,q+2)[1:-1] if x1-x0-2*r>.01 else [])]
    P+=[(x1-r+r*math.sin(a),z1-r+r*math.cos(a)) for a in np.linspace(0,math.pi/2,seg+1)]+[(x1,z0+(z1-r-z0)*t) for t in np.linspace(1,0,q+2)[1:-1]]+[(x1,z0)]; return np.array(P)
def mieng_atlas(goc,u,v,w,h,U4,m='bien',do=1.):
    q=tam(goc,u,v,w,h,m,do=do); q.U=np.stack([U4[0]+(U4[2]-U4[0])*q.st[:,0]/w,U4[1]+(U4[3]-U4[1])*q.st[:,1]/h],1); return q
def cua_go(w,h,m='go-cua',tay=1,k_=.05):
    """Canh cua go co khung; he (a,b,c); goc giua duoi."""
    L=[hop(-w/2+k_,w/2-k_,.008,h-k_,-.05,-.012,m,r=.003,go=1,uv=1.1,chia=.5)]
    for s in(-1,1): L.append(hop(s*w/2,s*(w/2-k_),0,h,-.06,.016,m,r=.004,go=1,uv=1.1,chia=.6))
    L.append(hop(-w/2+k_,w/2-k_,h-k_,h,-.06,.016,m,r=.004,go=0,uv=1.1,chia=.6)); x=tay*(w/2-k_-.075)
    L+=[hop(x-.022,x+.022,.93,1.15,-.014,-.004,'inox',r=.003),ong([(x,1.06,-.006),(x,1.06,.038),(x-tay*.03,1.06,.044),(x-tay*.125,1.06,.044)],.0085,'inox',n=6)]; return L
def khuon_cua(w,h,m='go-cua',day=.25,k_=.045):
    """Khuon cua go om het be day tuong; he (a,b,c), c am la vao trong tuong."""
    L=[hop(s*w/2,s*(w/2-k_),0,h,-day-.012,.016,m,r=.004,go=1,uv=1.1,chia=.6) for s in(-1,1)]+[hop(-w/2+k_,w/2-k_,h-k_,h,-day-.012,.016,m,r=.004,go=0,uv=1.1,chia=.6)]
    return L
def canh_cua(w,h,m='go-cua',d=.042):
    """Canh cua go: ban le o goc (0,0), canh vuon theo +X, day ve -Y."""
    L=[hop(0,w,-d,0,.008,h,m,r=.004,go=2,uv=1.1,chia=.5)]; x=w-.075
    for s,y in((1,.0),(-1,-d)): L+=[hop(x-.022,x+.022,y,y+s*.009,.93,1.15,'inox',r=.003),ong([(x,y+s*.006,1.06),(x,y+s*.048,1.06),(x-.03,y+s*.054,1.06),(x-.125,y+s*.054,1.06)],.0085,'inox',n=8)]
    return L+[tru(0.,.004,z,z+.10,.008,'inox',n=8) for z in(.25,1.25,2.2)]
def lat_nguoc(p): p.N=-p.N; p.T=p.T[:,::-1]; return p
# =================================================== QUAN
def tham_quan():
    """Tham oval ba mau nhu anh: chia vung bang CDT, moi vung mot mau nhuom."""
    from mathutils.geometry import delaunay_2d_cdt; from mathutils import Vector
    x0,yc,r,x1=-5.05,1.435,1.27,-.95; tr=(x0+r,yc); P=[(tr[0]+r*math.cos(a),yc+r*math.sin(a)) for a in np.linspace(math.pi/2,3*math.pi/2,40)]+[(x1-.0-r+r*math.cos(a),yc+r*math.sin(a)) for a in np.linspace(-math.pi/2,math.pi/2,40)]
    n=len(P); C2=[(tr[0]-.08+.86*math.cos(a),yc+.86*math.sin(a)) for a in np.linspace(0,2*math.pi,40,endpoint=False)]; S=[((-6,1.44),(0,1.44)),((-6,1.07),(0,1.07)),((-6,1.66),(0,1.66)),((-4.64,0),(-4.64,3)),((-2.4,0),(-2.4,3))]
    vt=[Vector(p) for p in P+C2]; ed=[(i,(i+1)%n) for i in range(n)]+[(n+i,n+(i+1)%len(C2)) for i in range(len(C2))]
    for a,b in S: ed.append((len(vt),len(vt)+1)); vt+=[Vector(a),Vector(b)]
    V,_,F,*_=delaunay_2d_cdt(vt,ed,[],0,1e-5); V=np.array([(p.x,p.y) for p in V])
    def mau(x,y):
        cx=min(max(x,tr[0]),x1-r); 
        if math.hypot(x-cx,y-yc)>r-1e-4: return None
        tron=math.hypot(x-tr[0]+.08,y-yc)<.86
        if 1.07<y<1.66 and x>tr[0]-.35: return 'tham-reu'
        if y>1.44: return 'tham-xam' if tron or x>-2.4 else 'tham-dem'
        if x<-4.64: return 'tham-reu'
        return 'tham-cam'
    vs=[];mm=[];T=[]
    for f in F:
        c=V[list(f)].mean(0); m=mau(*c)
        if not m: continue
        for k in range(1,len(f)-1): T.append((len(vs),len(vs)+1,len(vs)+2)); vs+=[V[f[0]],V[f[k]],V[f[k+1]]]; mm+=[m]*3
    vs=np.array(vs); lo=vs.min(0); w,h=vs.max(0)-lo; Z=np.concatenate([vs,np.full((len(vs),1),.013)],1); q=Mieng(Z,np.tile((0,0,1.),(len(Z),1)),vs/1.1,vs-lo,T,mm,w,h)
    vien=ong(np.array([(*p,.007) for p in P]),.0075,'tham-vien',n=5,kin=True); return q,vien
# =================================================== VAN PHONG
def bien_hop(C):
    """Bien hop den TRIEU HY MEDIA tren tuong gach X=9; ngan go hat sang nhu anh."""
    W,H=2.53,1.23; M=khung_he('-x',(9.,4.35,.92)); g='go-bien'; d=.135; L=[]; X=lambda s:s*W; Z=lambda t:(1-t)*H   # khung_he(-x): a = -Y, goc a=0 tai Y=4.35
    k=dict(r=.004,chia=.5,uv=.9); f=.062
    L+=[hop(0,W,H-f,H,0,d+.02,g,go=0,**k),hop(0,W,0,f,0,d+.02,g,go=0,**k),hop(0,f,f,H-f,0,d+.02,g,go=1,**k),hop(W-f,W,f,H-f,0,d+.02,g,go=1,**k)]
    b=.021
    def ngang(s0,s1,t): L.append(hop(X(s0),X(s1),Z(t)-b,Z(t)+b,.004,d+.0012,g,go=0,**k))
    def dung(s,t0,t1): L.append(hop(X(s)-b,X(s)+b,Z(t1),Z(t0),.004,d,g,go=1,**k))
    ngang(.03,.795,.250); ngang(.20,.785,.812); ngang(.03,.215,.785); dung(.443,.05,.25); dung(.800,.05,.46); dung(.218,.25,.95); dung(.787,.46,.95); ngang(.787,.97,.462); dung(.51,.812,.95)
    # tam khung phim co nut phat va o rang cua
    a0,a1,z0,z1=X(.032)+.03,X(.218)-.03,Z(.785)+.03,Z(.250)-.03; w_=a1-a0; cz=(z0+z1)/2; dd=.10; hh=z1-z0
    def o_(x0,x1,y0,y1): L.append(hop(x0,x1,y0,y1,dd-.022,dd,g,r=.003,chia=.5,uv=.9,go=1))
    rz=.055; k1=[a0,a0+w_*.17,a0+w_*.30,a0+w_*.435,a0+w_*.565,a0+w_*.70,a0+w_*.83,a1]
    for y0,y1 in((z1-.045-rz,z1-.045),(z0+.045,z0+.045+rz)): [o_(k1[i],k1[i+1],y0,y1) for i in(0,2,4,6)]
    o_(a0,a1,z1-.045,z1); o_(a0,a1,z0,z0+.045); yt,yd=z1-.045-rz,z0+.045+rz; o_(a0,a1,yt-.035,yt); o_(a0,a1,yd,yd+.035); o_(a0,a0+.045,yd+.035,yt-.035); o_(a1-.03,a1,yd+.035,yt-.035)
    s=.135; cx=(a0+a1)/2+.008; L.append(dun(np.array([(cx-s*.62,cz-s),(cx+s*.95,cz),(cx-s*.62,cz+s)]),dd-.03,dd,g,vat=.003,uv=.9))
    # tam may quay o duoi phai
    a0,a1,z0,z1=X(.787)+b+.012,W-f-.012,f+.012,Z(.462)-b-.012; e=.022; L+=[hop(a0,a1,z1-e,z1,.05,.085,g,go=0,**k),hop(a0,a1,z0,z0+e,.05,.085,g,go=0,**k),hop(a0,a0+e,z0+e,z1-e,.05,.085,g,go=1,**k),hop(a1-e,a1,z0+e,z1-e,.05,.085,g,go=1,**k)]
    # máy quay chạm nổi trên tấm gỗ sẫm sau ô kính nhỏ, hình theo public/images/COMPANY LOGO.png
    L.append(hop(a0+e*.6,a1-e*.6,z0+e*.6,z1-e*.6,.050,.060,'go-dam',r=.001,go=1)); cx,cz=(a0+a1)/2,(z0+z1)/2; q=(a1-a0)/.30; X_=[]; o=lambda x,y,r:[(cx+(x+r*math.cos(t))*q,cz+(y+r*math.sin(t))*q) for t in np.linspace(0,2*math.pi,48,endpoint=False)]; c_=lambda P:[(cx+x*q,cz+y*q) for x,y in P]
    for x,y,r in((-.036,.092,.036),(.034,.096,.029)): X_.append(chu.mieng(o(x,y,r),.0036,'dong-la',trong=o(x,y,r*.60),c=.060)); X_.append(chu.mieng(o(x,y,r*.30),.0036,'dong-la',c=.060))
    X_+=[chu.mieng(np.array(c_(chu.bo(-.066,.044,.000,.058,.008))),.0036,'dong-la',c=.060),chu.mieng(np.array(c_([(.048,.020),(.086,-.002),(.086,.060),(.048,.038)])),.0036,'dong-la',c=.060),chu.mieng(np.array(c_([(-.010,-.004),(.000,-.004),(-.052,-.118),(-.062,-.118)])),.0036,'dong-la',c=.060),chu.mieng(np.array(c_([(-.014,-.004),(-.002,-.004),(.046,-.118),(.036,-.118)])),.0036,'dong-la',c=.060),chu.mieng(np.array(c_([(-.012,-.004),(-.004,-.004),(-.004,-.122),(-.012,-.122)])),.0036,'dong-la',c=.060)]
    # chữ dày 14 mm đặt sát tấm sáng, đủ mỏng để chỉ nằm trong hình; dòng MEDIA và hai gạch chạm nổi 3 mm
    cx=(X(.231)+X(.775))/2+.012; rg=X(.775)-X(.231)-.115; t,w=chu.chu3d('TRIEU HY',.300,'chu-nau',day=.014,gian=1.0,vat=.0012); k_=min(1.,rg/w); X_+=bien(t,dich(cx,Z(.625),.0115)@np.diag([k_,1,1,1.])); t,w=chu.chu3d('MEDIA',.066,'chu-nau',day=.004,font='Inter-Bold.otf',gian=1.5,vat=.0005,a=cx,b=Z(.752),c=.0112); X_+=t; ln=(rg*.98-w)/2-.035
    X_+=[chu.mieng(np.array(chu.bo(cx+s_*(w/2+.035)+min(0,s_)*ln,cx+s_*(w/2+.035)+max(0,s_)*ln,Z(.752)+.0295,Z(.752)+.0365,.002,3)),.004,'chu-nau',c=.0112) for s_ in(-1,1)]
    C.them('bien-hop',bien(L,M)); C.them('bien-chu',chi_hinh(bien(X_,M)))
    C.them('bien-nen',[hop(f*.5,W-f*.5,f*.5,H-f*.5,.0,.0105,'vua-vang',r=.001,uv=1.3,bo='-z').bien(M)])
def ban_hop_vp():
    P=bo_goc_tg([(7.20,5.42),(5.93,5.42),(5.75,2.80),(7.38,2.80)],.10,4); L=[dun(P,.712,.75,'go-oc-cho',vat=.006,uv=1.15,go=1,chia=.3)]
    for y in(4.95,3.28):
        for s in(-1,1): L.append(thanh_vuong((6.565+s*.40,y,.712),(6.565+s*.56,y,0),.075,.014,'thep-den',r=.002,len_=(0,1,0),chia=.4))
        L+=[hop(6.565-.42,6.565+.42,y-.037,y+.037,.696,.712,'thep-den',r=.002,chia=.6),hop(6.565-.57,6.565+.57,y-.037,y+.037,0,.014,'thep-den',r=.002,chia=.6)]
    L.append(hop(6.40,6.73,3.32,4.91,.06,.696,'go-dam',r=.004,go=1,uv=1.1,chia=.5)); return L
# =================================================== TANG TREN (z tinh tu san 3,3)
def cau_thang():
    """Cau thang thep den hai ve: ve mot doc tuong gach len chieu nghi, ve hai chay ve phia vach kinh."""
    L=[]; X0,bx,h=5.30,.277,.159; Ya,Yb=6.10,7.30; xl=X0+7*bx; zl=8*h; T='thep-den'; k=dict(r=.004,chia=.62)
    for i in range(7): x=X0+i*bx; z=h*(i+1); L+=[hop(x+.012,x+.030,Ya+.03,Yb,z-h,z-.03,T,bo='+z',**k),hop(x-.012,x+bx+.02,Ya+.03,Yb,z-.030,z,'da-bac',r=.005,chia=.62,uv=1.)]
    L+=[hop(xl+.012,xl+.03,Ya+.03,Yb,zl-h,zl-.03,T,bo='+z',**k),hop(xl-.012,9.,Ya-.02,Yb,zl-.035,zl,'da-bac',r=.005,chia=.62,uv=1.),hop(xl,9.,Ya-.02,Ya+.05,zl-.22,zl-.035,T,**k)]
    L.append(thanh_vuong((X0-.10,Ya,.02),(xl+.03,Ya,zl-.02),.05,.25,T,r=.004,chia=.6)); L.append(hop(X0-.07,X0-.01,Ya-.03,Ya+.03,0,1.10,T,r=.004,chia=.6))
    by=.2375; Yc=6.06; X2=7.24; X3=8.32; m=13; ze=zl+m*h
    for j in range(m-1): y=Yc-j*by; z=zl+h*(j+1); L+=[hop(X2+.05,X3-.05,y-.030,y-.012,z-h-.02,z-.03,T,bo='+z',**k),hop(X2+.05,X3-.05,y-by-.02,y+.012,z-.030,z,'da-bac',r=.005,chia=.62,uv=1.)]
    y1=Yc-(m-1)*by; L+=[hop(X2+.0,X3,2.69,y1+.01,ze-.035,ze,'da-bac',r=.005,chia=.62,uv=1.),hop(X2+.05,X3-.05,2.69,y1-.03,ze-.20,ze-.036,T,**k)]; L.append(hop(X2+.05,X3-.05,y1-.03,y1-.012,ze-h-.02,ze-.035,T,bo='+z',**k))
    dy=(ze-zl)/(m*by); a=lambda y:zl+(Yc-y)*h/by       # cao do mui bac theo y
    for x in(X2+.025,X3-.025): L.append(thanh_vuong((x,Yc+.02,a(Yc)+.065),(x,y1-.10,a(y1-.10)+.065),.045,.245,T,r=.004,chia=.6))
    # tay vin va song
    tv=lambda P:[thanh_vuong(P[i],P[i+1],.045,.028,T,r=.004,chia=.8) for i in range(len(P)-1)]
    ax=lambda x:h*(1+(x-X0)/bx)      # mui bac ve mot
    L+=tv([(X0-.04,Ya,1.10),(xl+.03,Ya,ax(xl)+.93-.03)])+tv([(X2+.025,Yc,a(Yc)+1.02),(X2+.025,y1-.10,a(y1-.10)+1.02)]); L.append(hop(xl+.0,xl+.05,Ya-.0275,Ya+.0275,zl-.2,ax(xl)+.93,T,r=.004,chia=.6))
    for x in np.arange(X0+.09,xl-.02,.111): L.append(thanh((x,Ya,ax(x)-.02),(x,Ya,1.10+(x-X0+.04)*(ax(xl)+.90-1.10)/(xl+.03-X0+.04)-.01),.0065,T,n=4,chia=1.2,nap=False))
    for y in np.arange(Yc-.10,y1-.09,-.118): L.append(thanh((X2+.025,y,a(y)+.12),(X2+.025,y,a(y)+1.01),.0065,T,n=4,chia=1.2,nap=False))
    return L
