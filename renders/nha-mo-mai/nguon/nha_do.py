"""Dat do dac tung phong cua nha Hy Garden theo so do lay tu bon anh that."""
import numpy as np, math
from luoi import *
from do_dac import *
from be_mat_nha import o_uv,b_uv
from nha_vo import T3,tx,ty,tz,YK,VOM,BP,tam_song,dat_song
def D(ds,x,y,z=0,goc=0): return bien(ds,dat(x,y,z,goc))
def ne_tuong(ds,x0=None,x1=None,y0=None,y1=None,d=.20,h=.015):
    """La vuot toi tuong thi uon doc theo tuong: phan nam trong khoang d truoc tuong bi ep dan, khong diem nao toi gan tuong hon h."""
    ds=[p.chep() for p in phang(ds)]
    for p in ds:
        for k,g,s in((0,x0,-1),(0,x1,1),(1,y0,-1),(1,y1,1)):
            if g is None: continue
            a=g-s*(h+d); t=(p.V[:,k]-a)*s; q=t>0; p.V[q,k]=a+s*d*(1-np.exp(-t[q]/d))
    return ds
def nho(ds,s): return bien(ds,np.diag([s,s,s,1.])) if s!=1 else ds      # thu phong deu, phap tuyen giu nguyen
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
def tuong_co_bien(goc,u,v,poly,o,m,uv,U4,mb):
    """Tuong phang da giac loi co mot o chu nhat (s0,s1,t0,t1) mang anh bien, tat ca chung mot mieng anh sang nen khong lo mep."""
    P=[tuple(p) for p in np.asarray(poly,float)]; goc=np.asarray(goc,float);u=np.asarray(u,float);v=np.asarray(v,float); s0,s1,t0,t1=o; lo=np.min(P,0); hi=np.max(P,0)
    def cat(Q,k,g,d):
        R=[]
        for i,a in enumerate(Q):
            b=Q[(i+1)%len(Q)]; fa,fb=d*(a[k]-g),d*(b[k]-g)
            if fa>=0: R.append(a)
            if fa*fb<0: f=fa/(fa-fb); R.append(tuple(a[q]+(b[q]-a[q])*f for q in(0,1)))
        return R
    def chen(Q,k,g,S):          # them dinh tren canh k=g de khong ho mach noi
        R=[]
        for i,a in enumerate(Q):
            b=Q[(i+1)%len(Q)]; R.append(a)
            if abs(a[k]-g)<1e-9 and abs(b[k]-g)<1e-9: j=1-k; R+=[tuple((q,g) if k==1 else (g,q)) for q in sorted((q for q in S if min(a[j],b[j])+1e-6<q<max(a[j],b[j])-1e-6),reverse=b[j]<a[j])]
        return R
    giua=cat(cat(P,1,t0,1),1,t1,-1); M=[(chen(cat(P,1,t1,1),1,t1,(s0,s1)),m),(chen(cat(P,1,t0,-1),1,t0,(s0,s1)),m),(cat(giua,0,s0,-1),m),(cat(giua,0,s1,1),m),([(s0,t0),(s1,t0),(s1,t1),(s0,t1)],mb)]; ST=[];U=[];T=[];mv=[]
    for Q,ten in M:
        Q=np.array(Q); k=len(ST); D=np.concatenate([Q.mean(0)[None],Q]); ST+=list(D); mv+=[ten]*len(D); T+=[(k,k+1+i,k+1+(i+1)%len(Q)) for i in range(len(Q))]
        U+=list(D/uv) if ten!=mb else [(U4[0]+(U4[2]-U4[0])*(a-s0)/(s1-s0),U4[1]+(U4[3]-U4[1])*(b-t0)/(t1-t0)) for a,b in D]
    ST=np.array(ST); w,h=hi-lo; return Mieng(goc+ST[:,:1]*u+ST[:,1:]*v,np.tile(np.cross(u,v),(len(ST),1)),U,ST-lo,T,mv,w,h,1.)
def may_lanh(w=1.0,h=.31,d=.22):
    """Dan lanh treo tuong; he (a ngang, b dung, c nho ra), goc giua mep duoi."""
    P=[(0,0),(.10,-.005),(.17,.03),(.205,.10),(.215,.20),(.205,.29),(.17,h),(0,h)]; V=[];N=[];T=[]; K=len(P); Pn=np.array(P); t=np.gradient(Pn,axis=0); n=np.stack([t[:,1],-t[:,0]],1); n/=np.linalg.norm(n,axis=1,keepdims=True)
    for a in np.linspace(-w/2,w/2,5): 
        for (c,b),q in zip(P,n): V.append((a,b,c));N.append((0,q[1],q[0]))
    T=luoi_o(K-1,4); V=np.array(V);N=np.array(N); L=[Phan(V,N,None,sua_chieu(V,N,T),'nhua-trang')]
    for s in(-1,1): Q=np.array([(s*w/2,b,c) for c,b in P]); c0=Q.mean(0); VV=np.concatenate([c0[None],Q]); NN=np.tile((s,0.,0),(K+1,1)); L.append(Phan(VV,NN,None,sua_chieu(VV,NN,np.array([(0,1+i,1+(i+1)%K) for i in range(K)])),'nhua-trang'))
    L.append(hop(-w/2+.05,w/2-.05,.012,.045,.150,.192,'nhua-den',r=.004,chia=.5)); L.append(hop(-w/2+.04,w/2-.04,.049,.056,.186,.201,'nhua-xam',r=.001,chia=.6)); return L
def cua_go(w,h,m='go-cua',tay=1,k_=.05):
    """Canh cua go co khung; he (a,b,c); goc giua duoi."""
    L=[hop(-w/2+k_-.004,w/2-k_+.004,-.006,h-k_+.004,-.05,-.012,m,r=.003,go=1,uv=1.1,chia=.5)]      # an vao khung 4 mm, xuong duoi mat san: khong ho nen
    for s in(-1,1): L.append(hop(s*w/2,s*(w/2-k_),0,h,-.06,.016,m,r=.004,go=1,uv=1.1,chia=.6))
    L+=[hop(-w/2+k_,w/2-k_,h-k_,h,-.06,.016,m,r=.004,go=0,uv=1.1,chia=.6),hop(-w/2+k_,w/2-k_,-.02,.004,-.06,.006,m,r=.002,go=0,uv=1.1,chia=.8,bo='-z')]; x=tay*(w/2-k_-.075)      # thanh ngang tren va nguong cua
    L+=[hop(x-.022,x+.022,.93,1.15,-.014,-.004,'inox',r=.003),ong([(x,1.06,-.006),(x,1.06,.038),(x-tay*.03,1.06,.044),(x-tay*.125,1.06,.044)],.0085,'inox',n=6)]; return L
def den_lon(z=0,r=.040,h=.12,m='thep-den'):
    """Den ong treo tran: goc o mep tren."""
    return [xoay([(0,-h+.004),(r-.003,-h+.004)],8,'bong-sang').bien(np.eye(4)),xoay([(r-.003,-h+.004),(r,-h),(r,0)],8,m,goc=95)]
