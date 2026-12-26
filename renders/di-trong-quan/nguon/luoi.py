"""Bo dung cu dung luoi bang numpy. Moi ham tra ve Phan (dinh, phap tuyen, uv, tam giac, vat lieu).
Quy uoc: met, X phai, Y vao trong, Z len. Mep vat dung phap tuyen cua hai mat lon ke ben, nen vat bat sang
ma khong lam loang anh sang qua goc."""
import numpy as np, math
CHIA=0.25   # canh dai hon muc nay thi chia nho

class Phan:
    """sac: thuoc tinh tuy chon theo dinh (0..1), vd sac rieng cua tung la.
    nhe: ban nhe de xuat khoi: None = tu giam luoi luc xuat, 'y' = xuat y nguyen, hoac (V,T)."""
    def __init__(s,V,N,U,T,m,sac=None,nhe=None):
        s.V=np.asarray(V,float).reshape(-1,3); s.N=np.asarray(N,float).reshape(-1,3)
        s.U=np.asarray(U,float).reshape(-1,2) if U is not None and len(U) else np.zeros((len(s.V),2))
        s.T=np.asarray(T,int).reshape(-1,3); s.m=m; s.nhe=nhe; s.sac=None if sac is None else np.broadcast_to(np.asarray(sac,float),(len(s.V),)).copy()
    def chep(s): return Phan(s.V.copy(),s.N.copy(),s.U.copy(),s.T.copy(),s.m,s.sac,s.nhe)
    def bien(s,M):
        M=np.asarray(M,float); A=M[:3,:3]
        V=s.V@A.T+M[:3,3]; N=s.N@np.linalg.inv(A); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
        T=s.T if np.linalg.det(A)>0 else s.T[:,::-1]
        nh=s.nhe if s.nhe is None or isinstance(s.nhe,str) else (s.nhe[0]@A.T+M[:3,3],s.nhe[1] if np.linalg.det(A)>0 else s.nhe[1][:,::-1])
        return Phan(V,N,s.U.copy(),T.copy(),s.m,s.sac,nh)
    def son(s,m): p=s.chep(); p.m=m; return p

def gop(ds):
    """Gop cac Phan cung vat lieu thanh mot (giu thu tu vat lieu)."""
    r={}
    for p in phang(ds): r.setdefault(p.m,[]).append(p)
    ra=[]
    for m,L in r.items():
        o=np.cumsum([0]+[len(p.V) for p in L])
        ra.append(Phan(np.concatenate([p.V for p in L]),np.concatenate([p.N for p in L]),np.concatenate([p.U for p in L]),
                       np.concatenate([p.T+o[i] for i,p in enumerate(L)]) if L else np.zeros((0,3),int),m,
                       np.concatenate([p.sac if p.sac is not None else np.zeros(len(p.V)) for p in L]) if any(p.sac is not None for p in L) else None))
    return ra
def phang(ds):
    if isinstance(ds,Phan): return [ds]
    ra=[]
    for d in ds: ra+=phang(d)
    return ra
def bien(ds,M): return [p.bien(M) for p in phang(ds)]

def cat_qua(ds,M,truc,muc):
    """Bo phan luoi vuot qua mat phang toa do the gioi (truc >= muc) sau khi dat bang ma tran M: la tho qua tuong.
    Phan con lai giu nguyen tung dinh, nen nhin tu ngoai khong doi mot diem anh nao."""
    M=np.asarray(M,float)
    def cat(V,T,them):
        d=V@M[truc,:3]+M[truc,3]-muc; q=d[T]<0; giu=T[q.all(1)]; Vm=[]; Tm=[]; n=len(V)
        for t in T[q.any(1)&~q.all(1)]:
            g=[]                                   # da giac con lai: (dinh cu) hoac (dinh a, dinh b, ti le)
            for i in range(3):
                a,b=t[i],t[(i+1)%3]
                if d[a]<0: g.append((a,a,0.))
                if (d[a]<0)!=(d[b]<0): g.append((a,b,d[a]/(d[a]-d[b])))
            k=len(Vm); Vm+=g; Tm+=[(n+k,n+k+i,n+k+i+1) for i in range(1,len(g)-1)]
        if not Vm: return V,giu,them
        a,b,h=np.array([g[0] for g in Vm]),np.array([g[1] for g in Vm]),np.array([g[2] for g in Vm]); noi=lambda A: None if A is None else np.concatenate([A,A[a]+(A[b]-A[a])*(h if A.ndim==1 else h[:,None])])
        return noi(V),np.concatenate([giu,np.array(Tm,int).reshape(-1,3)]),[noi(A) for A in them]
    ra=[]
    for p in phang(ds):
        V,T,(N,U,sac)=cat(p.V,p.T,[p.N,p.U,p.sac]); nh=p.nhe if p.nhe is None or isinstance(p.nhe,str) else cat(p.nhe[0],p.nhe[1],[])[:2]
        if len(T): ra.append(Phan(V,N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9),U,T,p.m,sac,nh))
    return ra

# ---------- ma tran
def dich(x=0,y=0,z=0): M=np.eye(4); M[:3,3]=(x,y,z); return M
def quay(truc,do):
    a=math.radians(do); c,s=math.cos(a),math.sin(a); M=np.eye(4)
    if truc=='x': M[1:3,1:3]=[[c,-s],[s,c]]
    elif truc=='y': M[0,0]=c;M[0,2]=s;M[2,0]=-s;M[2,2]=c
    else: M[:2,:2]=[[c,-s],[s,c]]
    return M
def co(x,y=None,z=None):
    y=x if y is None else y; z=x if z is None else z; return np.diag([x,y,z,1.])
def dat(x,y,z=0,goc=0): return dich(x,y,z)@quay('z',goc)
def chuan(v): v=np.asarray(v,float); return v/max(np.linalg.norm(v),1e-12)

