"""San truoc va vuon: gian thep, bo ghe, ban an, cay, da, den vuon."""
import numpy as np, math
from luoi import *
from do_dac import *
from be_mat_nha import o_uv,b_uv
from nha_vo import tx,ty,tz
from nha_do import bo_mat
def D(ds,x,y,z=0,goc=0): return bien(ds,dat(x,y,z,goc))
def tan_la(c,R,n,size,o='canh1',seed=1,m='la-cay',day=.35):
    """Tan la: cac the canh toa ra tu tam c trong khoi bau duc R."""
    r=np.random.default_rng(seed); L=[]; c=np.asarray(c,float);R=np.asarray(R,float)
    for i in range(n):
        ph=i*2.39996+r.uniform(-.3,.3); z=1-2*(i+.5)/n; q=math.sqrt(max(0,1-z*z)); d=np.array([q*math.cos(ph),q*math.sin(ph),z]); k=r.uniform(day,1.)**.6; p=c+d*R*k*.72; h=chuan(d*np.array([1,1,.55])+np.array([0,0,.42])+r.normal(0,.22,3)); s=size*r.uniform(.78,1.2); x=chuan(np.cross(h,r.normal(0,1,3))); L.append(the_la(p-h*s*.35,h,np.cross(x,h),s,s,o_uv(o),m))
    return L
def canh_cay(P,r0,r1,m='vo-cay',n=8,k=4,uv=.55): Q=muot(P,k); return ong(Q,np.linspace(r0,r1,len(Q)),m,n=n,uv=uv,nap=False)
def hon_da(x,y,z,s,seed,m='da-cuoi'):
    r=np.random.default_rng(seed); a=r.uniform(.8,1.25,3)*s*np.array([1,1,.62]); w=r.normal(0,1,(4,3)); V=[];N=[]; nu,nv=7,5; P=np.zeros((nv+1,nu+1,3))
    for j in range(nv+1):
        for i in range(nu+1): t=math.pi*j/nv;p=2*math.pi*(i%nu)/nu; d=np.array([math.sin(t)*math.cos(p),math.sin(t)*math.sin(p),math.cos(t)]); k=1+.10*sum(math.sin(2.3*(d@q)+qq) for qq,q in enumerate(w))/1.6; P[j,i]=d*a*k
    F=P.reshape(-1,3); T=luoi_o(nu,nv); g=np.cross(F[T[:,1]]-F[T[:,0]],F[T[:,2]]-F[T[:,0]]); nn=np.zeros_like(F); 
    for q in range(3): np.add.at(nn,T[:,q],g)
    G=nn.reshape(nv+1,nu+1,3); G[:,0]+=G[:,-1]; G[:,-1]=G[:,0]; G[0]=G[0].sum(0); G[-1]=G[-1].sum(0); nn=G.reshape(-1,3); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); nn*=np.where((nn*F).sum(1,keepdims=True)<0,-1,1)
    return Phan(F+np.array([x,y,z+a[2]*.35]),nn,F[:,:2]/.6,sua_chieu(F,nn,T),m)
def bong_den(x,y,z,day=.0):
    """Bong soi dot nho treo day."""
    L=[xoay([(0,-.002),(.027,.026),(.011,.066)],5,'bong-am',goc=95).bien(dich(x,y,z)),ong([(x,y,z+.060),(x,y,z+.106)],.0150,'thep-den',n=3,nap=False)]
    if day>0: L.append(ong([(x,y,z+.105),(x,y,z+.105+day)],.003,'thep-den',n=3,nap=False))
    return L
BONG=[]        # vi tri bong de dat den
def day_bong(P,n,ha=.10,lech=.5):
    """Day dien vong giua hai dau voi n bong."""
    a,b=np.array(P[0],float),np.array(P[1],float); L=[]; T=np.linspace(0,1,n*2+1); Q=[a+(b-a)*t-np.array([0,0,ha*4*t*(1-t)]) for t in T]; L.append(ong(Q,.0045,'thep-den',n=3,nap=False))
    for i in range(n): t=(i+lech)/n; q=a+(b-a)*t-np.array([0,0,ha*4*t*(1-t)]); L+=bong_den(q[0],q[1],q[2]-.105); BONG.append((q[0],q[1],q[2]-.075))
    return L
