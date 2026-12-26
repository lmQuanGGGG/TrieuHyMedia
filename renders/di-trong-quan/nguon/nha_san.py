"""San truoc va vuon: gian thep, bo ghe, ban an, cay, da, den vuon."""
import numpy as np, math
from luoi import *
from do_dac import *
from be_mat_nha import o_uv,b_uv
from nha_vo import tx,ty,tz
def D(ds,x,y,z=0,goc=0): return bien(ds,dat(x,y,z,goc))
def tan_la(c,R,n,size,o='canh1',seed=1,m='la-cay',day=.35):
    """Tan la: cac the canh toa ra tu tam c trong khoi bau duc R."""
    r=np.random.default_rng(seed); L=[]; c=np.asarray(c,float);R=np.asarray(R,float)
    for i in range(n):
        ph=i*2.39996+r.uniform(-.3,.3); z=1-2*(i+.5)/n; q=math.sqrt(max(0,1-z*z)); d=np.array([q*math.cos(ph),q*math.sin(ph),z]); k=r.uniform(day,1.)**.6; p=c+d*R*k*.72; h=chuan(d*np.array([1,1,.55])+np.array([0,0,.42])+r.normal(0,.22,3)); s=size*r.uniform(.78,1.2); x=chuan(np.cross(h,r.normal(0,1,3))); L.append(the_la(p-h*s*.35,h,np.cross(x,h),s,s,o_uv(o),m,cong=r.uniform(-.06,.10)))
    return L
def canh_cay(P,r0,r1,m='vo-cay',n=8,k=4,uv=.55): Q=muot(P,k); return ong(Q,np.linspace(r0,r1,len(Q)),m,n=n,uv=uv,nap=False)
def hon_da(x,y,z,s,seed,m='da-cuoi'):
    r=np.random.default_rng(seed); a=r.uniform(.8,1.25,3)*s*np.array([1,1,.62]); w=r.normal(0,1,(4,3)); V=[];N=[]; nu,nv=8,5; P=np.zeros((nv+1,nu+1,3))
    for j in range(nv+1):
        for i in range(nu+1): t=math.pi*j/nv;p=2*math.pi*(i%nu)/nu; d=np.array([math.sin(t)*math.cos(p),math.sin(t)*math.sin(p),math.cos(t)]); k=1+.10*sum(math.sin(2.3*(d@q)+qq) for qq,q in enumerate(w))/1.6; P[j,i]=d*a*k
    F=P.reshape(-1,3); T=luoi_o(nu,nv); g=np.cross(F[T[:,1]]-F[T[:,0]],F[T[:,2]]-F[T[:,0]]); nn=np.zeros_like(F); 
    for q in range(3): np.add.at(nn,T[:,q],g)
    G=nn.reshape(nv+1,nu+1,3); G[:,0]+=G[:,-1]; G[:,-1]=G[:,0]; G[0]=G[0].sum(0); G[-1]=G[-1].sum(0); nn=G.reshape(-1,3); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); nn*=np.where((nn*F).sum(1,keepdims=True)<0,-1,1)
    return Phan(F+np.array([x,y,z+a[2]*.35]),nn,F[:,:2]/.6,sua_chieu(F,nn,T),m)
def bong_den(x,y,z,day=.0):
    """Bong soi dot nho treo day."""
    L=[xoay([(0,0),(.018,.006),(.027,.026),(.024,.046),(.013,.066)],8,'bong-am',goc=80).bien(dich(x,y,z)),xoay([(.014,.062),(.015,.066),(.015,.100),(.006,.108),(0,.108)],7,'thep-den',vat=.001).bien(dich(x,y,z))]
    if day>0: L.append(ong([(x,y,z+.105),(x,y,z+.105+day)],.003,'thep-den',n=3,nap=False))
    return L
BONG=[]        # vi tri bong de dat den
def day_bong(P,n,ha=.10,lech=.5):
    """Day dien vong giua hai dau voi n bong."""
    a,b=np.array(P[0],float),np.array(P[1],float); L=[]; T=np.linspace(0,1,n*2+1); Q=[a+(b-a)*t-np.array([0,0,ha*4*t*(1-t)]) for t in T]; L.append(ong(Q,.0045,'thep-den',n=3,nap=False))
    for i in range(n): t=(i+lech)/n; q=a+(b-a)*t-np.array([0,0,ha*4*t*(1-t)]); L+=bong_den(q[0],q[1],q[2]-.105); BONG.append((q[0],q[1],q[2]-.075))
    return L