def sua_chieu(V,N,T):
    """Lat tam giac cho cung phia voi phap tuyen dinh."""
    if len(T)==0: return T
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; g=np.cross(b-a,c-a); n=N[T].sum(1); l=(g*n).sum(1)<0
    T=T.copy(); T[l]=T[l][:,[0,2,1]]
    dt=np.linalg.norm(g,axis=1)>1e-12
    return T[dt]

def luoi_o(nu,nv,o=0):
    """Tam giac cho luoi (nu+1)x(nv+1) dinh xep theo hang v."""
    i,j=np.meshgrid(np.arange(nu),np.arange(nv)); a=(j*(nu+1)+i).ravel()+o
    b=a+1; c=a+nu+1; d=c+1
    return np.stack([np.stack([a,b,d],1),np.stack([a,d,c],1)],1).reshape(-1,3)

# ---------- rut gon cho ban nhe
def rut(P,sai,kin=False):
    """Douglas-Peucker: chi so cac diem giu lai de duong gay lech duoi `sai`."""
    P=np.asarray(P,float); n=len(P)
    if kin:
        a=int(np.argmax(np.linalg.norm(P-P[0],axis=1))); A=rut(P[:a+1],sai); B=rut(np.concatenate([P[a:],P[:1]]),sai); return list(A[:-1])+[a+i for i in B[:-1]]
    giu={0,n-1}; ds=[(0,n-1)]
    while ds:
        a,b=ds.pop()
        if b-a<2: continue
        d=P[b]-P[a]; L=np.linalg.norm(d); Q=P[a+1:b]-P[a]; e=np.linalg.norm(Q-np.outer(np.clip(Q@d/max(L*L,1e-18),0,1),d),axis=1); k=int(np.argmax(e))
        if e[k]>sai: k+=a+1; giu.add(k); ds+=[(a,k),(k,b)]
    return sorted(giu)
def canh_tron(r,sai,it,nhieu_):
    """So canh da giac thay cho duong tron ban kinh r de lech duoi `sai`."""
    return int(np.clip(math.ceil(math.pi/math.acos(max(-1.,1-min(sai/max(r,1e-6),1.9)))),it,nhieu_))
def _hop_nhe(lo,hi,bo):
    V=np.array([[(lo,hi)[i][0],(lo,hi)[j][1],(lo,hi)[k][2]] for i in(0,1) for j in(0,1) for k in(0,1)]); F={'-x':(0,1,3,2),'+x':(4,6,7,5),'-y':(0,4,5,1),'+y':(2,3,7,6),'-z':(0,2,6,4),'+z':(1,5,7,3)}; T=[]
    for t,(a,b,c,d) in F.items():
        if t not in bo: T+=[(a,b,c),(a,c,d)]
    return V,np.array(T).reshape(-1,3)

# ---------- hop co vat
TEN={'-x':(0,0),'+x':(0,1),'-y':(1,0),'+y':(1,1),'-z':(2,0),'+z':(2,1)}
def hop(x0,x1,y0,y1,z0,z1,m,r=.003,chia=CHIA,uv=1.,bo='',go=None,lech=None):
    """Hop vat canh. uv: so met cho mot lan lap anh. bo: cac mat bo di, vd '-z +y'.
    go: truc doc van go (0,1,2) de xoay uv; lech: do lech uv cho moi mieng khac nhau."""
    lo=np.array([min(x0,x1),min(y0,y1),min(z0,z1)],float); hi=np.array([max(x0,x1),max(y0,y1),max(z0,z1)],float); d=hi-lo
    r=min(r,d.min()*.45); bo=set(bo.split())
    n=[max(1,int(math.ceil((d[k]-2*r)/chia-1e-6))) for k in range(3)]
    if lech is None: lech=(abs(lo.sum()*.37)%1,abs(lo[0]*.71+lo[1]*.13)%1)
    V=[];N=[];U=[];T=[];vien={}; o=0
    def ins(k,h): # do thut cua truc k phia h (0 thap,1 cao)
        t=('-' if h==0 else '+')+'xyz'[k]; return 0. if t in bo else r
    for t,(k,h) in TEN.items():
        if t in bo: continue
        a,b=[q for q in range(3) if q!=k]
        ga=np.linspace(lo[a]+ins(a,0),hi[a]-ins(a,1),n[a]+1); gb=np.linspace(lo[b]+ins(b,0),hi[b]-ins(b,1),n[b]+1)
        A,B=np.meshgrid(ga,gb); P=np.zeros((A.size,3)); P[:,a]=A.ravel(); P[:,b]=B.ravel(); P[:,k]=hi[k] if h else lo[k]
        nn=np.zeros(3); nn[k]=1 if h else -1
        # uv: truc doc van la v
        if go is None or go==k: ua,ub=(a,b) if b==2 or k==2 else (a,b)
        else: ub=go; ua=[q for q in(a,b) if q!=go][0]
        uu=np.stack([P[:,ua],P[:,ub]],1)/uv+np.array(lech)+(k*.31,h*.17)
        V.append(P);N.append(np.tile(nn,(len(P),1)));U.append(uu);T.append(luoi_o(n[a],n[b],o))
        idx=np.arange(len(P)).reshape(n[b]+1,n[a]+1)+o
        vien[t]={(a,0):idx[:,0],(a,1):idx[:,-1],(b,0):idx[0,:],(b,1):idx[-1,:]}   # canh nam tai truc nay, phia kia
        o+=len(P)
    # dai vat giua hai mat ke
    ks=list(vien)
    for i in range(len(ks)):
        for j in range(i+1,len(ks)):
            (k1,h1),(k2,h2)=TEN[ks[i]],TEN[ks[j]]
            if k1==k2: continue
            e1=vien[ks[i]][(k2,h2)]; e2=vien[ks[j]][(k1,h1)]
            q=len(e1)-1
            for s in range(q): T.append(np.array([[e1[s],e1[s+1],e2[s+1]],[e1[s],e2[s+1],e2[s]]]))
    for hx in(0,1):
        for hy in(0,1):
            for hz in(0,1):
                t=[('+' if h else '-')+c for h,c in zip((hx,hy,hz),'xyz')]
                if all(q in vien for q in t):
                    a=vien[t[0]][(1,hy)][-1 if hz else 0]; b=vien[t[1]][(0,hx)][-1 if hz else 0]; c=vien[t[2]][(0,hx)][-1 if hy else 0]
                    T.append(np.array([[a,b,c]]))
    V=np.concatenate(V);N=np.concatenate(N);U=np.concatenate(U);T=np.concatenate(T)
    return Phan(V,N,U,sua_chieu(V,N,T),m,None,_hop_nhe(lo,hi,bo))