def den_chieu(x,y,z,huong,m='thep-den'):
    """Den hat cay cam dat."""
    d=chuan(huong); p=np.array([x,y,z+.11]); return [ong([(x,y,z),(x,y,z+.10)],.008,m,n=4,nap=False),ong([p-d*.05,p+d*.055],[.034,.042],m,n=9),bien(xoay([(.036,0),(0,0)],9,'bong-am'),khung_theo(p+d*.071,d))[0]]
def khung_theo(p,d):
    """Ma tran dua truc z ve huong d, goc ve p."""
    z=chuan(d); x=chuan(np.cross((0,1,0) if abs(z[1])<.9 else (1,0,0),z)); M=np.eye(4); M[:3,0]=x;M[:3,1]=np.cross(z,x);M[:3,2]=z;M[:3,3]=p; return M
def tam_lop(x0,x1,y0,y1,z,nx,ny):
    """Mot tam lop mo: hai mat rieng, mat tren an anh troi, mat duoi an den vuon."""
    X,Y=np.meshgrid(np.linspace(x0,x1,nx+1),np.linspace(y0,y1,ny+1)); D=np.stack([X.ravel(),Y.ravel()],1); T=luoi_o(nx,ny); L=[]
    L.append(Phan([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,0,1)]*4,np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])*.42,[(0,1,2),(0,2,3)],'tam-mo'))
    V=np.c_[D,np.full(len(D),z-.004)]; N=np.tile([0.,0,-1],(len(D),1)); L.append(Phan(V,N,D*.42,sua_chieu(V,N,T),'tam-mo')); return L
def gian(C):
    G='thep-cam'; k=dict(r=.005,chia=.8,uv=1.15); L=[]
    for y in(-7.0,-5.64): L.append(hop(-8.25,3.10,y-.06,y+.06,3.32,3.58,G,go=0,**k))
    for x in(-8.0,2.98): L.append(hop(x-.05,x+.05,-6.94,-5.70,3.36,3.54,G,go=1,**k))
    for x in(-4.60,-3.0,-1.70): L.append(hop(x-.055,x+.055,-5.58,-1.92,3.36,3.54,G,go=1,**k))
    for x,y in((2.98,-5.64),(2.98,-7.0),(-8.,-7.0),(-8.,-5.64),(-4.72,-7.0)): L+=[hop(x-.075,x+.075,y-.075,y+.075,.012,3.32,G,r=.006,chia=.67,uv=1.15,go=2,bo='-z +z'),hop(x-.12,x+.12,y-.12,y+.12,0,.014,G,r=.003,bo='-z')]
    n=17
    for i in range(n+1): x=-8.12+i*(11.10/n); L.append(hop(x-.03,x+.03,-7.42,-5.45,3.58,3.66,G,r=.004,chia=.66,uv=1.15,go=1,bo='-z'))
    for y in(-5.05,-4.5,-3.95,-3.4,-2.85,-2.3): L.append(hop(-4.72,-1.58,y-.028,y+.028,3.54,3.61,G,r=.004,chia=.66,uv=1.15,go=0,bo='-z'))
    C.them('gian-thep',L)
    P=[]
    for i in range(6): a,b=-8.18+i*1.88,-8.18+(i+1)*1.88-.03; P+=tam_lop(a,b,-7.46,-5.42,3.672,5,5)
    for i in range(3): a,b=-5.30+i*1.10,-5.30+(i+1)*1.10-.03; P+=tam_lop(-4.76,-1.54,a,b,3.625,9,3)
    C.them('tam-lop',P,loai='kinh')
    L=[]
    for x in(-6.95,-5.12,-3.35,-.65,1.62): L+=day_bong([(x,-7.40,3.50),(x,-5.72,3.50)],3,.05)
    for x in(-3.80,-2.35): L+=day_bong([(x,-5.52,3.42),(x,-1.98,3.36)],5,.07)
    L+=day_bong([(2.98,-5.60,3.40),(4.42,-1.36,3.70)],6,.30)+day_bong([(4.42,-1.10,3.70),(1.20,-1.86,3.30)],5,.24)
    L+=day_bong([(5.62,-2.02,3.15),(8.75,-4.9,2.86)],7,.34)+day_bong([(8.75,-4.9,2.86),(3.0,-7.38,3.42)],8,.42)+[ong([(8.75,-4.9,-.10),(8.75,-4.9,2.90)],[.024,.019],'thep-den',n=6)]      # hai day qua vuon, nhin thay tu cua so van phong
    L+=D(den_long_sat(3.05,3.58),-2.75,-7.36)+D(den_long_sat(3.05,3.58),1.41,-7.36)+D([p.son('bong-am') if p.m=='bong-sang' else p for p in den_chao(2.44,.165,3.36)],-1.70,-3.6); C.them('day-den',L)