def lat_nguoc(p): p.N=-p.N; p.T=p.T[:,::-1]; return p
def bo_mat(p):
    """Bo mat tren phang cua mot khoi, giu dai vat: mat do nam o luoi `mat` de bong do net."""
    z=p.V[:,2].max(); k=((p.N[p.T][:,:,2]>.99)&(np.abs(p.V[p.T][:,:,2]-z)<1e-6)).all(1); p.T=p.T[~k]; u,g=np.unique(p.T,return_inverse=True); p.V,p.N,p.U=p.V[u],p.N[u],p.U[u]; p.T=g.reshape(-1,3); return p
def mat_ban(z,x0,x1,y0,y1,m,uv,doc='x',e=.004):
    """Mat ban phang cua luoi `mat`; doc: truc doc van go."""
    q=tz(z,x0+e,x1-e,y0+e,y1-e,1,m,uv)
    if doc=='x': q.U=q.U[:,::-1].copy()
    return q
def thut(P,d):
    """Da giac loi thut vao d, cung cong thuc voi `dun`."""
    P=np.asarray(P,float); e=np.roll(P,-1,0)-P; n=np.stack([e[:,1],-e[:,0]],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); v=n+np.roll(n,1,0); v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9)
    return P-(v if ((P-P.mean(0))*v).sum()>0 else -v)*d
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
H_TRON=.79; BAN_TRON=((-3.43,4.07),(-1.93,4.11),(-.47,4.14),(-1.42,-1.10),(-3.42,-1.20))
def quan(C):
    q,vien=tham_quan(); C.them('tham-quan',[q],'mat',ch='B'); L=[vien]
    # ---- vom cam tren tuong trai (mat -Y tai 4.72)
    M=khung_he('-y',(0,4.72,0)); cung=lambda a,b,z0:np.array([(VOM-a,z) for z in(1.18,1.32,1.46)]+[(VOM-a*math.cos(q),z0+b*math.sin(q)) for q in np.linspace(0,math.pi/2,17)]); A=cung(1.77,1.42,1.58); B=cung(1.38,1.03,1.585); L+=bien(dai_khung(A,B,0,.032,'son-cam',vat=.003),M)
    L.append(hop(VOM-.012,VOM+.006,4.688,4.72,1.22,3.2,'xam-nhat',r=.002,chia=.7,bo='+y -z +z'))
    # ---- bang ghe dai: be go, nem ngoi va nem lung boc vai xanh dem
    k=dict(r=.004,chia=.62,uv=1.1); L.append(hop(-8.9,-.10,4.35,4.72,0,.36,'go-soi',go=0,bo='+y +z -z',**k)); n=7; w=(8.9-.10)/n
    for i in range(n):
        x=-8.9+w*(i+.5); L.append(hop_tron(w-.004,.50,.14,.035,'vai-dem',seg=1,phong=.012,chia=.45,bo='+y -z -x +x').bien(dich(x,4.45,.405))); L.append(hop_tron(w-.004,.135,.735,.035,'vai-dem',seg=1,phong=.012,chia=.45,bo='+y -z -x +x').bien(dich(x,4.665,.835)))
    L.append(hop(-.10,-.06,4.18,4.72,0,1.22,'go-soi',go=2,**k)); L.append(hop(-8.94,-.06,4.655,4.72,1.203,1.222,'go-soi',r=.003,go=0,chia=1.,uv=1.1,bo='+y')); L.append(hop(-8.85,-.12,4.695,4.712,1.223,1.231,'day-led',r=.001,chia=1.5,bo='-z +y'))
    for x,y,z,m,g,h in((-3.90,4.50,.73,'vai-reu',-6,.42),(-3.44,4.46,.74,'vai-cam',7,.42),(-2.60,4.48,.76,'vai-o-liu',-8,.42),(-1.70,4.50,.75,'vai-xo',6,.40),(-1.02,4.50,.75,'vai-o-liu',-5,.40),(-.42,4.49,.75,'vai-cam',8,.38)): L.append(goi_tua(.44,h,.15,m,k=5).bien(dich(x,y,z)@quay('x',-13)@quay('y',g)))
    C.them('quan-bang-ghe',L,ch='B')
    # ---- nam ban tron, bay ghe vo
    L=[]
    for x,y in BAN_TRON: L+=D(ban_tron(.385,H_TRON),x,y)
    for x,y,g,m in((-3.55,3.68,7,'vai-reu'),(-2.10,3.72,-6,'vai-nau-nhat'),(-.68,3.80,-5,'vai-nau-nhat')): L+=D(ghe_vo(m),x,y,0,g)
    for x,y,g in((-.82,-.98,104),(-1.97,-1.14,-83),(-2.72,-1.16,97),(-4.02,-1.10,-80)): L+=D(ghe_thung(),x,y,0,g)
    C.them('quan-ban-ghe',L,ch='B')
    # ---- ban soi dai, sau ghe xoay
    L=ban_dai_soi(-4.62,-.46,.72,2.03); L[0]=bo_mat(L[0]); C.them('quan-mat-ban',[mat_ban(.75,-4.62,-.46,.72,2.03,'go-soi',1.15)],'mat',ch='B'); G=ghe_xoay(); G2=ghe_xoay('luoi-den','nhua-xam','vai-den')
    L+=[thanh((x,y,0),(x,y+s*.105,.704),.0085,'thep-den',n=5,chia=.5) for x in(-3.75,-1.35) for y in(1.713,1.086) for s in(-1,1)]      # chan chu V giua ban
    for x,y,g in((-4.08,2.20,190),(-2.96,2.26,182),(-1.88,2.30,176),(-2.92,.44,-3),(-1.86,.44,4)): L+=D(G,x,y,0,g)
    L+=D(G2,-4.02,.56,0,-8); C.them('quan-ban-dai',L,ch='B')
    # ---- do tren ban
    L=D(may_tinh(110),-3.98,1.80,.75,-14)+D(may_tinh(108),-3.62,1.00,.75,170)+D(coc_su('su-den'),-4.27,1.53,.75,-40)+[hop_tron(.15,.21,.012,.004,'giay',chia=.4).bien(dat(-4.13,.92,.757,-14)),thanh((-4.19,.88,.768),(-4.09,.99,.768),.004,'su-den',n=5)]
    L+=D(cay_agave(.085,.13,'chau-xam',n=34,dai=.225,seed=5),-3.24,1.40,.75)+D(cay_agave(.055,.10,'chau-xam',n=14,dai=.17,seed=1),-3.16,4.29,H_TRON)+D(cay_agave(.055,.10,'chau-toi',n=14,dai=.16,seed=2,ml='la-cam'),-1.76,4.31,H_TRON)+D(cay_agave(.050,.10,'chau-toi',n=14,dai=.16,seed=3),-.32,4.31,H_TRON)+D(cay_agave(.055,.10,'chau-trang',n=14,dai=.17,seed=4),-1.24,-1.24,H_TRON)+ne_tuong(D(cay_agave(.055,.10,'chau-toi',n=14,dai=.17,seed=6),-3.22,-1.36,H_TRON),y0=-1.445,d=.03,h=.005)+ne_tuong(D(cay_agave(.055,.10,'chau-xam',n=14,dai=.18,seed=7),.86,.05,.862),x1=1.,d=.05,h=.01)
    L.append(hop_tron(.17,.12,.008,.003,'giay',chia=.4).bien(dat(-3.48,-1.26,H_TRON+.004,20))); C.them('quan-do-ban',L,ch='B')
    C.them('quan-cay',ne_tuong(D(cay_co_canh(2.02,seed=2,n=22,chau_=(.19,.36,'chau-toi'),dai=.62),.44,4.28),x1=1.,y1=4.72)+ne_tuong(D(cay_thien_dieu(2.30,seed=3,n=17,chau_=(.17,.40,'chau-xam'),be=.19,mo=20,xoe=.30,cong=.10,han=(.42,-.62)),.53,-.76),x1=1.,y0=-1.44),ch='B',loai='la')
    # ---- hoc tuong: khung vien xanh dem, ria cam, long trang, ke, bien, ti vi
    M=khung_he('-x',(1.,0,0)); v=lambda a0,a1,z0,z1,r,**k:vom(-a1,-a0,z0,z1,r,**k); A=v(-.52,3.05,.86,3.03,.46,seg=8,q=3); B=v(-.32,2.88,.86,2.85,.30,seg=8,q=3); L=bien(dai_khung(A,B,0,.125,'son-dem','son-cam'),M)
    L.append(hop(.715,1.0,-.59,3.09,.68,.862,'son-dem',r=.008,chia=.45,bo='+x')); L.append(hop(.74,.76,-.54,3.04,.668,.679,'day-led',r=.001,chia=1.,bo='+z'))
    e=bo_goc(.60,.01,.004,1)
    for k_,(P,Q) in enumerate(((B[:-1],B[1:]),)):       # day den hat quanh mep trong
        I=v(-.305,2.865,.87,2.835,.285,seg=8,q=3); L.append(ong(np.concatenate([I,np.full((len(I),1),.030)],1),.006,'day-led',n=4,nap=False).bien(M))
    L+=[hop(.925,.985,.38,2.42,1.08,2.24,'nhua-den',r=.006,chia=.6,bo='+x')]; C.them('quan-hoc-tuong',L,ch='B')
    p=np.array([(-a,b) for a,b in v(-2.88,.32,.862,2.85,.30,seg=6)]); lo=p.min(0); g=tam_dagiac((.985,0,0),(0,-1,0),(0,0,1),np.stack([-p[:,0],p[:,1]],1) if False else v(-.32,2.88,.862,2.85,.30,seg=6),'vua-trang',2.2); C.them('quan-long-hoc',[tuong_co_bien((.985,0,0),(0,-1,0),(0,0,1),v(-.32,2.88,.862,2.85,.30,seg=6),(-2.10,-.63,2.335,2.335+1.47*144/512),'vua-trang',2.2,b_uv('hy'),'bien-tuong')],'mat',ch='B')
    C.them('quan-ti-vi',[tam_anh([(.924,2.40,1.10),(.924,.40,1.10),(.924,.40,2.225),(.924,2.40,2.225)],b_uv('tv'),'ti-vi',nu=4,nv=3)],ch='B')
    # ---- cua go, may lanh, chan tuong, xa treo den, den chao, den ray
    L=bien(cua_go(.88,2.56,tay=-1),khung_he('-x',(1.,3.56,0)))+bien(may_lanh(1.10,.33),khung_he('-y',(-2.80,4.72,2.74)))
    L+=[hop(.985,1.0,2.0+1.09,3.12,0,.09,'chan-tuong',r=.003,chia=.7,bo='+x'),hop(.985,1.0,4.0,4.72,0,.09,'chan-tuong',r=.003,chia=.7,bo='+x'),hop(.985,1.0,-.55,3.09,0,.09,'chan-tuong',r=.003,chia=.7,bo='+x'),hop(-.13,1.0,4.705,4.72,0,.09,'chan-tuong',r=.003,chia=.7,bo='+y'),hop(-8.92,-4.05,-1.45,-1.435,0,.09,'chan-tuong',r=.003,chia=.7,bo='-y')]
    for x in(-3.5,-1.1): L.append(hop(x-.04,x+.04,-1.45,4.72,3.12,3.2,'thep-den',r=.004,chia=1.))
    for y in(3.92,2.93,1.97,1.04,.08): L+=D(den_chao(2.72,.178,3.12,co=1.55),-3.5,y)
    L+=D(den_ray(2.35,3,cui=48),-1.50,4.02,3.12,0)+D(den_ray(1.85,4,cui=42),-1.1,1.95,3.12,-90)+D(den_ray(2.35,3,cui=48),-1.30,.02,3.12,180); C.them('quan-den-cua',L,ch='B')