def hopt(cx,cy,cz,w,d,h,m,**k): return hop(cx-w/2,cx+w/2,cy-d/2,cy+d/2,cz-h/2,cz+h/2,m,**k)

# ---------- hop bo tron (nem, dem, vai boc)
def hop_tron(w,d,h,r,m,seg=1,phong=0.,uv=.5,chia=CHIA,bo='',rz=None):
    """Khoi boc vai: goc bo tron ban kinh r, phong: mat phinh ra giua. Tam o goc toa do. Moi mat phu nua vong bo den 45 do."""
    S=np.array([w,d,h],float)/2; R=np.array([r,r,r if rz is None else rz],float); R=np.minimum(R,S*.98); I=S-R
    bo=set(bo.split())
    def truc(k):
        g=np.linspace(-math.pi/4,0,seg+1)[:-1]      # goc phan bo
        L=2*I[k]; q=max(1,int(math.ceil(L/chia-1e-6)))
        trong=[(t,0.) for t in np.linspace(-I[k],I[k],q+1)]
        return [(-I[k],a) for a in g]+trong+[(I[k],-a) for a in g[::-1]]
    V=[];N=[];U=[];T=[];o=0
    for t,(k,hh) in TEN.items():
        if t in bo: continue
        s=1 if hh else -1; a,b=[q for q in range(3) if q!=k]; ta,tb=truc(a),truc(b); P=[];Q=[];W=[]
        for(cb,gb) in tb:
            for(ca,ga) in ta:
                n=np.zeros(3); n[a]=math.tan(ga); n[b]=math.tan(gb); n[k]=s; n/=np.linalg.norm(n)
                c=np.zeros(3); c[a]=ca;c[b]=cb;c[k]=s*I[k]; p=c+n*R
                if phong:
                    La,Lb=I[a]+R[a]*.5774,I[b]+R[b]*.5774; La=I[a]+R[a]/math.sqrt(2+math.tan(gb)**2);Lb=I[b]+R[b]/math.sqrt(2+math.tan(ga)**2)
                    fa=max(0,1-(p[a]/La)**2); fb=max(0,1-(p[b]/Lb)**2); 
                    if fa*fb>1e-9:
                        q_=p.copy(); p[k]+=s*phong*fa*fb; dn=np.zeros(3); dn[a]=2*q_[a]/La**2*phong*fb; dn[b]=2*q_[b]/Lb**2*phong*fa; n=n+dn; n/=np.linalg.norm(n)
                P.append(p);Q.append(n);W.append((ca+ga*R[a],cb+gb*R[b]))
        P=np.array(P);V.append(P);N.append(np.array(Q));U.append(np.array(W)/uv+(k*.37,hh*.21));T.append(luoi_o(len(ta)-1,len(tb)-1,o));o+=len(P)
    V=np.concatenate(V);N=np.concatenate(N);T=np.concatenate(T)
    return Phan(V,N,np.concatenate(U),sua_chieu(V,N,T),m)

def goi_tua(w,h,d,m,k=6,uv=.5,lom=.035):
    """Goi tua: hai mat phong o giua, bon goc nhon keo ra, canh hoi lom vao. Dung dung trong mat phang xz, truoc la -y."""
    t=np.sin(np.linspace(-math.pi/2,math.pi/2,k+1)*.92)/math.sin(math.pi/2*.92)
    def f(a,b,s):
        ex=1-lom*(1-b*b)*abs(a)**3-0*a; ez=1-lom*(1-a*a)*abs(b)**3; ph=(max(0,1-a*a)**.55)*(max(0,1-b*b)**.55); return (a*w/2*ex,s*d/2*ph,b*h/2*ez)
    V=[];N=[];U=[];T=[]
    for q,s in enumerate((-1,1)):
        o=len(V); e=2e-2
        for b in t:
            for a in t:
                p=np.array(f(a,b,s)); aa=np.clip(a,-.97,.97);bb=np.clip(b,-.97,.97); du=np.array(f(aa+e,bb,s))-np.array(f(aa-e,bb,s)); dv=np.array(f(aa,bb+e,s))-np.array(f(aa,bb-e,s)); n=np.cross(du,dv)*(-s if False else 1); n=n if n[1]*s>0 else -n
                V.append(p);N.append(n/np.linalg.norm(n));U.append((a*w/2/uv+q*.4,b*h/2/uv))
        T.append(luoi_o(k,k,o))
    V=np.array(V);N=np.array(N); return Phan(V,N,U,sua_chieu(V,N,np.concatenate(T)),m)