LONG_DEN=[(-2.75,-7.36),(1.41,-7.36),(-2.75,-10.2),(1.41,-10.2)]
CHIEU=[(-4.45,-4.62,(.12,.30,1),150),(-3.10,-4.55,(-.18,.30,1),130),(-5.6,-3.0,(.05,.25,1),70),(4.98,-2.75,(.22,.42,1),170),(5.55,-2.6,(-.10,.35,1),170),(2.12,-1.95,(.10,.16,1),60),(8.6,-3.0,(.12,0,1),80),(-5.0,-7.2,(-.35,.2,1),90),(-5.0,-9.8,(-.35,.2,1),90),(8.6,-6.0,(.2,0,1),90),(8.6,-9.0,(.2,0,1),90)]
def den_chieu(x,y,z,huong,m='thep-den'):
    """Den hat cay cam dat."""
    d=chuan(huong); zt=np.array([0,0,1.]); ax=np.cross(zt,d); s=np.linalg.norm(ax); a=math.atan2(s,d[2]); u=ax/s if s>1e-6 else np.array([1.,0,0]); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); R=np.eye(4); R[:3,:3]=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
    return [ong([(x,y,z),(x,y,z+.10)],.008,m,n=5,nap=False)]+[p.bien(dich(x,y,z+.11)@R) for p in(xoay([(0,-.05),(.034,-.05),(.040,-.04),(.042,.055),(.036,.055),(.034,.04)],12,m,vat=.002),xoay([(.034,.040),(0,.040)],12,'bong-am'))]
def gian(C):
    """Gian go lop tam mo, keo ra Y=-11."""
    G='go-gian'; k=dict(r=.006,chia=.55,uv=1.1,go=0); L=[]; YD=(-11.0,-9.68,-8.36,-7.0,-5.64)
    for y in YD: L.append(hop(-5.75,3.10,y-.06,y+.06,3.32,3.58,G,**k))
    for x in(-4.60,-3.0,-1.70): L.append(hop(x-.055,x+.055,-5.58,-1.92,3.36,3.54,G,r=.006,chia=.55,uv=1.1,go=1))
    for x,y in((2.98,-5.64),(2.98,-8.36),(2.98,-11.0),(-5.62,-11.),(-5.62,-8.36),(-5.62,-5.64)): L+=[hop(x-.075,x+.075,y-.075,y+.075,.012,3.32,G,r=.006,chia=.45,uv=1.1,go=2),hop(x-.12,x+.12,y-.12,y+.12,0,.014,'thep-den',r=.003)]
    n=13
    for i in range(n+1): x=-5.66+i*(8.66/n); L.append(hop(x-.03,x+.03,-11.5,-5.45,3.58,3.66,G,r=.004,chia=.66,uv=1.1,go=1))
    for y in(-5.05,-4.5,-3.95,-3.4,-2.85,-2.3): L.append(hop(-4.72,-1.58,y-.028,y+.028,3.54,3.61,G,r=.004,chia=.66,uv=1.1,go=0))
    C.them('gian-go',L)
    P=[]
    for i in range(8): a,b=-5.76+i*1.11,-5.76+(i+1)*1.11-.03; P.append(Phan([(a,-11.6,3.672),(b,-11.6,3.672),(b,-5.42,3.672),(a,-5.42,3.672)],[(0,0,-1)]*4,None,[(0,2,1),(0,3,2)],'tam-mo'))
    for i in range(3): a,b=-5.30+i*1.10,-5.30+(i+1)*1.10-.03; P.append(Phan([(-4.76,a,3.625),(-1.54,a,3.625),(-1.54,b,3.625),(-4.76,b,3.625)],[(0,0,-1)]*4,None,[(0,2,1),(0,3,2)],'tam-mo'))
    C.them('tam-lop',P)
    L=[]
    for x in(-5.12,-3.35,-.65,1.62): L+=day_bong([(x,-11.3,3.50),(x,-5.72,3.50)],7,.05)
    for x in(-3.80,-2.35): L+=day_bong([(x,-5.52,3.42),(x,-1.98,3.36)],5,.07)
    L+=day_bong([(2.98,-5.60,3.40),(4.42,-1.36,3.70)],6,.30)+day_bong([(4.42,-1.10,3.70),(1.20,-1.86,3.30)],5,.24)
    for x,y in LONG_DEN: L+=D(den_long_sat(3.05,3.58),x,y)
    L+=D(den_chao(2.44,.165,3.36),-1.70,-3.6); C.them('day-den',L)