# =================================================== VAN PHONG
def chu_noi(chu,cao,day,m,font='/usr/share/fonts/opentype/inter/Inter-Black.otf',nen=.75,vat=.004,res=3,gian=.96,tu=1.):
    """Chu noi 3D tu phong chu; he (a ngang, b dung, c nho ra), goc giua mep duoi."""
    import bpy; f=bpy.data.fonts.load(font); c=bpy.data.curves.new('chu','FONT'); c.font=f; c.body=chu; c.size=1; c.extrude=.5; c.bevel_depth=0; c.resolution_u=res; c.space_character=gian; c.space_word=tu; o=bpy.data.objects.new('chu',c); bpy.context.scene.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.calc_loop_triangles(); V=np.array([v.co for v in me.vertices]); T=np.array([t.vertices for t in me.loop_triangles]); bpy.data.objects.remove(o)
    lo,hi=V[:,:2].min(0),V[:,:2].max(0); s=cao/(hi[1]-lo[1]); X=np.stack([(V[:,0]-(lo[0]+hi[0])/2)*s*nen,(V[:,1]-lo[1])*s,(V[:,2]+.5)*day],1); A,B,Cc=X[T[:,0]],X[T[:,1]],X[T[:,2]]; g=np.cross(B-A,Cc-A); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-12); tr=g[:,2]>.5; sn=np.abs(g[:,2])<.5; W=[];N=[]
    for k in np.where(tr|sn)[0]: W+=[A[k],B[k],Cc[k]];N+=[g[k]]*3
    W=np.array(W);N=np.array(N); ky=np.round(np.concatenate([W*1e5,N*50],1)).astype(np.int64); _,i,j=np.unique(ky,axis=0,return_index=True,return_inverse=True); return Phan(W[i],N[i],None,j.ravel().reshape(-1,3),m),float((hi[0]-lo[0])*s*nen)