# ---------- xoay tron quanh Z
def ho_so(pts,vat=.002,goc=30,dau=None,cuoi=None):
    """Ho so (r,z) -> danh sach (r,z,nr,nz); goc gap lon hon `goc` duoc vat bang hai diem."""
    P=[np.array(p,float) for p in pts]; K=len(P); seg=[]
    for i in range(K-1):
        d=P[i+1]-P[i]; d/=max(np.linalg.norm(d),1e-12); seg.append((d,np.array([d[1],-d[0]])))   # phap tuyen ben phai
    ra=[(*P[0],*(seg[0][1] if dau is None else dau))]
    for i in range(1,K-1):
        d0,n0=seg[i-1];d1,n1=seg[i]; a=math.degrees(math.acos(np.clip(d0@d1,-1,1)))
        if a>goc:
            l0=np.linalg.norm(P[i]-P[i-1]);l1=np.linalg.norm(P[i+1]-P[i]); v=min(vat,l0*.4,l1*.4)
            ra.append((*(P[i]-d0*v),*n0)); ra.append((*(P[i]+d1*v),*n1))
        else:
            n=n0+n1; n/=np.linalg.norm(n); ra.append((*P[i],*n))
    ra.append((*P[-1],*(seg[-1][1] if cuoi is None else cuoi))); return ra
def xoay(pts,n,m,vat=.002,goc=30,uv=0.,tho=None,pha=0.,kin=True,cung=(0,360),nhe=None):
    """Vat tron xoay. pts di tu duoi len theo mat ngoai thi phap tuyen huong ra. uv=0: khong can uv.
    n la so canh toi thieu; ban dung hinh tu tang canh theo ban kinh, ban xuat rut con vua du."""
    if tho is None:
        rm=max(p[0] for p in pts); tron=abs(cung[1]-cung[0])/360.; Q=np.array([(p[0],0.,p[1]) for p in pts],float); Q=Q[rut(Q,.0012)]; k=max(3,int(math.ceil(canh_tron(rm,.0022,5,40)*tron))); A=np.radians(np.linspace(cung[0],cung[1],k+1)); f=2/(1+math.cos(math.radians(abs(cung[1]-cung[0]))/k/2)) if tron>.99 else 1.; Vn=[];Tn=[];h_=[]
        if tron>.99: A=A[:-1]
        kk=len(A)
        for r,_,z in Q:
            if r<1e-6 and tron>.99: h_.append([len(Vn)]*kk); Vn.append((0,0,z))
            else: h_.append(list(range(len(Vn),len(Vn)+kk))); Vn+=[(r*f*math.cos(a),r*f*math.sin(a),z) for a in A]
        for i in range(len(Q)-1):
            for j in range(kk if tron>.99 else kk-1):
                j2=(j+1)%kk; a,b,c,d=h_[i][j],h_[i][j2],h_[i+1][j2],h_[i+1][j]
                if a!=b: Tn.append((a,b,c))
                if c!=d: Tn.append((a,c,d))
        nhe=(np.array(Vn),np.array(Tn).reshape(-1,3)); n=max(n,int(math.ceil(canh_tron(rm,.00035,10,84)*tron)))
    H=tho if tho is not None else ho_so(pts,vat,goc); day=abs(cung[1]-cung[0])>=359.9
    nc=n if (day and not uv) else n+1
    A=np.radians(np.linspace(cung[0],cung[1],n+1)[:nc]+pha); V=[];N=[];U=[];T=[];hang=[];L=0
    for i,(r,z,nr,nz) in enumerate(H):
        if i: L+=math.hypot(r-H[i-1][0],z-H[i-1][1])
        if r<1e-6 and day:
            hang.append([len(V)]*nc if True else 0); V.append((0,0,z));N.append((0,0,1 if nz>=0 else -1));U.append((0,0) if not uv else (0.5,0.5)); continue
        hang.append(list(range(len(V),len(V)+nc)))
        for a in A:
            c,s=math.cos(a),math.sin(a); V.append((r*c,r*s,z));N.append((nr*c,nr*s,nz))
            if uv: U.append((r*c/uv+.5,r*s/uv+.5) if abs(nz)>.7 else (a*max(r,.02)/uv,L/uv))
            else: U.append((0,0))
    for i in range(len(H)-1):
        a,b=hang[i],hang[i+1]
        for k in range(n):
            k2=(k+1)%nc if day and nc==n else k+1
            if a[k]!=a[k2]: T.append((a[k],a[k2],b[k2]))
            if b[k]!=b[k2]: T.append((a[k],b[k2],b[k]))
    V=np.array(V);N=np.array(N); return Phan(V,N,U,sua_chieu(V,N,np.array(T)),m,None,nhe)
def tru(x,y,z0,z1,r,m,n=16,r2=None,vat=.002,nap='tren duoi',uv=0.):
    r2=r if r2 is None else r2; p=[]
    if 'duoi' in nap: p.append((0,z0))
    p+=[(r,z0),(r2,z1)]
    if 'tren' in nap: p.append((0,z1))
    return xoay(p,n,m,vat=vat,uv=uv).bien(dich(x,y,z0*0))

# ---------- ong quet theo duong
def muot(P,k=6,kin=False):
    """Duong cong Catmull-Rom qua cac diem."""
    P=np.asarray(P,float); n=len(P); ra=[]
    for i in range(n if kin else n-1):
        p0=P[(i-1)%n] if kin or i>0 else 2*P[0]-P[1]; p1=P[i]; p2=P[(i+1)%n]; p3=P[(i+2)%n] if kin or i+2<n else 2*P[-1]-P[-2]
        for t in np.linspace(0,1,k,endpoint=False):
            ra.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    if not kin: ra.append(P[-1])
    return np.array(ra)
RONG=(np.zeros((0,3)),np.zeros((0,3),int))
def mong(p):
    """Nét mảnh dưới 4 mm (sợi viền, chỉ may): có trong hình, không có trong khối giao."""
    p.nhe=RONG; return p