def ban_ghe_san(C):
    t='go-teak'; L=D(sofa_san(2.0),-1.96,-5.60,0,180)
    # ban tra: mat nam van, ke duoi, chan nghieng
    x0,x1,y0,y1=-2.31,-1.27,-7.0,-6.32; m=5; b=(y1-y0-.02)/m; B=[bo_mat(hop(x0,x1,y0,y1,.355,.385,t,r=.004,go=0,uv=1.,chia=.5))]+[hop(x0+.03,x1-.03,y,y+.022,.300,.355,t,r=.003,go=0,uv=1.,chia=.6) for y in(y0+.03,y1-.055)]+[hop(x,x+.022,y0+.05,y1-.05,.300,.355,t,r=.003,go=1,uv=1.,chia=.6) for x in(x0+.03,x1-.052)]
    for sx,x in((-1,x0+.05),(1,x1-.05)):
        for sy,y in((-1,y0+.05),(1,y1-.05)): B.append(thanh_vuong((x,y,.355),(x+sx*.025,y+sy*.02,0),.042,.042,t,r=.004,len_=(0,1,0),chia=.4))
    B+=[hop(x0+.03,x1-.03,y0+.05+i*.118,y0+.155+i*.118,.085,.105,t,r=.003,go=0,uv=1.,chia=.6) for i in range(5)]; L+=B
    L+=D(sach('sach1',.17,.23,.02),-1.96,-6.76,.385,78)+D(sach('sach2',.17,.23,.02),-1.74,-6.74,.385,96)+D([p.son('nen-chay') if p.m in('nen','lua') else p for p in nen_coc()],-1.82,-6.62,.385)
    for x,y,g in((-2.98,-6.62,-78),(-.68,-6.66,72)): L+=D(ghe_banh_day(),x,y,0,g)
    C.them('san-sofa',L)
    # mat hai ban go: anh van san, moi thanh dung mot nan trong anh
    q=tz(.385,x0+.004,x1-.004,y0+.004,y1-.004,1,'ban-teak'); q.U=np.stack([q.V[:,0]/1.5+.2,(q.V[:,1]-y0)/((y1-y0)/5*14)],1); xa,xb,ya,yb=1.12,2.20,-6.60,-4.70; q2=tz(.740,xa+.004,xb-.004,ya+.004,yb-.004,1,'ban-teak'); q2.U=np.stack([q2.V[:,1]/1.96+.37,(q2.V[:,0]-xa)/((xb-xa)/6*14)+5/14],1); C.them('san-mat-ban',[q,q2],'mat')
    x0,x1,y0,y1=1.12,2.20,-6.60,-4.70; m=6; b=(x1-x0)/m; L=[bo_mat(hop(x0,x1,y0,y1,.708,.740,t,r=.004,go=1,uv=1.,chia=.62))]
    for x in(x0+.05,x1-.05):
        for y in(y0+.07,y1-.07): L.append(thanh_vuong((x,y,.708),(x,y,0),.052,.052,t,r=.004,len_=(0,1,0),chia=.4))
    L+=[hop(x,x+.022,y0+.10,y1-.10,.62,.708,t,r=.003,go=1,uv=1.,chia=.6) for x in(x0+.05,x1-.072)]+[hop(x0+.08,x1-.08,y,y+.022,.62,.708,t,r=.003,go=0,uv=1.,chia=.6) for y in(y0+.05,y1-.072)]
    G=ghe_day()
    for x,y,g in((.84,-6.12,-86),(.84,-5.36,-93),(1.58,-6.98,-4),(2.46,-6.16,94),(2.46,-5.34,86),(1.66,-4.44,178)): L+=D(G,x,y,0,g)
    L+=D(nen_coc(),1.78,-5.55,.74)+[hop_tron(.30,.20,.018,.006,'go-dam',chia=.4).bien(dat(1.74,-5.52,.75,10))]; C.them('san-ban-an',L)
    binh=lambda:[xoay([(0,0),(.040,0),(.052,.03),(.050,.07),(.028,.105),(.030,.125),(.026,.125)],14,'thuy-tinh-ho',vat=.001,goc=70)]
    L=D(binh()+la_xoe(14,.30,.15,'canh2','la-cay',z=.09,nghieng=(4,46),seed=51),-1.63,-6.70,.385)+D(binh()+la_xoe(16,.34,.17,'canh2','la-cay',z=.09,nghieng=(4,46),seed=52),1.62,-5.28,.74); C.them('san-la-ban',L,loai='la')