YB,ZB=4.48,.945      # goc duoi trai cua bien hop tren tuong X=9
def bien_hop(C):
    """Bien hop den TRIEU HY MEDIA tren tuong gach X=9; ngan go hat sang nhu anh."""
    W,H=2.33,1.17; M=khung_he('-x',(9.,YB,ZB)); g='go-bien'; d=.135; L=[]; X=lambda s:s*W; Z=lambda t:(1-t)*H   # khung_he(-x): a = -Y, goc a=0 tai Y=4.35
    k=dict(r=.004,chia=.5,uv=.9); f=.062
    L+=[hop(0,W,H-f,H,0,d+.02,g,go=0,**k),hop(0,W,0,f,0,d+.02,g,go=0,**k),hop(0,f,f,H-f,0,d+.02,g,go=1,**k),hop(W-f,W,f,H-f,0,d+.02,g,go=1,**k)]
    e=.016; L+=[hop(f,W-f,H-f-e,H-f,0,d+.008,g,go=0,**k),hop(f,W-f,f,f+e,0,d+.008,g,go=0,**k),hop(f,f+e,f+e,H-f-e,0,d+.008,g,go=1,**k),hop(W-f-e,W-f,f+e,H-f-e,0,d+.008,g,go=1,**k)]      # go lui trong khung
    b=.021
    def ngang(s0,s1,t): L.append(hop(X(s0),X(s1),Z(t)-b,Z(t)+b,.004,d,g,go=0,**k))
    def dung(s,t0,t1): L.append(hop(X(s)-b,X(s)+b,Z(t1),Z(t0),.004,d-.002,g,go=1,**k))      # lui 2 mm de khong trung mat voi thanh ngang
    ngang(.03,.795,.250); ngang(.20,.785,.812); ngang(.03,.215,.785); dung(.443,.05,.25); dung(.800,.05,.46); dung(.787,.46,.95); ngang(.787,.97,.462); dung(.51,.812,.95)
    # tam khung phim co nut phat va o rang cua
    a0,a1,z0,z1=X(.032)+.03,X(.218)-.03,Z(.785)+.03,Z(.250)-.03; w_=a1-a0; cz=(z0+z1)/2; dd=.10; hh=z1-z0
    def o_(x0,x1,y0,y1): L.append(hop(x0,x1,y0,y1,dd-.022,dd,g,r=.003,chia=.5,uv=.9,go=1))
    rz=.055; k1=[a0,a0+w_*.17,a0+w_*.30,a0+w_*.435,a0+w_*.565,a0+w_*.70,a0+w_*.83,a1]
    for y0,y1 in((z1-.045-rz,z1-.045),(z0+.045,z0+.045+rz)): [o_(k1[i],k1[i+1],y0,y1) for i in(0,2,4,6)]
    o_(a0,a1,z1-.045,z1); o_(a0,a1,z0,z0+.045); yt,yd=z1-.045-rz,z0+.045+rz; o_(a0,a1,yt-.021,yt); o_(a0,a1,yd,yd+.021); o_(a0,a0+.045,yd+.021,yt-.021)
    # khe loe ben phai cua so, chay xuyen cot ngan sang o chu: hinh ong chieu trong logo
    hn=.060; xl,xr=a1-.03,X(.218)+b; o_(xl,a1,yd+.021,cz-hn); o_(xl,a1,cz+hn,yt-.021); L+=[hop(X(.218)-b,xr,Z(.95),cz-hn,.004,d-.002,g,go=1,**k),hop(X(.218)-b,xr,cz+hn,Z(.25),.004,d-.002,g,go=1,**k)]
    for q in(1,-1): L.append(dun(np.array([(xl,cz+q*(hn+.004)),(xr,cz+q*.0125),(xr,cz+q*(hn+.004))]),.030,dd+.006,g,vat=.002,uv=.9))
    L.append(dun(np.array([(a0+.103,cz-.101),(xl-.014,cz),(a0+.103,cz+.101)]),dd-.03,dd,g,vat=.003,uv=.9))
    # tam may quay o duoi phai
    a0,a1,z0,z1=X(.787)+b+.012,W-f-.012,f+.012,Z(.462)-b-.012; e=.022; L+=[hop(a0,a1,z1-e,z1,.05,.085,g,go=0,**k),hop(a0,a1,z0,z0+e,.05,.085,g,go=0,**k),hop(a0,a0+e,z0+e,z1-e,.05,.085,g,go=1,**k),hop(a1-e,a1,z0+e,z1-e,.05,.085,g,go=1,**k)]
    L.append(tam_anh([(a0+e*.6,z0+e*.6,.062),(a1-e*.6,z0+e*.6,.062),(a1-e*.6,z1-e*.6,.062),(a0+e*.6,z1-e*.6,.062)],b_uv('mayquay'),'bien-quay',nu=2,nv=3))
    t,rong=chu_noi('TRIEU HY',.269,.013,'chu-nau',nen=.70,gian=1.09,tu=1.15); L.append(t.bien(dich((X(.235)+X(.783))/2-.012,Z(.60),.034)@np.diag([1.19/rong,1,1,1.]))); C.them('bien-hop',bien(L,M),ch='B')
    q=mieng_atlas((9.-.006,YB-f*.5,ZB+f*.5),(0,-1,0),(0,0,1),W-f,H-f,b_uv('giua'),'nen-bien'); V=q
    # nen vua phang o hau: lay o giua khong chu cho phan ngoai, dong MEDIA nam trong o giua
    u0,v0,u1,v1=b_uv('giua'); cu=[(f*.5,W-f*.5,f*.5,H-f*.5)]; q=tam((9.-.006,YB-f*.5,ZB+f*.5),(0,-1,0),(0,0,1),W-f,H-f,'vua-vang',1.3); C.them('bien-nen',[q,mieng_atlas((9.-.010,YB-X(.235),ZB+Z(.795)),(0,-1,0),(0,0,1),X(.783)-X(.235),Z(.27)-Z(.795),(u0,v0,u1,v1),'nen-bien',do=2.4)],'mat',ch='B')
DEN_HL=(.51,1.37,2.23,3.10,3.96,4.83,5.70,6.56)      # den am tran hanh lang, theo cho den trong anh
def ban_hop_vp():
    P=bo_goc_tg([(7.20,5.42),(5.93,5.42),(5.75,2.80),(7.38,2.80)],.10,4); L=[bo_mat(dun(P,.712,.75,'go-oc-cho',vat=.006,uv=1.15,go=1))]
    for y in(5.12,3.10):                                   # hai khung thep hinh thang, long khung bung van go
        for s in(-1,1): L.append(thanh_vuong((6.565+s*.315,y,.712),(6.565+s*.42,y,0),.085,.045,'thep-den',r=.003,len_=(1,0,0),chia=.4))
        L+=[hop(6.565-.33,6.565+.33,y-.03,y+.03,.690,.712,'thep-den',r=.002,chia=.6),hop(6.565-.45,6.565+.45,y-.03,y+.03,0,.022,'thep-den',r=.002,chia=.6),dun([(-.39,.02),(.39,.02),(.29,.692),(-.29,.692)],-.014,.014,'go-dam',vat=.002,uv=1.1,go=0).bien(dich(6.565,y,0)@quay('x',90))]
    L+=[hop(6.565-.10,6.565+.10,3.13,5.09,.60,.69,'thep-den',r=.003,chia=.6)]; return L