def ong(P,r,m,n=6,nap=True,uv=0.,kin=False,len_=None,det=None,pha=0.,_nhe=True,sai=None):
    """Ong tron (hoac det: (rong,day)) quet theo duong P. r: so hoac mang theo diem."""
    P=np.asarray(P,float); K=len(P); r=np.broadcast_to(np.asarray(r,float),(K,)) if det is None else np.ones(K); rm=float(r.max()) if det is None else max(det)/2; nhe=None
    if _nhe:
        i=rut(np.concatenate([P,r[:,None]],1) if det is None else P,sai or min(.0018,max(.0006,rm*.30)),kin); a=canh_tron(rm,.0022,3 if rm<.0035 else 4,24) if not sai else canh_tron(rm,sai,3,12)
        if len(i)>=(3 if kin else 2): g=2/(1+math.cos(math.pi/a)); q=ong(P[i],r[i]*g if det is None else r[i],m,a,nap and rm>.004,0.,kin,len_,None if det is None else (det[0]*g,det[1]*g),pha,_nhe=False); nhe=(q.V,q.T)
        n=max(n,canh_tron(rm,.0004,6,48))
    tg=np.zeros_like(P)
    for i in range(K):
        a=P[(i+1)%K] if kin or i<K-1 else P[i]; b=P[(i-1)%K] if kin or i>0 else P[i]; tg[i]=chuan(a-b)
    up=np.array([0,0,1.]) if len_ is None else np.asarray(len_,float)
    if len_ is None and abs(tg[0]@up)>.95: up=np.array([0,1.,0])
    u=chuan(np.cross(tg[0],up)); V=[];N=[];U=[];T=[];L=0
    nc=n+1 if uv else n; A=np.linspace(0,2*math.pi,n+1)[:nc]+pha
    for i in range(K):
        if len_ is not None: u=chuan(np.cross(tg[i],up))
        else: u=chuan(u-tg[i]*(u@tg[i]))
        w=np.cross(u,tg[i])
        if i: L+=np.linalg.norm(P[i]-P[i-1])
        for a in A:
            c,s=math.cos(a),math.sin(a)
            if det is None: V.append(P[i]+(u*c+w*s)*r[i]);N.append(u*c+w*s)
            else: V.append(P[i]+u*c*det[0]/2*1.0+w*s*det[1]/2);N.append(chuan(u*c/det[0]+w*s/det[1]))
            U.append((a*max(r[i],.01)/uv,L/uv) if uv else (0,0))
    for i in range(K if kin else K-1):
        for k in range(n):
            k2=(k+1)%nc if nc==n else k+1; a=i*nc+k;b=i*nc+k2;c=((i+1)%K)*nc+k2;d=((i+1)%K)*nc+k; T+=[(a,b,c),(a,c,d)]
    if nap and not kin:
        for i,s in((0,-1),(K-1,1)):
            o=len(V); V.append(P[i]+tg[i]*s*(r[i]*.35 if det is None else min(det)*.12));N.append(tg[i]*s);U.append(U[i*nc])
            for k in range(n): T.append((o,i*nc+k,i*nc+((k+1)%nc if nc==n else k+1)))
    V=np.array(V);N=np.array(N); return Phan(V,N,U,sua_chieu(V,N,np.array(T)),m,None,nhe)
def quet(P,rong,day,m,n=20,mu=2.7,len_=(0,0,1),uv=0.,tu=1.,den=1.,_nhe=True):
    """Quet tiet dien chu nhat bo tron (sieu elip bac mu) theo duong P: rong theo phuong ngang, day theo phuong len_. rong, day: so hoac mang.
    tu, den: co thu o hai dau (de dau bo tron), 0 = nhon tron."""
    P=np.asarray(P,float); K=len(P); W=np.broadcast_to(np.asarray(rong,float),(K,)).copy(); H=np.broadcast_to(np.asarray(day,float),(K,)).copy(); nhe=None
    if _nhe:
        i=rut(np.c_[P,W/2,H/2],.0016); q=quet(P[i],W[i],H[i],m,8 if W.max()>.02 else 6,mu,len_,0.,_nhe=False); nhe=(q.V,q.T)
        e=min(H.min(),W.min())*.5; tg0,tg1=chuan(P[1]-P[0]),chuan(P[-1]-P[-2]); g=np.linspace(0,math.pi/2,5)[1:]; a=[(P[0]-tg0*e*math.sin(t)*.9,max(.02,math.cos(t))) for t in g[::-1]]; b=[(P[-1]+tg1*e*math.sin(t)*.9,max(.02,math.cos(t))) for t in g]; k=lambda q,W0:W0-2*e*(1-q)*.95; W=np.concatenate([[k(c,W[0]) for _,c in a],W,[k(c,W[-1]) for _,c in b]]); H=np.concatenate([[k(c,H[0]) for _,c in a],H,[k(c,H[-1]) for _,c in b]]); P=np.concatenate([[p for p,_ in a],P,[p for p,_ in b]]); K=len(P)
    tg=np.gradient(P,axis=0); tg/=np.maximum(np.linalg.norm(tg,axis=1,keepdims=True),1e-12); u=np.cross(tg,np.asarray(len_,float)); u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-12); w=np.cross(u,tg); nc=n+1; A=np.linspace(0,2*math.pi,nc)+(math.pi/n if n<=8 else 0); c,s_=np.cos(A),np.sin(A); X=np.sign(c)*np.abs(c)**(2/mu); Y=np.sign(s_)*np.abs(s_)**(2/mu)
    V=P[:,None]+u[:,None]*(X[None]*W[:,None]/2)[...,None]+w[:,None]*(Y[None]*H[:,None]/2)[...,None]; nx=np.sign(c)*np.abs(c)**(2-2/mu); ny=np.sign(s_)*np.abs(s_)**(2-2/mu); N=u[:,None]*(nx[None]/np.maximum(W,1e-6)[:,None])[...,None]+w[:,None]*(ny[None]/np.maximum(H,1e-6)[:,None])[...,None]; dW=np.gradient(W/2,np.arange(K)); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-12); ds=np.maximum(np.gradient(L),1e-9); N=N-tg[:,None]*np.clip(dW/ds,-3,3)[:,None,None]; N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-12); T=luoi_o(n,K-1); o=K*nc; V=np.concatenate([V.reshape(-1,3),P[:1],P[-1:]]); N=np.concatenate([N.reshape(-1,3),-tg[:1],tg[-1:]]); T=np.concatenate([T,[(o,i,i+1) for i in range(n)],[(o+1,(K-1)*nc+i,(K-1)*nc+i+1) for i in range(n)]]); cv=np.concatenate([[0],np.cumsum(np.hypot(np.diff(X)*W.max()/2,np.diff(Y)*H.max()/2))]); U=np.stack([np.tile(cv,K),np.repeat(L,nc)],1)/uv if uv else np.zeros((K*nc,2)); return Phan(V,N,np.concatenate([U,U[:1],U[-1:]]),sua_chieu(V,N,T),m,None,nhe)