def cay_coi(C):
    L=[]
    # cum nhieu than ben trai (khop hai than trong anh)
    A=[canh_cay([(-3.98,-4.42,-.10),(-4.02,-4.30,1.1),(-4.30,-4.10,2.3),(-4.62,-3.90,3.5),(-4.55,-3.75,4.5)],.125,.045),canh_cay([(-3.72,-4.38,-.10),(-3.72,-4.32,1.3),(-3.66,-4.05,2.6),(-3.55,-3.85,3.9),(-3.30,-3.75,4.8)],.105,.04),canh_cay([(-3.42,-4.25,-.10),(-3.22,-4.05,1.2),(-2.92,-3.80,2.6),(-2.62,-3.60,3.9)],.085,.030)]
    A+=[canh_cay([(-4.30,-4.10,2.3),(-5.0,-4.3,3.2),(-5.5,-4.4,4.1)],.05,.02,n=6),canh_cay([(-3.66,-4.05,2.6),(-3.2,-4.6,3.7),(-3.0,-4.9,4.5)],.045,.018,n=6)]
    A+=tan_la((-4.75,-3.9,4.9),(1.35,1.15,.85),58,.98,'canh2',61)+tan_la((-3.25,-4.0,5.05),(1.25,1.2,.80),54,.96,'canh2',62)+tan_la((-5.6,-4.5,4.35),(.8,.75,.55),28,.84,'canh2',63)
    C.them('cay-trai',A,loai='la')
    B=[canh_cay([(5.12,-2.10,-.10),(5.10,-2.08,.75),(5.18,-2.02,1.5),(5.42,-1.95,2.6),(5.75,-1.95,3.8),(5.85,-2.05,5.0)],.17,.055,n=9),canh_cay([(5.14,-2.05,1.35),(4.72,-1.98,2.35),(4.18,-2.05,3.25),(3.35,-2.15,3.72),(2.45,-2.2,3.70)],.080,.022,n=7),canh_cay([(5.42,-1.95,2.6),(6.2,-2.5,3.7),(6.7,-2.8,4.7)],.075,.028,n=7),canh_cay([(5.18,-2.02,1.6),(5.10,-2.7,2.9),(4.95,-3.2,4.1)],.065,.024,n=7)]
    B+=tan_la((5.9,-2.1,5.35),(1.6,1.4,1.05),78,1.05,'canh2',71)+tan_la((6.75,-2.85,4.95),(1.05,1.0,.75),38,.98,'canh2',72)+tan_la((4.75,-3.05,4.55),(1.1,1.0,.70),38,.96,'canh2',73)+tan_la((3.3,-2.2,3.85),(1.15,.55,.42),26,.70,'canh2',74)
    C.them('cay-phai',B,loai='la')
    S=[canh_cay([(2.30,-1.70,-.08),(2.28,-1.70,.7),(2.34,-1.68,1.4),(2.30,-1.62,2.2)],.045,.018,n=7)]+[canh_cay([(2.33,-1.68,1.35),(2.33+a,-1.68+b,2.1)],.022,.010,n=5) for a,b in((.42,.10),(-.40,-.12),(.05,-.42))]+tan_la((2.30,-1.68,2.35),(.90,.84,.82),60,.66,'canh2',81)
    # cay nho goc vuon phai: nen cho cua so van phong nhin ra
    S+=[canh_cay([(7.25,-6.05,-.08),(7.22,-6.05,.8),(7.30,-6.02,1.5),(7.24,-5.98,2.4)],.05,.018,n=7)]+[canh_cay([(7.28,-6.03,1.35),(7.28+a,-6.03+b,2.2)],.024,.010,n=5) for a,b in((.46,.12),(-.44,-.10),(.05,-.40))]+tan_la((7.25,-6.0,2.45),(1.0,.92,.80),62,.70,'canh2',82); C.them('cay-nho',S,loai='la')
    # luong cay trai va vuon phai
    P=[]
    for x,y,h,s in((-6.1,-2.5,1.55,91),(-7.7,-3.7,1.75,92),(-8.4,-2.3,1.45,93),(-5.0,-3.0,1.25,94)): P+=D(la_xoe(9,h*.78,h*.78*.375,'chuoi','la-cay',nghieng=(8,46),seed=s,cong=.12,cuong=h*.40),x,y,-.05)
    for x,y,d,s in((-4.75,-2.05,.42,95),(-6.9,-2.0,.46,96),(-4.55,-4.45,.40,97),(-7.1,-4.35,.44,98),(-8.55,-4.35,.42,99),(5.35,-6.7,.42,100),(8.45,-6.9,.46,101),(8.5,-1.15,.42,102)): P+=D(la_xoe(18,d,d*.24,'agave','la-non',nghieng=(8,72),seed=s,cong=0),x,y,-.05)
    for x,y,h,s in((-5.6,-2.15,.75,111),(-6.6,-3.35,.80,112),(-8.6,-3.2,.85,113),(-5.4,-4.1,.70,114),(5.45,-4.6,.80,115),(8.45,-5.4,.95,116),(8.5,-3.9,.85,117),(8.4,-2.4,1.0,118),(6.3,-6.95,.75,119),(7.5,-6.9,.85,120),(5.4,-3.3,.65,121)): P+=tan_la((x,y,h*.42),(h*.52,h*.52,h*.42),18,h*.64,['canh1','canh2'][s%2],s)
    for x,y,s in((8.55,-6.15,131),(8.6,-3.1,132)): P+=D([ong([(a*.10,b*.10,0),(a*.30,b*.30,2.2+.3*c)],[.018,.010],'cuong-la',n=5,nap=False) for a,b,c in((1,.2,0),(-.6,.8,1),(-.4,-.9,.5),(.3,.7,1.4),(.2,-.3,1.8))]+[q for a,b,c in((1,.2,0),(-.6,.8,1),(-.4,-.9,.5),(.3,.7,1.4),(.2,-.3,1.8)) for q in la_xoe(5,.75,.75,'tre','la-non',z=1.35+.3*c,r0=.2,nghieng=(18,70),seed=s+int(c*10),cong=.05)],x,y,-.05)
    C.them('cay-bui',P,loai='la')
    r=np.random.default_rng(3); R=[hon_da(x,y,-.06,s,i) for i,(x,y,s) in enumerate(((-4.35,-3.6,.20),(-4.72,-3.75,.13),(-5.9,-4.45,.17),(-6.25,-4.38,.11),(-7.7,-2.0,.19),(-8.05,-2.1,.12),(-3.62,-3.62,.12),(5.25,-1.35,.17),(5.5,-1.2,.11),(5.4,-5.5,.15),(8.55,-4.6,.16),(6.9,-7.05,.13)))]
    R+=[hop(x-.46,x+.46,y-.24,y+.24,-.05,.012,'da-buoc',r=.010,chia=.5,bo='-z') for x,y in((6.6,-1.05),(6.55,-1.75),(6.62,-2.45),(6.55,-3.15),(6.45,-3.85),(6.35,-4.55),(6.30,-5.25))]; C.them('da',R)