def tripod_may():
    """Chan may va may quay phim nho: goc phim o cuoi phong."""
    L=[]
    for k in range(3): a=math.radians(90+120*k); c,s=math.cos(a),math.sin(a); L+=[ong([(c*.04,s*.04,1.18),(c*.255,s*.255,.60)],[.016,.014],'thep-den',n=5,nap=False),ong([(c*.25,s*.25,.62),(c*.44,s*.44,0)],[.010,.008],'xam-dam',n=5),ong([(c*.24,s*.24,.62),(0,0,.52)],.005,'xam-dam',n=3,nap=False)]
    L+=[ong([(0,0,.50),(0,0,1.16)],.018,'thep-den',n=6),xoay([(.055,1.16),(.055,1.20),(.03,1.215),(.03,1.27)],9,'thep-den',goc=95),hop(-.055,.055,-.13,.12,1.27,1.41,'nhua-den',r=.008),hop(-.04,.04,-.20,-.13,1.29,1.38,'nhua-den',r=.006,bo='+y'),xoay([(.040,0),(.038,.12),(.046,.125),(.046,.165),(.038,.165),(.034,.150),(0,.150)],11,'nhua-den',goc=60).bien(dich(0,.12,1.345)@quay('x',-90)),hop(.056,.062,-.10,.05,1.40,1.50,'nhua-den',r=.002),ong([(0,.08,1.41),(0,.05,1.47),(0,-.07,1.47),(0,-.09,1.41)],.009,'nhua-den',n=4,nap=False),ong([(0,-.02,1.25),(.10,-.34,1.12)],.007,'thep-den',n=4)]; return L