def thanh(a,b,r,m,n=6,chia=CHIA,r2=None,**k):
    a=np.array(a,float);b=np.array(b,float);q=max(1,int(math.ceil(np.linalg.norm(b-a)/chia-1e-6))); t=np.linspace(0,1,q+1)[:,None]
    return ong(a+(b-a)*t,r if r2 is None else r+(r2-r)*t[:,0],m,n=n,**k)
def thanh_vuong(a,b,w,h,m,r=.003,chia=CHIA,len_=(0,0,1),uv=1.,bo=''):
    """Thanh tiet dien chu nhat w (ngang) x h (dung) noi a voi b."""
    a=np.array(a,float);b=np.array(b,float);L=np.linalg.norm(b-a); y=chuan(b-a); x=chuan(np.cross(y,len_)); z=np.cross(x,y)
    M=np.eye(4); M[:3,0]=x;M[:3,1]=y;M[:3,2]=z;M[:3,3]=a
    return hop(-w/2,w/2,0,L,-h/2,h/2,m,r=r,chia=chia,uv=uv,go=1,bo=bo,lech=(abs(a.sum())%1,abs(b.sum()*.7)%1)).bien(M)

# ---------- mat tham so co be day
def mat_ts(f,nu,nv,m,uv=.5,hai=False):
    """Mat f(u,v)->xyz, u,v trong 0..1. Phap tuyen lay bang sai phan."""
    u=np.linspace(0,1,nu+1);v=np.linspace(0,1,nv+1); P=np.array([[f(a,b) for a in u] for b in v],float); e=1e-3
    N=np.zeros_like(P)
    for j,b in enumerate(v):
        for i,a in enumerate(u):
            du=np.array(f(min(a+e,1),b),float)-np.array(f(max(a-e,0),b),float); dv=np.array(f(a,min(b+e,1)),float)-np.array(f(a,max(b-e,0)),float); N[j,i]=chuan(np.cross(du,dv))
    lu=np.concatenate([np.zeros((nv+1,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)],1); lv=np.concatenate([np.zeros((1,nu+1)),np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2),0)],0)
    lu=lu-lu[:,-1:]/2
    U=np.stack([lu,lv],2)/uv
    return P,N,U
def vo_day(f,nu,nv,day,m,uv=.5,m2=None,vien=True,lat=False):
    """Vo hai mat: mat truoc f, mat sau lui theo phap tuyen `day`; vien tron noi hai mat. Dung cho ghe vo."""
    P,N,U=mat_ts(f,nu,nv,m,uv)
    if lat: N=-N
    T=luoi_o(nu,nv); k=(nu+1)*(nv+1)
    d=day if callable(day) else (lambda a,b:day)
    D=np.array([[d(a,b) for a in np.linspace(0,1,nu+1)] for b in np.linspace(0,1,nv+1)])[...,None]
    Q=P-N*D
    A=Phan(P.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),sua_chieu(P.reshape(-1,3),N.reshape(-1,3),T),m)
    B=Phan(Q.reshape(-1,3),-N.reshape(-1,3),U.reshape(-1,2)+.5,sua_chieu(Q.reshape(-1,3),-N.reshape(-1,3),T),m2 or m)
    ra=[A,B]
    if vien:
        idx=np.arange(k).reshape(nv+1,nu+1); vong=np.concatenate([idx[0,:-1],idx[:-1,-1],idx[-1,:0:-1],idx[:0:-1,0]])
        Pp=P.reshape(-1,3)[vong];Qq=Q.reshape(-1,3)[vong]; Nn=N.reshape(-1,3)[vong]; K=len(vong)
        tt=np.roll(Pp,-1,0)-np.roll(Pp,1,0); tt/=np.maximum(np.linalg.norm(tt,axis=1,keepdims=True),1e-9); ngoai=np.cross(tt,Nn)
        tam=Pp.mean(0); 
        if ((Pp-tam)*ngoai).sum()<0: ngoai=-ngoai
        G=(Pp+Qq)/2+ngoai*np.linalg.norm(Pp-Qq,axis=1,keepdims=True)*.42
        V=np.concatenate([Pp,G,Qq]);NN=np.concatenate([Nn,ngoai,-Nn]);UU=np.concatenate([U.reshape(-1,2)[vong]]*3); TT=[]
        for i in range(K):
            j=(i+1)%K
            for o in(0,K): TT+=[(o+i,o+j,o+K+j),(o+i,o+K+j,o+K+i)]
        ra.append(Phan(V,NN,UU,sua_chieu(V,NN,np.array(TT)),m))
    return ra