def den_san(C):
    L=[]
    for x,y,h in((-4.45,-4.62,(.35,.25,1)),(-3.10,-4.55,(-.35,.25,1)),(-6.2,-3.0,(.1,.3,1)),(4.72,-2.75,(.25,.45,1)),(5.75,-2.6,(-.35,.35,1)),(2.12,-1.95,(.1,.15,1)),(8.2,-3.0,(.2,0,1))): L+=den_chieu(x,y,-.05 if x!=2.12 else -.06,h)
    L+=[xoay([(0,0),(.045,0),(.048,.006),(.044,.010)],14,'thep-den',vat=.001).bien(dich(.68,-1.92,-.03)),xoay([(.044,.0085),(0,.0085)],14,'bong-am').bien(dich(.68,-1.92,-.03))]
    L+=[hop(-4.83,-4.67,-1.72,-1.60,1.92,2.14,'thep-den',r=.005,bo='+y'),hop(-4.81,-4.69,-1.70,-1.62,2.141,2.143,'bong-am',r=.0005),hop(-4.81,-4.69,-1.70,-1.62,1.917,1.919,'bong-am',r=.0005)]
    # cot thep dan day leo canh loi vao
    x0,x1,y0,y1=4.24,4.60,-1.42,-1.06; T='thep-den'
    for x in(x0,x1):
        for y in(y0,y1): L.append(hop(x-.022,x+.022,y-.022,y+.022,-.03,3.86,T,r=.003,chia=1.4,bo='-z'))
    zs=np.linspace(.25,3.80,7)
    for i,z in enumerate(zs):
        for a,b in(((x0,y0),(x1,y0)),((x0,y1),(x1,y1)),((x0,y0),(x0,y1)),((x1,y0),(x1,y1))): L.append(thanh((*a,z),(*b,z),.009,T,n=3,nap=False,chia=1.))
        if i: 
            for a,b in(((x0,y0),(x1,y0)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0)),((x1,y0),(x1,y1))): L.append(thanh((*(a if i%2 else b),zs[i-1]),(*(b if i%2 else a),z),.008,T,n=3,nap=False,chia=1.))
    # tru den thap trong vuon
    for x,y in((5.62,-4.0),(7.55,-2.1),(7.5,-5.6)): L+=[xoay([(.055,.008),(.032,.012),(.032,.40),(.05,.405)],9,T,goc=60).bien(dich(x,y,-.05)),xoay([(.030,.405),(.030,.455)],8,'bong-am',goc=80).bien(dich(x,y,-.05)),xoay([(.03,.455),(.075,.458),(.075,.470),(0,.480)],12,T,goc=60).bien(dich(x,y,-.05))]
    C.them('den-san',L)
def san(C): gian(C); ban_ghe_san(C); cay_coi(C); den_san(C)