def van_phong(C):
    # tham
    q=tz(.012,4.95,8.37,2.20,5.48,1,'tham-nau',1.25); a=[(4.47+1.04*math.cos(t),1.60+1.04*math.sin(t)) for t in np.linspace(0,2*math.pi,36,endpoint=False)]; r=tam_dagiac((0,0,.020),(1,0,0),(0,1,0),a,'tham-be',1.1); C.them('vp-tham',[q,r],'mat',ch='B')      # tham tron gac len goc tham ban
    L=[hop(4.95,8.37,2.2,2.215,0,.013,'tham-vien2',r=.004,chia=.8),hop(4.95,8.37,5.465,5.48,0,.013,'tham-vien2',r=.004,chia=.8),hop(4.95,4.965,2.2,5.48,0,.013,'tham-vien2',r=.004,chia=.8),hop(8.355,8.37,2.2,5.48,0,.013,'tham-vien2',r=.004,chia=.8),ong([(*p,.0105) for p in a],.0098,'tham-vien2',n=6,kin=True)]
    P=thut(bo_goc_tg([(7.20,5.42),(5.93,5.42),(5.75,2.80),(7.38,2.80)],.10,4),.006); C.them('vp-mat-ban',[tam_dagiac((0,0,.75),(1,0,0),(0,1,0),P,'go-oc-cho',1.15)],'mat',ch='B'); L+=ban_hop_vp(); L+=[hop(6.463,6.683,4.685,4.875,.749,.7535,'nhua-den',r=.0015,chia=.4,bo='-z'),tam_anh([(6.663,4.835,.7540),(6.483,4.835,.7540),(6.483,4.725,.7540),(6.663,4.725,.7540)],b_uv('odien'),'bien')]; C.them('vp-ban',L,ch='B')
    L=[]
    for x,y,g,m in((7.49,4.88,82,'vai-xanh'),(6.62,5.52,165,'vai-gach'),(5.72,4.86,-83,'vai-reu2'),(5.62,3.86,-90,'vai-ghi'),(5.36,1.90,100,'vai-gach'),(6.56,2.60,2,'vai-gach')): L+=D(ghe_bau(m,cao=.415,tay=.215),x,y,.012,g)
    C.them('vp-ghe',L,ch='B')
    L=D(sofa_cong('vai-o-liu-sang'),4.78,.905)
    # ban tra tron, ban phu
    L+=D([mat_tron(.38,.395,.42,'go-dam',n=24,uv=.8)]+[ong([(.30*math.cos(a),.30*math.sin(a),.395),(.33*math.cos(a),.33*math.sin(a),0)],.009,'thep-den',n=5) for a in(.5,2.6,4.7)]+[ong([(.31*math.cos(t),.31*math.sin(t),.10) for t in np.linspace(0,2*math.pi,18,endpoint=False)],.006,'thep-den',n=4,kin=True)],4.31,1.70)
    L+=D([mat_tron(.21,.50,.52,'thep-den',n=18),xoay([(0,0),(.15,0),(.15,.012),(.02,.02),(.015,.50)],14,'thep-den',vat=.002)],5.60,-.12); C.them('vp-sofa',L,ch='B')
    L=D(cay_agave(.052,.09,'chau-xam',n=14,dai=.15,seed=11),4.25,1.58,.42)+D(cay_agave(.055,.09,'chau-toi',n=14,dai=.16,seed=12),5.60,-.12,.52)
    L+=D(chau(.125,.12,'chau-toi',r2=.075,n=18)+la_xoe(34,.20,.054,'chuoi','la-cay',z=.09,r0=.03,nghieng=(5,88),seed=8,cong=.20),6.50,4.26,.75)
    L+=D([xoay([(0,0),(.105,0),(.11,.012),(.105,.014),(.098,.008),(0,.008)],20,'thep-den',vat=.001)]+D([xoay([(0,0),(.029,0),(.031,.085),(.013,.112),(.013,.155),(0,.155)],12,'dong'),ong([(-.040,0,.012),(0,0,.225),(.040,0,.012)],.0028,'thep-den',n=4)],.03,.02,.008)+D(coc_su('inox',.030,.07,False),-.04,-.02,.008),6.27,4.36,.75)+D(nen_coc(),6.80,3.40,.75); C.them('vp-do-ban',L,ch='B')
    C.them('vp-cay',ne_tuong(D(cay_la_lon(1.95,.40,(.20,.52,'chau-toi'),seed=4,than=5,n=80,dai=.50,rong=.125,z0=.68),8.52,1.52),x1=9.)+D(chum(.185,.56,'chau-toi')+[ong([(0,0,.50),(.01,0,.66),(0,.01,.78)],.012,'vo-cay-nho',n=5,nap=False)]+la_xoe(24,.50,.118,'chuoi','la-cay',z=.76,r0=.012,nghieng=(12,106),seed=9,cong=.24),3.66,2.22),ch='B',loai='la')
    bien_hop(C)
    # tranh treo, bang trang, may lanh, tu thap, goc may quay
    L=[]; x0,x1,z0,z1=3.84,4.83,1.15,2.33; M=khung_he('+y',(0,-.5,0)); f=lambda a:-a
    L+=bien([hop(-x1,-x0,z0,z0+.022,0,.032,'thep-den',r=.003,chia=.7),hop(-x1,-x0,z1-.022,z1,0,.032,'thep-den',r=.003,chia=.7),hop(-x1,-x1+.022,z0+.022,z1-.022,0,.032,'thep-den',r=.003,chia=.7),hop(-x0-.022,-x0,z0+.022,z1-.022,0,.032,'thep-den',r=.003,chia=.7),tam_anh([(-x1+.02,z0+.02,.014),(-x0-.02,z0+.02,.014),(-x0-.02,z1-.02,.014),(-x1+.02,z1-.02,.014)],b_uv('tranh'),'bien',nu=3,nv=3)],M)
    M=khung_he('-y',(0,7.3,0)); L+=bien([tam_anh([(4.45,.98,.026),(6.65,.98,.026),(6.65,2.08,.026),(4.45,2.08,.026)],b_uv('bang'),'bien',nu=5,nv=3),hop(4.42,6.68,.95,.98,0,.034,'nhom',r=.003,chia=.8),hop(4.42,6.68,2.08,2.11,0,.034,'nhom',r=.003,chia=.8),hop(4.42,4.45,.98,2.08,0,.034,'nhom',r=.003,chia=.8),hop(6.65,6.68,.98,2.08,0,.034,'nhom',r=.003,chia=.8),hop(5.1,6.0,.935,.95,0,.085,'nhom',r=.003,chia=.8)],M)+bien(may_lanh(1.0,.31),khung_he('-y',(7.75,7.3,2.70)))
    L+=[hop(3.72,5.32,6.88,7.27,.10,.70,'go-dam',r=.005,go=0,uv=1.1,chia=.55)]+[hop(3.74+i*.525,4.235+i*.525,6.868,6.88,.13,.67,'go-oc-cho',r=.004,go=2,uv=1.1,chia=.55) for i in range(3)]+[hop(x-.02,x+.02,y-.02,y+.02,0,.10,'thep-den',r=.002) for x in(3.80,5.24) for y in(6.93,7.22)]
    L+=D(sach('sach1'),4.0,7.06,.70,8)+D(sach('sach2'),4.02,7.07,.722,-6)+D(chau(.085,.14,'chau-trang')+la_xoe(16,.26,.11,'canh2','la-cay',z=.11,r0=.02,nghieng=(5,70),seed=21),5.05,7.06,.70)+D(nho(den_ban(),1.25),4.55,7.08,.70)+D(tripod_may(),8.15,6.45,0,150); C.them('vp-tuong',L,ch='B')
    # xa den treo den, den chao, den may, den hanh lang
    L=[hop(6.14,6.22,-.5,7.3,3.12,3.2,'thep-den',r=.004,chia=1.),hop(3.4,9.,1.07,1.15,3.125,3.2,'thep-den',r=.004,chia=1.),hop(1.83,1.89,-.42,7.3,2.546,2.588,'thep-den',r=.003,chia=1.)]
    for y in(5.14,4.31,3.49): L+=D(den_chao(2.25,.157,3.12,co=1.62),6.18,y)
    for y in DEN_HL: L+=D(den_lon(r=.05,h=.030),1.86,y,2.548)
    L+=D(den_long_may(2.13,3.125,1.5),4.23,1.11); C.them('vp-den',L,ch='B')
    # hanh lang: cua go, chan tuong, cong tac, cay
    k=dict(r=.003,uv=1.1); L=bien([hop(-.17,-.14,0,2.04,0,.022,'go-cua',go=1,chia=.6,**k),hop(.14,.17,0,2.04,0,.022,'go-cua',go=1,chia=.6,**k),hop(-.14,.14,2.01,2.04,0,.022,'go-cua',go=0,chia=.6,**k),hop(-.144,.144,-.006,2.014,0,.012,'go-cua',go=1,chia=.5,**k),thanh((.095,.96,.040),(.095,1.16,.040),.006,'inox',n=6)]+[ong([(.095,z,.010),(.095,z,.040)],.005,'inox',n=5,nap=False) for z in(.98,1.14)],khung_he('+y',(1.525,-.5,0)))      # tu ky thuat canh go hep o goc hoc
    L+=[hop(1.25,1.263,-.5,1.74,0,.09,'nhua-trang',r=.003,chia=.8,bo='-x'),hop(2.21,2.50,-.5,-.487,0,.09,'nhua-trang',r=.003,chia=.8,bo='-y'),hop(1.25,1.258,.06,.14,.85,.95,'nhua-trang',r=.002,bo='-x')]
    a,b,c,d,z1=BP; L+=[hop(a-.025,a,c-.01,d+.01,0,z1+.015,'nhua-trang',r=.003,chia=.7,bo='-z'),hop(a,b+.008,c-.01,d+.01,z1,z1+.015,'nhua-trang',r=.003,chia=.7,bo='-x'),hop(b,b+.008,c-.01,d+.01,0,z1,'nhua-trang',r=.002,chia=.7,bo='-z +z')]+[hop(x-.003,x+.003,d,d+.0025,0,z1,'xam-nhat',r=.0005,chia=1.2,bo='-y -z +z') for x in(2.92,3.14)]
    L+=[hop(1.35,1.368,2.55,3.75,1.05,1.95,'khung-tranh',r=.004,bo='-x'),tam_anh([(1.369,2.58,1.08),(1.369,3.72,1.08),(1.369,3.72,1.92),(1.369,2.58,1.92)],b_uv('poster')[:1]+(b_uv('poster')[1]+.17,)+b_uv('poster')[2:],'bien',nu=3,nv=2)]
    L+=D(cay_bui(1.55,.34,(.17,.42,'chau-xam'),seed=14,than=3,n=30,o='canh1',tam_=.36,z0=.75),1.74,6.80); C.them('hanh-lang',L,ch='B',loai='la')