def ban_ghe_san(C):
    t='go-teak'; L=D(sofa_san(2.32),-2.12,-5.60,0,180)
    # ban tra: mat nam van, ke duoi, chan nghieng
    x0,x1,y0,y1=-2.31,-1.27,-7.0,-6.32; m=5; b=(y1-y0-.02)/m; B=[hop(x0,x1,y0+i*b+.006,y0+(i+1)*b,.355,.385,t,r=.004,go=0,uv=1.,chia=.35) for i in range(m)]+[hop(x0+.03,x1-.03,y,y+.022,.300,.355,t,r=.003,go=0,uv=1.,chia=.6) for y in(y0+.03,y1-.055)]+[hop(x,x+.022,y0+.05,y1-.05,.300,.355,t,r=.003,go=1,uv=1.,chia=.6) for x in(x0+.03,x1-.052)]
    for sx,x in((-1,x0+.05),(1,x1-.05)):
        for sy,y in((-1,y0+.05),(1,y1-.05)): B.append(thanh_vuong((x,y,.355),(x+sx*.025,y+sy*.02,0),.042,.042,t,r=.004,len_=(0,1,0),chia=.4))
    B+=[hop(x0+.03,x1-.03,y0+.05+i*.118,y0+.155+i*.118,.085,.105,t,r=.003,go=0,uv=1.,chia=.6) for i in range(5)]; L+=B
    L+=D(sach('sach1',.17,.23,.02),-1.96,-6.76,.385,78)+D(sach('sach2',.17,.23,.02),-1.74,-6.74,.385,96)+D(nen_coc(),-1.72,-6.50,.385)
    for x,y,g in((-2.98,-6.62,-78),(-.68,-6.66,72)): L+=D(ghe_banh_day(),x,y,0,g)
    C.them('san-sofa',L)
    x0,x1,y0,y1=1.12,2.20,-6.60,-4.70; m=6; b=(x1-x0)/m; L=[hop(x0+i*b+.003,x0+(i+1)*b-.003,y0,y1,.708,.740,t,r=.004,go=1,uv=1.,chia=.32) for i in range(m)]
    for x in(x0+.05,x1-.05):
        for y in(y0+.07,y1-.07): L.append(hop(x-.032,x+.032,y-.032,y+.032,0,.708,t,r=.004,go=2,uv=1.,chia=.4))
    L+=[hop(x,x+.022,y0+.10,y1-.10,.62,.708,t,r=.003,go=1,uv=1.,chia=.6) for x in(x0+.05,x1-.072)]+[hop(x0+.08,x1-.08,y,y+.022,.62,.708,t,r=.003,go=0,uv=1.,chia=.6) for y in(y0+.05,y1-.072)]
    G=ghe_day()
    for x,y,g in((.84,-6.12,-86),(.84,-5.36,-93),(1.58,-6.98,-4),(2.46,-6.16,94),(2.46,-5.34,86),(1.66,-4.44,178)): L+=D(G,x,y,0,g)
    L+=D(nen_coc(),1.78,-5.55,.74)+[hop_tron(.30,.20,.018,.006,'go-dam',chia=.4).bien(dat(1.74,-5.52,.75,10))]; C.them('san-ban-an',L)
    binh=lambda:[xoay([(0,0),(.040,0),(.052,.03),(.050,.07),(.028,.105),(.030,.125),(.026,.125)],14,'thuy-tinh-ho',vat=.001,goc=70)]
    L=D(binh()+la_xoe(14,.30,.15,'canh2','la-cay',z=.09,nghieng=(4,46),seed=51),-1.50,-6.62,.385)+D(binh()+la_xoe(16,.34,.17,'canh2','la-cay',z=.09,nghieng=(4,46),seed=52),1.62,-5.28,.74); C.them('san-la-ban',L,loai='la')