# ---------- khoi dun tu da giac (mat ban bo goc)
def bo_goc(w,d,r,seg=4):
    P=[]
    for cx,cy,a0 in((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        for i in range(seg+1):
            a=math.radians(a0+90*i/seg); P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return np.array(P)
def dun(poly,z0,z1,m,vat=.003,uv=1.,bo='',go=1,chia=None,m_canh=None):
    """Dun da giac loi theo Z, mep vat. Mat tren/duoi dung quat tu tam."""
    P=np.asarray(poly,float); G=P[rut(P,.0012,True)]; k_=len(G); Vn=np.concatenate([np.c_[G,np.full(k_,z1)],np.c_[G,np.full(k_,z0)]]); b_=bo.split(); Tn=[t for i in range(k_) for t in((k_+i,k_+(i+1)%k_,(i+1)%k_),(k_+i,(i+1)%k_,i))]+([(0,i,i+1) for i in range(1,k_-1)] if '+z' not in b_ else [])+([(k_,k_+i+1,k_+i) for i in range(1,k_-1)] if '-z' not in b_ else []); nhe=(Vn,np.array(Tn))
    if chia:
        Q=[]
        for i in range(len(P)):
            a,b=P[i],P[(i+1)%len(P)]; q=max(1,int(math.ceil(np.linalg.norm(b-a)/chia-1e-6)))
            Q+=[a+(b-a)*t for t in np.linspace(0,1,q,endpoint=False)]
        P=np.array(Q)
    K=len(P); e=np.roll(P,-1,0)-P; n=np.stack([e[:,1],-e[:,0]],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    nv=n+np.roll(n,1,0); nv/=np.maximum(np.linalg.norm(nv,axis=1,keepdims=True),1e-9); c=P.mean(0)
    if ((P-c)*nv).sum()<0: nv=-nv
    I=P-nv*vat; V=[];N=[];U=[];T=[]; bo=bo.split()
    def uvm(p): return (p[0]/uv,p[1]/uv) if go==1 else (p[1]/uv,p[0]/uv)
    for z,s,t in((z1,1,'+z'),(z0,-1,'-z')):
        if t in bo: continue
        o=len(V); V.append((*c,z));N.append((0,0,s));U.append(uvm(c))
        for p in I: V.append((*p,z));N.append((0,0,s));U.append(uvm(p))
        for i in range(K): T.append((o,o+1+i,o+1+(i+1)%K))
        o2=len(V); zz=z-s*vat; L=0
        for i,p in enumerate(P):
            if i: L+=np.linalg.norm(P[i]-P[i-1])
            V.append((*p,zz));N.append((*nv[i],0));U.append((L/uv,zz/uv))
        for i in range(K): j=(i+1)%K; T+=[(o+1+i,o+1+j,o2+j),(o+1+i,o2+j,o2+i)]
        if t=='+z': tren=o2
        else: duoi=o2
    if '-z' in bo:
        duoi=len(V); L=0
        for i,p in enumerate(P):
            if i: L+=np.linalg.norm(P[i]-P[i-1])
            V.append((*p,z0));N.append((*nv[i],0));U.append((L/uv,z0/uv))
    for i in range(K): j=(i+1)%K; T+=[(tren+i,tren+j,duoi+j),(tren+i,duoi+j,duoi+i)]
    V=np.array(V);N=np.array(N); return Phan(V,N,U,sua_chieu(V,N,np.array(T)),m,None,nhe)

# ---------- the la (hai mat nhu nhau)
def the_la(P,huong,len_,w,h,o,m,cong=0.):
    """Mot the la: goc P, vuon theo `huong`, be ngang vuong goc voi len_. o=(u0,v0,u1,v1) trong anh la."""
    P=np.asarray(P,float); y=chuan(huong); x=chuan(np.cross(y,len_)); n=np.cross(x,y)
    if cong:
        V=[P-x*w/2,P+x*w/2,P+y*h*.5-x*w/2+n*cong*h,P+y*h*.5+x*w/2+n*cong*h,P+y*h-x*w/2,P+y*h+x*w/2]
        U=[(o[0],o[1]),(o[2],o[1]),(o[0],(o[1]+o[3])/2),(o[2],(o[1]+o[3])/2),(o[0],o[3]),(o[2],o[3])]
        n1=chuan(n-y*cong*1.6);n2=chuan(n+y*cong*1.6); return Phan(V,[n1,n1,n,n,n2,n2],U,[(0,1,3),(0,3,2),(2,3,5),(2,5,4)],m)
    V=[P-x*w/2,P+x*w/2,P+y*h+x*w/2,P+y*h-x*w/2]; U=[(o[0],o[1]),(o[2],o[1]),(o[2],o[3]),(o[0],o[3])]
    return Phan(V,[n]*4,U,[(0,1,2),(0,2,3)],m)

# ================= luoi `mat`: cac mieng phang/trai duoc, dung ban do anh sang
class Mieng:
    """Mot mieng cua ban do anh sang: w x h met (sau khi trai phang), st: toa do met cua tung dinh trong mieng."""
    def __init__(s,V,N,U,st,T,m,w,h,do=1.):
        s.V=np.asarray(V,float);s.N=np.asarray(N,float);s.U=np.asarray(U,float);s.st=np.asarray(st,float);s.T=sua_chieu(s.V,s.N,np.asarray(T,int));s.m=m;s.w=w;s.h=h;s.do=do
        s.mv=[m]*len(s.V) if isinstance(m,str) else list(m)     # vat lieu tung dinh
def tam(goc,u,v,w,h,m,uv=1.,lo=(),do=1.,xoay_uv=False,lech=(0,0),cat=None):
    """Tam chu nhat phang: goc + s*u + t*v. Phap tuyen = u x v. lo: cac o trong (s0,s1,t0,t1)."""
    goc=np.asarray(goc,float);u=chuan(u);v=chuan(v);n=np.cross(u,v)
    S=sorted({0.,float(w)}|{float(np.clip(q,0,w)) for l in lo for q in l[:2]}); R=sorted({0.,float(h)}|{float(np.clip(q,0,h)) for l in lo for q in l[2:]})
    st=[(a,b) for b in R for a in S]; T=[]; K=len(S)
    for j in range(len(R)-1):
        for i in range(K-1):
            cs,ct=(S[i]+S[i+1])/2,(R[j]+R[j+1])/2
            if any(l[0]<cs<l[1] and l[2]<ct<l[3] for l in lo): continue
            a=j*K+i; T+=[(a,a+1,a+K+1),(a,a+K+1,a+K)]
    dung=sorted({i for t in T for i in t}); mp={a:i for i,a in enumerate(dung)}; st=np.array([st[i] for i in dung]); T=[[mp[i] for i in t] for t in T]
    V=goc+st[:,:1]*u+st[:,1:]*v; U=st/uv if not xoay_uv else st[:,::-1]/uv
    return Mieng(V,np.tile(n,(len(V),1)),U+np.array(lech),st,T,m,w,h,do)
def tam_dagiac(goc,u,v,poly,m,uv=1.,do=1.,xoay_uv=False,lech=(0,0)):
    """Da giac loi trong mat phang, toa do poly tinh theo met (s,t) trong khung bao."""
    P=np.asarray(poly,float); lo=P.min(0); P=P-lo; w,h=P.max(0); goc=np.asarray(goc,float);u=chuan(u);v=chuan(v);n=np.cross(u,v)
    st=np.concatenate([P.mean(0)[None],P]); K=len(P); T=[(0,1+i,1+(i+1)%K) for i in range(K)]
    G=st+lo; V=goc+G[:,:1]*u+G[:,1:]*v; U=G/uv if not xoay_uv else G[:,::-1]/uv
    return Mieng(V,np.tile(n,(len(V),1)),U+np.array(lech),st,T,m,w,h,do)
def trai_dai(prof,nrm,h,m,z0=0.,uv=1.,do=1.,nz=1,uvs=None,f=None):
    """Mat trai duoc: ho so ngang prof (K,2) (x,y) dun theo Z. nrm (K,2) phap tuyen moi diem. Diem trung vi tri ma khac phap tuyen thi lap lai trong prof."""
    P=np.asarray(prof,float);N=np.asarray(nrm,float);K=len(P); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); us=s if uvs is None else np.asarray(uvs,float)
    V=[];NN=[];U=[];st=[]
    if not isinstance(m,str): m=list(m)*(nz+1)
    for j in range(nz+1):
        t=h*j/nz
        for i in range(K):
            p=np.array([P[i,0],P[i,1],z0+t]); 
            if f is not None: p=np.asarray(f(p,s[i],t),float)
            V.append(p);NN.append((N[i,0],N[i,1],0));U.append((us[i]/uv,t/uv));st.append((s[i],t))
    return Mieng(V,NN,U,st,luoi_o(K-1,nz),m,s[-1],h,do)

def xep(miengs,co_=2048,diem=.014,vien=4,lui=.985):
    """Xep cac mieng vao ban do vuong, tu giam do min neu khong vua. Tra ve (diem, uv theo diem anh cho tung mieng, hop)."""
    while True:
        r=[]
        for i,q in enumerate(miengs):
            d=diem/q.do; W=max(2,int(math.ceil(q.w/d-1e-6)));H=max(2,int(math.ceil(q.h/d-1e-6))); xo=H>W
            r.append([i,W,H,xo])
        ds=sorted(r,key=lambda a:(-min(a[1],a[2]),-max(a[1],a[2])))
        sky=[(0,0,co_)]; kq={}; duoc=True   # x,y,rong
        for i,W,H,xo in ds:
            a,b=(H,W) if xo else (W,H)       # canh dai nam ngang
            tot=None
            for (aa,bb,x_) in((a,b,xo),(b,a,not xo)):
                pw,ph=aa+2*vien,bb+2*vien
                for k in range(len(sky)):
                    x=sky[k][0]
                    if x+pw>co_: break
                    y=0;w=0;j=k
                    while w<pw and j<len(sky): y=max(y,sky[j][1]); w+=sky[j][2]-(max(0,x-sky[j][0])); j+=1
                    if y+ph<=co_:
                        lang=sum(max(0,min(x+pw,sx+sw)-max(x,sx))*(y-sy) for sx,sy,sw in sky if sx<x+pw and sx+sw>x)
                        diemso=(y+ph,lang)
                        if tot is None or diemso<tot[0]: tot=(diemso,x,y,pw,ph,x_)
            if tot is None: duoc=False;break
            _,x,y,pw,ph,x_=tot; kq[i]=(x+vien,y+vien,W,H,x_)
            ns=[]
            for sx,sy,sw in sky:
                if sx+sw<=x or sx>=x+pw: ns.append((sx,sy,sw));continue
                if sx<x: ns.append((sx,sy,x-sx))
                if sx+sw>x+pw: ns.append((x+pw,sy,sx+sw-x-pw))
            ns.append((x,y+ph,pw)); ns.sort(); g=[ns[0]]
            for q in ns[1:]:
                if q[1]==g[-1][1] and q[0]==g[-1][0]+g[-1][2]: g[-1]=(g[-1][0],g[-1][1],g[-1][2]+q[2])
                else: g.append(q)
            sky=g
        if duoc: break
        diem/=lui
    ra=[]
    for i,q in enumerate(miengs):
        x,y,W,H,x_=kq[i]; s=q.st[:,0]/max(q.w,1e-9)*W; t=q.st[:,1]/max(q.h,1e-9)*H
        ra.append(np.stack([x+t,y+s],1) if x_ else np.stack([x+s,y+t],1))
    hopm=[(kq[i][0],kq[i][1],kq[i][3],kq[i][2]) if kq[i][4] else kq[i][:4] for i in range(len(miengs))]
    dung=sum(h[2]*h[3] for h in hopm)/co_**2
    return diem,ra,hopm,dung