# =================================================== TANG TREN (z tinh tu san 3,3)
def cau_thang():
    """Cau thang thep den hai ve: ve mot doc tuong gach len chieu nghi, ve hai chay ve phia vach kinh."""
    L=[]; X0,bx,h=5.30,.277,.159; Ya,Yb=6.10,7.30; xl=X0+7*bx; zl=8*h; T='thep-thang'; k=dict(r=.004,chia=.62)
    for i in range(7): x=X0+i*bx; z=h*(i+1); L+=[hop(x+.012,x+.030,Ya+.03,Yb,z-h,z-.03,T,bo='+z -z +y -y',**k),hop(x-.012,x+bx+.02,Ya+.03,Yb,z-.030,z,'bac-thang',r=.005,chia=.62,uv=1.)]
    L+=[hop(xl+.012,xl+.03,Ya+.03,Yb,zl-h,zl-.03,T,bo='+z -z +y -y',**k),hop(xl-.012,9.,Ya-.02,Yb,zl-.035,zl,'bac-thang',r=.005,chia=.62,uv=1.),hop(xl,9.,Ya-.02,Ya+.05,zl-.22,zl-.035,T,**k)]
    L.append(thanh_vuong((X0+.02,Ya,.095),(xl+.03,Ya,zl-.015),.045,.20,T,r=.004,chia=.6)); L.append(hop(X0-.03,X0+.01,Ya-.02,Ya+.02,0,1.10,T,r=.004,chia=.6))
    by=.2375; Yc=6.06; X2=7.24; X3=8.985; m=13; ze=zl+m*h
    lui=.178; L.append(hop(X2+.05,X3,Yc-lui,Ya-.02,zl-.035,zl,'bac-thang',r=.005,chia=.62,uv=1.))      # mui bac lui vao: dam mat truoc che kin dau bac nhu trong anh; dau kia ap sat tuong nen sang tu gieng thang khong lot xuong tuong thap
    day_=lambda a,b,z:hop(X2+.05,X3,a,b,z-.0314,z-.0304,T,r=.0004,chia=.62,bo='+z +x -x +y -y')      # mat day bac boc thep den
    L.append(day_(Yc-lui,Ya-.02,zl-.005))
    for j in range(m-1): y=Yc-lui-j*by; z=zl+h*(j+1); L+=[hop(X2+.05,X3,y-.030,y-.012,z-h-.02,z-.03,T,bo='+z -z +x -x',**k),hop(X2+.05,X3,y-by-.02,y+.012,z-.030,z,'bac-thang',r=.005,chia=.62,uv=1.,bo='-z +x'),day_(y-by-.02,y+.012,z)]
    y1=Yc-lui-(m-1)*by; L.append(hop(X2+.0,X3,y1-.30,y1+.01,ze-.035,ze,'bac-thang',r=.005,chia=.62,uv=1.)); L.append(hop(X2+.05,X3,y1-.03,y1-.012,ze-h-.02,ze-.035,T,bo='+z',**k)); L.append(day_(y1-.30,y1+.01,ze-.005))
    dy=(ze-zl)/(m*by); a=lambda y:zl+(Yc-y)*h/by       # cao do mui bac theo y
    for x in(X2+.025,X3-.0225): L.append(thanh_vuong((x,Yc+.02,a(Yc+.02)-.069),(x,y1-.28,a(y1-.28)-.069),.045,.20,T,r=.004,chia=.6))
    # tay vin va song
    tv=lambda P:[thanh_vuong(P[i],P[i+1],.045,.028,T,r=.004,chia=.8) for i in range(len(P)-1)]
    ax=lambda x:h*(1+(x-X0)/bx)      # mui bac ve mot
    L+=tv([(X0-.02,Ya,1.10),(xl+.03,Ya,ax(xl)+.93-.03)])+tv([(X2+.025,Yc,a(Yc)+.91),(X2+.025,y1-.10,a(y1-.10)+.91)]); L.append(hop(xl+.010,xl+.042,Ya-.016,Ya+.016,zl-.2,ax(xl)+.93,T,r=.003,chia=.6))
    for x in np.arange(X0+.09,xl-.02,.111): L.append(thanh((x,Ya,ax(x)-.02),(x,Ya,1.10+(x-X0+.04)*(ax(xl)+.90-1.10)/(xl+.03-X0+.04)-.01),.0065,T,n=4,chia=1.2,nap=False))
    for y in np.arange(Yc-.10,y1-.09,-.118): L.append(thanh((X2+.025,y,a(y)-.02),(X2+.025,y,a(y)+.90),.0065,T,n=4,chia=1.2,nap=False))
    return L