def cay_coi(C):
    L=[]
    # cum nhieu than ben trai (khop hai than trong anh)
    A=[canh_cay([(-3.98,-4.42,-.10),(-4.02,-4.30,1.1),(-4.30,-4.10,2.3),(-4.62,-3.90,3.5),(-4.55,-3.75,4.5)],.125,.045),canh_cay([(-3.72,-4.38,-.10),(-3.72,-4.32,1.3),(-3.66,-4.05,2.6),(-3.55,-3.85,3.9),(-3.30,-3.75,4.8)],.105,.04),canh_cay([(-3.42,-4.25,-.10),(-3.22,-4.05,1.2),(-2.92,-3.80,2.6),(-2.62,-3.60,3.9)],.085,.030)]
    A+=[canh_cay([(-4.30,-4.10,2.3),(-5.0,-4.3,3.2),(-5.5,-4.4,4.1)],.05,.02,n=6),canh_cay([(-3.66,-4.05,2.6),(-3.2,-4.6,3.7),(-3.0,-4.9,4.5)],.045,.018,n=6)]
    A+=tan_la((-4.75,-3.9,4.9),(1.35,1.15,.85),34,.92,'canh1',61)+tan_la((-3.25,-4.0,5.05),(1.25,1.2,.80),32,.90,'canh2',62)+tan_la((-5.6,-4.5,4.35),(.8,.75,.55),16,.78,'canh1',63)
    C.them('cay-trai',A,loai='la')
    B=[canh_cay([(5.12,-2.10,-.10),(5.10,-2.08,.75),(5.18,-2.02,1.5),(5.42,-1.95,2.6),(5.75,-1.95,3.8),(5.85,-2.05,5.0)],.17,.055,n=9),canh_cay([(5.14,-2.05,1.35),(4.72,-1.98,2.35),(4.18,-2.05,3.25),(3.35,-2.15,3.72),(2.45,-2.2,3.70)],.080,.022,n=7),canh_cay([(5.42,-1.95,2.6),(6.2,-2.5,3.7),(6.7,-2.8,4.7)],.075,.028,n=7),canh_cay([(5.18,-2.02,1.6),(5.10,-2.7,2.9),(4.95,-3.2,4.1)],.065,.024,n=7)]
    B+=tan_la((5.9,-2.1,5.35),(1.6,1.4,1.05),44,1.0,'canh1',71)+tan_la((6.75,-2.85,4.95),(1.05,1.0,.75),22,.92,'canh2',72)+tan_la((4.75,-3.05,4.55),(1.1,1.0,.70),22,.90,'canh1',73)+tan_la((3.3,-2.2,3.85),(1.15,.55,.42),15,.70,'canh2',74)
    C.them('cay-phai',B,loai='la')
    S=[canh_cay([(2.30,-1.70,-.08),(2.28,-1.70,.7),(2.34,-1.68,1.4),(2.30,-1.62,2.2)],.045,.018,n=7)]+[canh_cay([(2.33,-1.68,1.35),(2.33+a,-1.68+b,2.1)],.022,.010,n=5) for a,b in((.42,.10),(-.40,-.12),(.05,-.42))]+tan_la((2.30,-1.68,2.35),(.88,.82,.80),38,.62,'canh2',81); C.them('cay-nho',S,loai='la')
    # luong cay trai va vuon phai
    P=[]
    for x,y,h,s in((-6.1,-2.5,1.55,91),(-7.7,-3.7,1.75,92),(-8.4,-2.3,1.45,93),(-5.0,-3.0,1.25,94)): P+=D(la_xoe(9,h*.78,h*.78*.375,'chuoi','la-cay',nghieng=(8,46),seed=s,cong=.12,cuong=h*.40),x,y,-.05)
    for x,y,d,s in((-4.75,-2.05,.42,95),(-6.9,-2.0,.46,96),(-4.55,-4.45,.40,97),(-7.1,-4.35,.44,98),(-8.55,-4.35,.42,99),(5.35,-6.7,.42,100),(8.45,-6.9,.46,101),(8.5,-1.15,.42,102)): P+=D(la_xoe(18,d,d*.24,'agave','la-non',nghieng=(8,72),seed=s,cong=.14),x,y,-.05)
    for x,y,h,s in((-5.6,-2.15,.75,111),(-6.6,-3.35,.80,112),(-8.6,-3.2,.85,113),(-5.4,-4.1,.70,114),(5.45,-4.6,.80,115),(8.45,-5.4,.95,116),(8.5,-3.9,.85,117),(8.4,-2.4,1.0,118),(6.3,-6.95,.75,119),(7.5,-6.9,.85,120),(5.4,-3.3,.65,121)): P+=tan_la((x,y,h*.42),(h*.52,h*.52,h*.42),13,h*.62,['canh1','canh2'][s%2],s)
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
        for y in(y0,y1): L.append(hop(x-.022,x+.022,y-.022,y+.022,-.03,3.86,T,r=.003,chia=.8))
    zs=np.linspace(.25,3.80,8)
    for i,z in enumerate(zs):
        for a,b in(((x0,y0),(x1,y0)),((x0,y1),(x1,y1)),((x0,y0),(x0,y1)),((x1,y0),(x1,y1))): L.append(thanh((*a,z),(*b,z),.009,T,n=4,nap=False,chia=1.))
        if i: 
            for a,b in(((x0,y0),(x1,y0)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0)),((x1,y0),(x1,y1))): L.append(thanh((*(a if i%2 else b),zs[i-1]),(*(b if i%2 else a),z),.008,T,n=4,nap=False,chia=1.))
    # tru den thap trong vuon
    for x,y in((5.3,-4.0),(5.3,-7.0)): L+=[xoay([(0,0),(.055,0),(.055,.008),(.032,.012),(.032,.40),(.05,.405)],14,T,vat=.002).bien(dich(x,y,-.05)),xoay([(.030,.405),(.030,.455)],12,'bong-am',goc=80).bien(dich(x,y,-.05)),xoay([(.03,.455),(.075,.458),(.075,.470),(0,.480)],14,T,vat=.002).bien(dich(x,y,-.05))]
    C.them('den-san',L)
def san(C): gian(C); ban_ghe_san(C); cay_coi(C); den_san(C)