def tang_tren(C):
    R='tang-tren'; Z=T3; up=lambda L:bien(L,dich(0,0,Z)); th=lambda t,L,**k:C.them(t,up(L),roi=R,ch='C',**k)
    a=[(7.55+.86*math.cos(t),5.60+.90*math.sin(t)) for t in np.linspace(0,2*math.pi,36,endpoint=False)]; r=tam_dagiac((0,0,Z+.010),(1,0,0),(0,1,0),a,'tham-day',.9); r2=tz(Z+.010,4.35,7.45,.25,2.05,1,'tham-ghi',1.2); C.them('tren-tham',[r,r2],'mat',roi=R,ch='C')
    th('tren-cau-thang',cau_thang()+[ong([(*p,.005) for p in a],.006,'tham-day',n=5,kin=True)])
    # ban go giua, ghe may, ghe boc
    L=[bo_mat(hop(a,b,3.79,4.65,.700,.742,'go-nau-sang',r=.004,go=0,uv=1.15,chia=.62)) for a,b in((4.58,5.195),(5.199,5.82))]; C.them('tren-mat-ban',[mat_ban(Z+.742,4.58,5.195,3.79,4.65,'go-nau-sang',1.15),mat_ban(Z+.742,5.199,5.82,3.79,4.65,'go-nau-sang',1.15),mat_ban(Z+1.05,3.0,5.72,2.742,3.19,'go-nau-sang',1.15,e=.005)],'mat',roi=R,ch='C')
    for x in(4.775,5.625):
        for y in(3.92,4.575): L.append(hop(x-.032,x+.032,y-.032,y+.032,0,.70,'go-nau-sang',r=.004,go=2,uv=1.1,chia=.4))
    L+=[hop(4.807,5.593,y-.012,y+.012,.625,.70,'go-nau-sang',r=.003,go=0,uv=1.1,chia=.62,bo='+z') for y in(3.92,4.575)]+[hop(x-.012,x+.012,3.952,4.543,.625,.70,'go-nau-sang',r=.003,go=1,uv=1.1,chia=.62,bo='+z') for x in(4.765,5.635)]
    L+=D(nho(may_tinh(110),.88),4.93,4.455,.742,58)+D(nho(dia_coc('su-xanh'),.80),4.80,4.285,.742,190)+D([hop_tron(.075,.24,.045,.008,'nhua-den',chia=.4)],5.26,4.205,.765,-86)
    G=ghe_may('go-nau','vai-o-liu-nau'); 
    for x,y,g,s in((4.735,4.255,-90,1.),(5.07,4.77,203,1.),(5.53,4.76,166,1.),(6.10,4.24,91,1.1)): L+=D(nho(G,s),x,y,0,g)
    for x,y,g in((5.05,3.70,11),(5.63,3.69,5)): L+=D(ghe_bau('vai-nau',w=.238,cao=.345,tay=.19,chan='sao5'),x,y,0,g)
    th('tren-ban-ghe',L)
    # quay sat vach kinh, ghe cao
    L=[bo_mat(hop(3.0,5.72,2.742,3.19,1.005,1.05,'go-nau-sang',r=.005,go=0,uv=1.15,chia=.62)),hop(3.0,5.72,2.72,2.742,1.05,1.20,'da-bac',r=.004,uv=1.,chia=.6),hop(3.02,5.70,2.76,2.79,.90,1.005,'thep-den',r=.003,chia=.8)]
    for x in(3.10,4.35,5.60): L+=[hop(x-.018,x+.018,2.76,2.796,0,.965,'thep-den',r=.003,chia=.6,bo='-z +z'),hop(x-.018,x+.018,2.76,3.12,.965,1.005,'thep-den',r=.003,chia=.6,bo='+z')]
    for x,y,g in((5.92,2.88,184),(5.50,2.88,176),(4.85,2.88,182)): L+=D(nho(ghe_dau(),.86),x,y,0,g)
    L+=D(den_ban(),5.35,2.83,1.05)+D(nho(may_tinh(112),.70),4.885,3.045,1.05,-4)+D(nho(dia_coc('su-kem'),.84),4.705,2.95,1.05,150)+[hop(4.925,5.025,2.742,2.750,1.063,1.123,'nhua-den',r=.002)]; th('tren-quay',L)
    # goc doc sach
    L=D(nho(ghe_banh('vai-reu3'),.88),7.84,6.09,0,134)+D(nho(ghe_banh('vai-reu3'),.88),8.0,4.78,0,62)+D([mat_tron(.25,.400,.425,'go-nau',n=20,uv=.8)]+[ong([(.16*math.cos(q),.16*math.sin(q),.40),(.205*math.cos(q),.205*math.sin(q),0)],[.013,.009],'go-nau',n=6) for q in(.8,2.37,3.94,5.5)],7.50,5.33)+D(den_dung(1.13),8.40,5.89,0,-90)+D(sach('sach2',.15,.21,.02),7.44,5.23,.425,30)
    M=khung_he('-x',(9.,0,0)); L+=bien([hop(-4.59,-3.93,.88,1.95,0,.028,'thep-den',r=.004,chia=.6),tam_anh([(-4.578,.892,.0285),(-3.942,.892,.0285),(-3.942,1.938,.0285),(-4.578,1.938,.0285)],b_uv('poster'),'bien',nu=2,nv=3)],M)+bien(may_lanh(1.19,.32),khung_he('-x',(9.,.73,2.58))); th('tren-goc-doc',L)
    L=D(chau(.212,.364,'chau-toi',n=18,dat_=False),8.52,3.36)+D(cay_la_lon(2.08,.42,(.20,.36,'chau-toi'),seed=6,than=6,n=150,dai=.34,rong=.088,z0=.84,xuoi=(18,100),cong=0.),8.52,3.36)+ne_tuong(D(cay_bui(1.42,.32,(.165,.33,'chau-dong2'),seed=9,than=4,n=36,o='canh1',tam_=.36,z0=.62),5.82,6.98,.318),y1=7.3,d=.12)
    L+=D(cay_agave(.055,.10,'chau-toi',n=16,dai=.17,seed=31),7.56,5.40,.425)+D(cay_agave(.075,.13,'chau-dong',n=18,dai=.18,seed=32),5.42,4.29,.742)+D(cay_agave(.074,.135,'chau-toi',n=26,dai=.165,seed=33),5.57,2.86,1.05)+ne_tuong(D(cay_bui(1.7,.36,(.18,.42,'chau-xam'),seed=17,than=4,n=38,o='canh1',tam_=.38,z0=.80),1.62,6.75),x0=1.2,y1=7.3); th('tren-cay',L,loai='la')
    # phong dung phim sau vach kinh: ban dai, hai man hinh, ke thap
    L=[hop(4.55,7.25,.12,.80,.705,.74,'go-soi',r=.004,go=0,uv=1.15,chia=.4)]+[hop(x-.02,x+.02,y-.02,y+.02,0,.705,'thep-den',r=.003,chia=.5) for x in(4.64,7.16) for y in(.18,.74)]+[hop(4.64,7.16,.17,.19,.62,.705,'thep-den',r=.003,chia=.9)]
    for x in(5.22,6.52): L+=D([hop(-.31,.31,-.018,.012,.12,.48,'nhua-den',r=.004,chia=.5),tam_anh([(.30,.0125,.13),(-.30,.0125,.13),(-.30,.0125,.47),(.30,.0125,.47)],b_uv('vd'),'man-hinh-dung',nu=3,nv=2),xoay([(0,0),(.10,0),(.10,.008),(.016,.014),(.014,.30)],12,'nhom').bien(dich(0,-.04,0)),hop(-.20,.20,.20,.32,0,.014,'nhua-xam',r=.004,chia=.5)],x,.36,.74); L+=D(ghe_xoay('luoi-xam','nhua-den','vai-xam'),x+.05,1.22,0,176)
    L+=[hop(8.58,8.98,.25,2.35,.08,.62,'go-nau-sang',r=.005,go=1,uv=1.1,chia=.55)]+[hop(8.568,8.58,.27+i*.69,.93+i*.69,.10,.60,'go-soi',r=.003,go=2,uv=1.1,chia=.55) for i in range(3)]+[hop(x-.02,x+.02,y-.02,y+.02,0,.08,'thep-den',r=.002) for x in(8.64,8.92) for y in(.32,2.28)]+D(sach('sach1',.17,.23,.03),8.78,1.9,.62,85)+D(sach('sach2',.17,.23,.025),8.78,1.9,.65,96)+D(chau(.08,.13,'chau-trang')+la_xoe(14,.24,.10,'canh2','la-cay',z=.10,r0=.02,nghieng=(5,70),seed=23),8.78,.55,.62); th('tren-phong-dung',L,loai='la')
    # xa den, den ong
    L=[hop(5.78,5.90,YK,7.3,2.75,3.10,'thep-den',r=.004,chia=1.)]
    for x,y in((5.84,5.43),(5.84,4.71)): L+=D(den_lon(r=.045,h=.14),x,y,2.75)
    for x,y in((7.62,2.80),(4.6,2.80)): L+=D(den_lon(r=.04,h=.13),x,y,2.86)
    for x,y in((6.04,2.52),(7.45,2.52),(4.5,2.52)): L+=D(den_lon(r=.04,h=.12),x,y,2.86)
    th('tren-den',L)
    # ke go tren tuong gach phia sau
    L=[hop(1.55,3.35,7.03,7.29,z,z+.034,'go-nau-sang',r=.003,go=0,uv=1.1,chia=.6) for z in(1.10,1.55)]+[hop(x-.012,x+.012,7.05,7.29,z-.14,z,'thep-den',r=.002,chia=.6) for x in(1.75,3.15) for z in(1.10,1.55)]
    for i,(x,z,t) in enumerate(((1.72,1.134,'sach1'),(2.72,1.134,'sach2'),(2.05,1.584,'sach2'))): L+=D(sach(t,.15,.21,.03),x,7.16,z,90)+D(sach('sach1' if t=='sach2' else 'sach2',.15,.21,.025),x,7.16,z+.03,84)
    L+=[hop(2.10+i*.034,2.13+i*.034,7.08,7.24,1.134,1.134+.20+.02*((i*7)%3),['vai-dem','vai-gach','giay','vai-reu2','son-cam'][i%5],r=.002,chia=.5) for i in range(9)]+D(cay_agave(.06,.11,'chau-xam',n=14,dai=.17,seed=41),3.12,7.15,1.134)+D(cay_agave(.06,.11,'chau-dong',n=14,dai=.17,seed=42),2.80,7.15,1.584)
    L+=[hop(1.45,3.40,6.86,7.28,.08,.72,'go-nau-sang',r=.005,go=0,uv=1.1,chia=.6)]+[hop(1.47+i*.645,2.09+i*.645,6.848,6.86,.10,.70,'go-soi',r=.003,go=2,uv=1.1,chia=.6) for i in range(3)]; th('tren-ke',L,loai='la')
