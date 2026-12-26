"""Thu vien do dac cua nha Hy Garden. Quy uoc: mon dat o goc toa do, mat truoc huong +Y, chan o z=0, don vi met."""
import numpy as np, math
from luoi import *
from be_mat_nha import o_uv, b_uv
def nsp(P,v):
    """Noi suy Catmull-Rom qua cac hang cua P tai v trong 0..1."""
    P=np.asarray(P,float); n=len(P)-1; x=min(max(v,0),1)*n; i=min(int(x),n-1); t=x-i; p1,p2=P[i],P[i+1]; p0=P[i-1] if i else 2*p1-p2; p3=P[i+2] if i+2<=n else 2*p2-p1
    return .5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)
def chan_xien(ds,z,m,r=.010,r2=.007,n=5):
    """Chan ghe manh: ds = [(x tren,y tren,x duoi,y duoi)]."""
    return [ong([(a,b,z),(c,d,0)],[r,r2],m,n=n) for a,b,c,d in ds]
def tam_anh(P,U4,m,nu=1,nv=1):
    """Tu giac P (4 goc nguoc chieu kim dong ho, goc dau la trai duoi) dan o anh U4=(u0,v0,u1,v1)."""
    P=np.asarray(P,float); V=[];U=[]
    for j in range(nv+1):
        for i in range(nu+1): s,t=i/nu,j/nv; V.append((P[0]*(1-s)+P[1]*s)*(1-t)+(P[3]*(1-s)+P[2]*s)*t); U.append((U4[0]+(U4[2]-U4[0])*s,U4[1]+(U4[3]-U4[1])*t))
    V=np.array(V); n=chuan(np.cross(P[1]-P[0],P[3]-P[0])); N=np.tile(n,(len(V),1)); return Phan(V,N,U,sua_chieu(V,N,luoi_o(nu,nv)),m)
def lap_o(P,o,nu,nv,m):
    """Phu tu giac P bang nu x nv lan lap mot o trong bang anh (may, day dan)."""
    P=np.asarray(P,float); L=[]
    g=lambda s,t:(P[0]*(1-s)+P[1]*s)*(1-t)+(P[3]*(1-s)+P[2]*s)*t
    for j in range(nv):
        for i in range(nu): L.append(tam_anh([g(i/nu,j/nv),g((i+1)/nu,j/nv),g((i+1)/nu,(j+1)/nv),g(i/nu,(j+1)/nv)],o_uv(o),m))
    return L
# ------------------------------------------------ ghe
def ghe_vo(m,mc='thep-den',m2=None):
    """Ghe vo boc nem cua quan, chan thep manh."""
    pr=np.array([(.232,.438,.196),(.17,.462,.226),(.03,.442,.238),(-.12,.436,.240),(-.205,.475,.240),(-.248,.580,.238),(-.264,.700,.226),(-.270,.815,.186)])
    def f(u,v):
        y,z,w=nsp(pr,v); s=2*u-1; b=min(1,max(0,(v-.50)/.18)); return (w*s*(1+.02*b),y+.105*b*s*s-.02*(1-b)*s**4*(1 if v<.15 else 0),z+(1-b)*.040*s*s-(.045*s**4 if v>.93 else 0))
    L=vo_day(f,6,9,lambda a,b:.040*(1-.35*abs(2*a-1)**3),m,uv=.5,m2=m2)
    return L+chan_xien([(-.15,.14,-.205,.205),(.15,.14,.205,.205),(-.15,-.13,-.205,-.225),(.15,-.13,.205,-.225)],.435,mc)+[ong([(-.15,.14,.425),(-.15,-.13,.415),(.15,-.13,.415),(.15,.14,.425)],.007,mc,n=4,kin=True)]
def sao(n,r,m,z=.075,banh=None,ho=.03,goc=0,m2=None):
    """Chan xoay hinh sao n canh, co banh xe neu banh."""
    L=[]
    for k in range(n):
        a=math.radians(goc+k*360/n); c,s=math.cos(a),math.sin(a); L.append(ong([(c*.02,s*.02,z+ho),(c*r*.55,s*r*.55,z+ho*.55),(c*r,s*r,z)],[.019,.015,.011],m,n=5))
        if banh: L.append(xoay([(0,-.012),(.024,-.012),(.027,0),(.024,.012),(0,.012)],8,m2 or 'nhua-den',vat=.002,goc=50).bien(dich(c*r,s*r,.028)@quay('z',goc+k*360/n+40)@quay('x',90))); L.append(ong([(c*r,s*r,z),(c*r,s*r,.035)],.008,m2 or 'nhua-den',n=4,nap=False))
        else: L.append(xoay([(.014,0),(.014,.012),(0,.012)],6,m2 or m,vat=.002).bien(dich(c*r,s*r,0))); L.append(ong([(c*r,s*r,z),(c*r,s*r,.01)],.008,m,n=4,nap=False))
    return L
def ghe_xoay(ml='luoi-xam',mk='nhua-xam',mn='vai-xam'):
    """Ghe lam viec lung luoi, tay ghe, nam banh xe."""
    L=[hop_tron(.47,.45,.070,.030,mn,seg=1,phong=.010,uv=.5,chia=.3).bien(dich(0,.02,.475)),hop(-.10,.10,-.10,.12,.405,.442,mk,r=.006,chia=.5)]
    pr=np.array([(-.215,.555,.185),(-.250,.66,.215),(-.262,.78,.225),(-.285,.90,.218),(-.318,1.005,.165)])
    def f(u,v): y,z,w=nsp(pr,v); s=2*u-1; return (w*s,y+.065*s*s,z-(.030*s**4 if v>.9 else 0)+(.02*s**4 if v<.05 else 0))
    L+=vo_day(f,5,6,.016,ml,uv=.5)
    L.append(ong(muot([(0,-.05,.425),(0,-.24,.43),(0,-.285,.55),(0,-.285,.74)],3),[.020]*4+[.018]*4+[.013]*2,mk,n=5))
    for s in(-1,1): L.append(ong([(s*.21,.0,.43),(s*.268,-.01,.47),(s*.272,-.02,.655)],.012,mk,n=5)); L.append(hop_tron(.065,.24,.026,.011,mk,seg=1,chia=.3).bien(dich(s*.268,.02,.668)))
    return L+[ong([(0,0,.10),(0,0,.41)],[.026,.020],mk,n=8,nap=False)]+sao(5,.29,mk,z=.078,banh=True,goc=18)
def ghe_bau(m,mc='thep-den',w=.31,cao=.415,tay=.235,chan='sao4',sang=1.):
    """Ghe bau boc vai: thanh om tron, tay thap dan ra truoc."""
    am=128
    def f(u,v):
        a=(2*u-1); g=math.radians(a*am); q=abs(a); h=cao-(cao-tay)*(1-(1-min(1,max(0,(q-.30)/.42)))**2)*(1 if q>.3 else 0); r=w*(.86+.17*v+.02*math.cos(2*g)); x=r*math.sin(g)*1.03; y=-r*math.cos(g)*(1.0 if q<.6 else 1.0); return (x,y-.055*v*max(0,math.cos(g)),.405+h*v-.012*(1 if v>.99 else 0)*q)
    L=vo_day(f,16,4,lambda a,b:.050*(.72+.28*(1-b)),m,uv=.5,lat=True)
    L.append(xoay([(0,.335),(.10,.340),(w*.70,.362),(w*.845,.412)],16,m,goc=80,uv=.5)); L.append(xoay([(w*.80,.400),(w*.80,.452),(w*.66,.476),(w*.33,.484),(0,.486)],16,m,goc=60,uv=.5))
    if chan=='sao4': L+=[ong([(0,0,.09),(0,0,.345)],[.026,.024],mc,n=8,nap=False)]+sao(4,.30,mc,z=.040,ho=.055,goc=45)
    elif chan=='sao5': L+=[ong([(0,0,.10),(0,0,.345)],[.026,.022],mc,n=8,nap=False)]+sao(5,.29,mc,z=.078,banh=True,goc=10)
    return L
def ghe_banh(m,mg='go-dam'):
    """Ghe banh khung go boc vai xanh o liu o tang tren."""
    L=ghe_bau(m,w=.345,cao=.40,tay=.205,chan=''); L=[p.bien(dich(0,0,-.045)) for p in L]
    L.append(goi_tua(.40,.24,.11,m).bien(dich(0,-.17,.565)@quay('x',14)@quay('z',180)))
    L.append(ong(muot([(.34*math.sin(math.radians(a))*1.06,-.34*math.cos(math.radians(a))*1.06-.01,.355) for a in range(-126,127,28)],2),.013,mg,n=5))
    return L+chan_xien([(-.26,.20,-.30,.26),(.26,.20,.30,.26),(-.22,-.24,-.25,-.31),(.22,-.24,.25,-.31)],.36,mg,r=.017,r2=.011,n=6)
def khung_bo(w,h,r,seg=3): return bo_goc(w,h,r,seg)
def ghe_may(mg='go-nau',mn='vai-be',tay=True):
    """Ghe go lung may dan."""
    L=[dun(bo_goc(.48,.46,.07,3),.405,.442,mg,vat=.004,uv=1.,bo='').bien(dich(0,.0,0)),hop_tron(.44,.42,.050,.022,mn,seg=1,phong=.012,chia=.3).bien(dich(0,.0,.462))]
    K=khung_bo(.47,.27,.09,3); M=dich(0,-.245,.735)@quay('x',9)
    P=np.stack([K[:,0],-.05*np.cos(K[:,0]/.235*math.pi/2)+.03,K[:,1]],1); P=(P@M[:3,:3].T)+M[:3,3]; L.append(ong(P,.0125,mg,n=5,kin=True))
    n=4
    for i in range(n):
        x0,x1=-.225+.45*i/n,-.225+.45*(i+1)/n; g=lambda x:-.05*math.cos(x/.235*math.pi/2)+.03; h0,h1=[.126-(.05 if abs(x)>.2 else 0) for x in(x0,x1)]; u0,v0,u1,v1=o_uv('may'); Q=np.array([(x0,g(x0),-h0),(x1,g(x1),-h1),(x1,g(x1),h1),(x0,g(x0),h0)])@M[:3,:3].T+M[:3,3]; q=tam_anh(Q,(u0+(u1-u0)*(i%2)*.5,v0,u0+(u1-u0)*(.5+(i%2)*.5),v1),'dan-may'); L.append(q)
    for s in(-1,1):
        L.append(ong(muot([(s*.205,-.225,.02),(s*.205,-.215,.40),(s*.21,-.250,.62)],2),[.012,.014,.016,.015,.013],mg,n=5)); L.append(ong([(s*.205,.195,.43),(s*.215,.215,0)],[.017,.011],mg,n=6))
        if tay: L.append(ong(muot([(s*.232,-.262,.70),(s*.275,-.12,.665),(s*.272,.08,.645),(s*.235,.185,.60),(s*.212,.195,.43)],2),.0125,mg,n=5))
    return L
def ghe_dau(mg='go-nau',mc='thep-den'):
    """Ghe quay cao."""
    L=[dun(bo_goc(.36,.36,.10,4),.715,.742,mg,vat=.005,uv=.8)]
    pr=np.array([(-.165,.90,.150),(-.178,.97,.175),(-.190,1.05,.170)])
    def f(u,v): y,z,w=nsp(pr,v); s=2*u-1; return (w*s,y+.045*s*s,z-.012*s**4*(1 if v>.9 else -1 if v<.1 else 0))
    L+=vo_day(f,5,3,.014,mg,uv=.8)
    for s in(-1,1): L.append(ong(muot([(s*.125,.135,.715),(s*.165,.205,0)],1),.0085,mc,n=5)); L.append(ong(muot([(s*.165,-.215,0),(s*.13,-.150,.70),(s*.118,-.172,.98)],3),.0085,mc,n=5))
    a=[(.147,.172,.30),(-.147,.172,.30),(-.150,-.186,.30),(.150,-.186,.30)]; L.append(ong(a,.007,mc,n=4,kin=True)); return L
def ghe_day(mg='go-teak',mn='vai-kem',goi=True):
    """Ghe an ngoai san: khung go teak, lung va tay quan day."""
    L=[hop(-.235,.235,-.21,.225,.385,.420,mg,r=.006,chia=.3,uv=1.),hop_tron(.45,.42,.065,.028,mn,seg=1,phong=.012,chia=.3).bien(dich(0,.0,.452))]
    T=[(.262,.20,.615),(.272,.02,.655),(.252,-.15,.715),(.15,-.262,.765),(0,-.285,.778),(-.15,-.262,.765),(-.252,-.15,.715),(-.272,.02,.655),(-.262,.20,.615)]; Tm=muot(T,2); L.append(ong(Tm,.0145,mg,n=5))
    D=[(x*.93,y*.93+.005,.425) for x,y,z in T]; Dm=muot(D,2); u0,v0,u1,v1=o_uv('day')
    for i in range(1,len(Tm)-2): a=(i%2)*.5; L.append(tam_anh([Dm[i],Dm[i+1],Tm[i+1],Tm[i]],(u0+(u1-u0)*a,v0,u0+(u1-u0)*(a+.5),v1),'day-dan'))
    for s in(-1,1): L.append(ong([(s*.262,.20,.615),(s*.222,.205,.40),(s*.232,.235,0)],[.015,.017,.011],mg,n=6)); L.append(ong([(s*.20,-.245,.755),(s*.205,-.225,.40),(s*.225,-.285,0)],[.012,.016,.011],mg,n=6))
    if goi: L.append(goi_tua(.40,.36,.13,mn,k=5).bien(dich(0,-.17,.625)@quay('x',13)@quay('z',180)))
    return L
def ghe_banh_day(mg='go-teak',mn='vai-kem'):
    """Ghe banh ngoai san: khung go, thanh day dan, nem kem day."""
    L=[hop(-.33,.33,-.29,.31,.235,.275,mg,r=.007,chia=.35),hop_tron(.60,.60,.13,.045,mn,seg=1,phong=.014,chia=.3).bien(dich(0,.02,.34)),goi_tua(.56,.50,.19,mn).bien(dich(0,-.20,.62)@quay('x',16)@quay('z',180))]
    T=[(.36,.29,.555),(.372,.02,.585),(.345,-.20,.65),(.20,-.345,.735),(0,-.375,.755),(-.20,-.345,.735),(-.345,-.20,.65),(-.372,.02,.585),(-.36,.29,.555)]; Tm=muot(T,2); L.append(ong(Tm,.018,mg,n=6)); Dm=muot([(x*.93,y*.93,.262) for x,y,z in T],2); u0,v0,u1,v1=o_uv('day')
    for i in range(1,len(Tm)-2): a=(i%2)*.5; L.append(tam_anh([Dm[i],Dm[i+1],Tm[i+1],Tm[i]],(u0+(u1-u0)*a,v0,u0+(u1-u0)*(a+.5),v1),'day-dan'))
    for s in(-1,1): L.append(ong([(s*.36,.29,.555),(s*.335,.29,.25),(s*.35,.33,0)],[.018,.021,.014],mg,n=6)); L.append(ong([(s*.27,-.32,.71),(s*.28,-.29,.25),(s*.30,-.36,0)],[.015,.020,.014],mg,n=6))
    return L
def sofa_san(w=2.32,mg='go-teak',mn='vai-kem',n=6):
    """Sofa kem ngoai san: khung go, mot nem dai, sau goi lung."""
    h=w/2; L=[hop(-h,h,-.36,.37,.20,.255,mg,r=.007,uv=1.,go=0),hop_tron(w-.18,.70,.155,.05,mn,seg=1,phong=.014).bien(dich(0,.02,.330))]
    for s in(-1,1):
        L.append(ong([(s*(h-.02),.35,.60),(s*(h-.03),.345,0)],[.024,.018],mg,n=6)); L.append(ong([(s*(h-.02),-.35,.66),(s*(h-.03),-.35,0)],[.022,.018],mg,n=6)); L.append(hop(s*h,s*(h-.075),-.37,.385,.590,.622,mg,r=.009,go=1,uv=1.))
    for z in(.40,.55): L.append(hop(-h+.02,h-.02,-.375,-.345,z,z+.05,mg,r=.005,go=0,uv=1.))
    r=np.random.default_rng(4); q=(w-.24)/(n-.6)
    for i in range(n): x=-h+.12+q*(.35+i*.9)+.02; L.append(goi_tua(.50+(.04 if i%2 else 0),.46,.17,mn).bien(dich(min(x,h-.36),-.17+(.13 if i in(1,4) else .0),.62-(.03 if i in(1,4) else 0))@quay('x',15+r.uniform(-3,6))@quay('y',r.uniform(-9,9))@quay('z',180+r.uniform(-9,9))))
    return L
def sofa_cong(m='vai-o-liu-sang'):
    """Sofa cong o van phong; tam cung tai goc, lung o phia -Y."""
    Ro,Ri=1.10,.36; a0,a1=270-59,270+59; L=[]
    ngoi=[(Ri+.03,.12),(Ri,.17),(Ri,.36),(Ri+.035,.405),(Ri+.10,.425),(.62,.432),(.86,.428)]; lung=[(.80,.40),(.805,.62),(.83,.74),(.88,.795),(.95,.815),(1.02,.80),(1.075,.74),(1.095,.60),(1.10,.30),(1.07,.12)]
    L.append(xoay(ngoi,13,m,goc=70,uv=.5,cung=(a0,a1))); L.append(xoay(lung,13,m,goc=70,uv=.5,cung=(a0,a1)))
    for a,s in((a0,-1),(a1,1)):
        g=math.radians(a); t=np.array([-math.sin(g),math.cos(g),0])*s; e=np.array([math.cos(g),math.sin(g),0]); P=np.array([(r,z) for r,z in ngoi+lung]); c=np.array([.76,.33]); V=[e*c[0]+np.array([0,0,c[1]])+t*.055]+[e*r+np.array([0,0,z]) for r,z in P]; V=np.array(V); N=np.array([t]+[chuan(t+(e*(r-c[0])+np.array([0,0,z-c[1]]))*1.2) for r,z in P]); K=len(P); T=[(0,1+i,1+(i+1)%K) for i in range(K)]; L.append(Phan(V,N,V[:,1:]/.5,sua_chieu(V,N,np.array(T)),m))
    for a in(218,248,292,322):
        for r in(.46,.98): g=math.radians(a); L.append(ong([(r*math.cos(g),r*math.sin(g),.13),(r*math.cos(g),r*math.sin(g),0)],[.018,.013],'go-dam',n=6))
    L.append(goi_tua(.42,.40,.14,'vai-den-o').bien(dich(-.60,-.50,.60)@quay('z',-38)@quay('x',16)@quay('z',180))); L.append(goi_tua(.42,.38,.14,'vai-cam').bien(dich(.50,-.58,.60)@quay('z',30)@quay('x',16)@quay('y',8)@quay('z',180)))
    return L
# ------------------------------------------------ ban
def mat_tron(r,z0,z1,m,n=26,uv=1.): return xoay([(0,z0),(r-.012,z0),(r,z0+.012),(r,z1),(r*.55,z1),(0,z1)],n,m,vat=.003,goc=25,uv=uv)
def ban_tron(r=.42,h=.745,m='go-soi',mc='thep-den'):
    return [mat_tron(r,h-.032,h,m),xoay([(0,0),(r*.64,0),(r*.64,.012),(r*.60,.020),(.05,.030),(.040,.05),(.036,.40),(.036,h-.05),(.07,h-.034)],18,mc,vat=.002,goc=35)]
def ban_dai_soi(x0,x1,y0,y1,h=.75):
    """Ban soi dai cua quan, hai khung chan thep hop."""
    L=[hop(x0,x1,y0,y1,h-.046,h,'go-soi',r=.004,go=0,uv=1.15,chia=.2)]
    for x in(x0+.115,x1-.14):
        a,b=y0+.16,y1-.16; k=dict(r=.002,chia=.4,uv=1.)
        L+=[hop(x-.03,x+.03,a,a+.055,.045,h-.05,'thep-den',**k),hop(x-.03,x+.03,b-.055,b,.045,h-.05,'thep-den',**k),hop(x-.03,x+.03,a,b,0,.045,'thep-den',**k),hop(x-.03,x+.03,a,b,h-.095,h-.05,'thep-den',**k)]
    return L
def ban_hop(P,h=.75,m='go-oc-cho'):
    """Mat ban hop dang thang bo goc: P la da giac."""
    return [dun(P,h-.036,h,m,vat=.005,uv=1.2,go=1,chia=.22)]
def bo_goc_tg(q,r,seg=4):
    """Bo tron goc cua tu giac bat ky."""
    q=np.asarray(q,float); R=[]
    for i in range(len(q)):
        p=q[i]; a=chuan2(q[i-1]-p); b=chuan2(q[(i+1)%len(q)]-p); g=math.acos(np.clip(a@b,-1,1)); d=r/math.tan(g/2); c=p+chuan2(a+b)*r/math.sin(g/2); t0=p+a*d;t1=p+b*d; w0=math.atan2(*(t0-c)[::-1]);w1=math.atan2(*(t1-c)[::-1]); dw=(w1-w0+math.pi)%(2*math.pi)-math.pi
        for k in range(seg+1): w=w0+dw*k/seg; R.append((c[0]+r*math.cos(w),c[1]+r*math.sin(w)))
    return np.array(R)
def chuan2(v): return v/max(np.hypot(*v),1e-9)
# ------------------------------------------------ do nho
def may_tinh(mo=112,m='nhom'):
    """May tinh xach tay mo nap; mat truoc (nguoi dung) o +Y."""
    w,d=.325,.225; L=[hop(-w/2,w/2,-d/2,d/2,0,.013,m,r=.003,chia=.4),tam_anh([(w/2-.006,d/2-.006,.0135),(-w/2+.006,d/2-.006,.0135),(-w/2+.006,-d/2+.012,.0135),(w/2-.006,-d/2+.012,.0135)],b_uv('bp'),'bien')]
    M=dich(0,-d/2+.004,.012)@quay('x',-(mo-90)*-1.0); L+=bien([hop(-w/2,w/2,-.006,0,0,d-.012,m,r=.002,chia=.4),hop(-w/2+.007,w/2-.007,0,.0007,.012,d-.022,'man-hinh-den',r=.0002,chia=.4,bo='-y')],dich(0,-d/2+.004,.012)@quay('x',(mo-90))); return L
def coc_su(m='su-den',r=.038,h=.092,quai=True):
    L=[xoay([(0,0),(r*.86,0),(r,.012),(r,h),(r-.004,h),(r-.004,h-.014),(0,h-.014)],14,m,vat=.0015)]
    if quai: L.append(ong(muot([(r-.002,0,h*.8),(r+.022,0,h*.82),(r+.028,0,h*.5),(r+.014,0,h*.24),(r-.002,0,h*.22)],2),.0045,m,n=5))
    return L
def dia_coc(m='su-xanh'):
    return [xoay([(0,0),(.045,0),(.074,.012),(.072,.015),(.04,.006),(0,.006)],16,m,vat=.001,goc=60)]+[p.bien(dich(0,0,.006)) for p in coc_su(m,.036,.062)]+[xoay([(0,.056),(.032,.056)],14,'ca-phe').bien(dich(0,0,.0))]
def sach(t,w=.17,d=.23,h=.022):
    return [hop(-w/2,w/2,-d/2,d/2,0,h,'giay',r=.0015,chia=.4,bo='+z'),tam_anh([(-w/2,-d/2,h),(w/2,-d/2,h),(w/2,d/2,h),(-w/2,d/2,h)],b_uv(t),'bien')]
def nen_coc(): return [xoay([(0,0),(.036,0),(.038,.085),(.0355,.085),(.034,.008),(0,.008)],12,'thuy-tinh-ho',vat=.001),xoay([(.031,.009),(.031,.045),(0,.045)],10,'nen',vat=.002),xoay([(0,.046),(.0055,.053),(.004,.064),(0,.076)],6,'lua',goc=80)]
# ------------------------------------------------ den
def den_chao(z,r=.205,tran=3.2,m='thep-den',cao=.0,uon=True):
    """Den chao den: chop ngoai den, long trang, bong sang. z: mieng chao."""
    h=r*.92; ng=[(r,0),(r*.985,.018),(r*.90,h*.34),(r*.70,h*.62),(r*.40,h*.80),(r*.27,h*.86),(r*.25,h*1.16),(r*.13,h*1.24),(r*.10,h*1.42),(0,h*1.43)]
    tr=[(0,h*.80),(r*.38,h*.77),(r*.68,h*.58),(r*.88,h*.32),(r*.965,.014),(r,0)]
    L=[xoay(ng,20,m,vat=.002,goc=40),xoay(tr,20,'long-chao',goc=60),xoay([(0,h*.12),(.028,h*.16),(.037,h*.34),(.026,h*.52),(.016,h*.74)],10,'bong-sang',goc=80)]
    if tran: L+=[ong([(0,0,h*1.42),(0,0,tran-z-.03)],.0045,m,n=4,nap=False),xoay([(.05,tran-z-.032),(.05,tran-z),(0,tran-z)],12,m,vat=.003)]
    return bien(L,dich(0,0,z))
def den_ray(L_,n,m='thep-den',cui=40,quay_=0):
    """Thanh ray (doc truc x, dai L_) voi n dau den roi chuc xuong truoc +Y."""
    R=[hop(-L_/2,L_/2,-.017,.017,-.03,0,m,r=.002,chia=.6)]
    for i in range(n): x=-L_/2+L_*(i+.5)/n; R+=bien([xoay([(0,0),(.030,0),(.032,.004),(.032,.115),(0,.117)],10,m,vat=.002),xoay([(0,-.001),(.024,-.001)],10,'bong-sang').bien(np.diag([1,-1,-1,1.])@np.diag([1,1,1,1.]))],dich(x,.012,-.165)@quay('x',cui)); R.append(ong([(x,0,-.03),(x,.0,-.10)],.006,m,n=4,nap=False))
    return R
def den_ong(z,tran,m='thep-den',r=.036): return [xoay([(0,0),(r-.007,0),(r-.007,.004)],12,'bong-sang',goc=80).bien(dich(0,0,z+.004)),xoay([(r-.007,.012),(r-.004,0),(r,.002),(r,tran-z),(0,tran-z)],12,m,vat=.0015).bien(dich(0,0,z))]
def den_long_may(z,tran,r=.24):
    """Den long may dan: hai lop nan, bong ben trong."""
    pr=[(.115,0),(.20,.015),(.238,.07),(.240,.13),(.205,.185),(.11,.215)]; L=[]; n=18; P=muot([(a,b,0) for a,b in pr],2)[:,:2]; H=ho_so(P,goc=80); u0,v0,u1,v1=o_uv('dan'); K=len(H)
    V=[];N=[];U=[]
    for i,(rr,zz,nr,nz) in enumerate(H):
        for k in range(n+1): a=2*math.pi*k/n; V.append((rr*math.cos(a),rr*math.sin(a),zz)); N.append((nr*math.cos(a),nr*math.sin(a),nz)); q=(k%6)/6 if k%6 or k==0 else 1.; U.append((u0+(u1-u0)*q,v0+(v1-v0)*i/(K-1)))
    # tach mep o moi 6 cung de uv khong lui nguoc
    V=np.array(V);N=np.array(N);U=np.array(U); T=luoi_o(n,K-1); Vv=V[T].reshape(-1,3);Nn=N[T].reshape(-1,3);Uu=U[T].reshape(-1,3,2)
    xau=(Uu[:,:,0].max(1)-Uu[:,:,0].min(1))>(u1-u0)*.5; w=Uu[xau]; w[...,0]=np.where(w[...,0]<u0+(u1-u0)*.25,w[...,0],w[...,0]); goc_=np.concatenate([T]); 
    for t in np.where(xau)[0]:
        kk=T[t]%(n+1); mn=(kk.min()//6)*6; Uu[t,:,0]=u0+(u1-u0)*(kk-mn)/6
    L.append(Phan(Vv,Nn,Uu.reshape(-1,2),sua_chieu(Vv,Nn,np.arange(len(Vv)).reshape(-1,3)),'dan-may'))
    L.append(xoay([(0,.06),(.03,.07),(.045,.11),(.03,.15),(.014,.18)],10,'bong-sang',goc=80)); L+=[ong([(0,0,.18),(0,0,tran-z-.02)],.004,'thep-den',n=4,nap=False),xoay([(.045,tran-z-.025),(.045,tran-z),(0,tran-z)],10,'thep-den',vat=.003)]
    return bien(L,dich(0,0,z))
def den_dung(h=1.50):
    """Den cay chao vai o goc doc."""
    return [xoay([(0,0),(.13,0),(.13,.014),(.02,.022),(0,.022)],16,'thep-den',vat=.002),ong([(0,0,.02),(0,0,h-.02)],.008,'thep-den',n=6),ong(muot([(0,0,h-.06),(.05,0,h-.02),(.10,0,h-.03)],2),.006,'thep-den',n=5),xoay([(.155,0),(.13,.11),(.105,.21)],18,'chao-vai',uv=.3).bien(dich(.12,0,h-.20)),xoay([(0,0),(.022,.01),(.028,.04),(.018,.07)],8,'bong-sang',goc=80).bien(dich(.12,0,h-.13)),ong([(.12,0,h-.05),(.12,0,h-.30)],.0015,'dong',n=3)]
def den_ban():
    """Den ban nam: chao trang, than go."""
    return [xoay([(0,0),(.075,0),(.075,.012),(.03,.020),(.019,.04),(.019,.17),(0,.17)],14,'go-dam',vat=.002,goc=50),xoay([(.11,0),(.108,.03),(.088,.082),(.05,.112),(0,.122)],18,'chao-sang',goc=70).bien(dich(0,0,.155)),xoay([(0,.004),(.107,.001)],18,'chao-sang').bien(dich(0,0,.155)@np.diag([1,1,-1,1.]))]
def den_long_sat(z,tran):
    """Den hien nha: chup sat den, long kinh, bong soi dot."""
    L=[xoay([(.21,.165),(.205,.180),(.12,.215),(.07,.235),(.055,.31),(0,.315)],18,'thep-den',vat=.002,goc=35),xoay([(0,.21),(.11,.208),(.206,.166)],18,'thep-den',goc=60).bien(np.diag([1,1,1,1.])),xoay([(0,0),(.05,.012),(.074,.06),(.074,.13),(.052,.19)],12,'thuy-tinh-ho',goc=80),xoay([(0,.04),(.020,.055),(.030,.10),(.018,.15),(.014,.19)],10,'bong-am',goc=80)]
    for k in range(5): a=2*math.pi*k/5; c,s=math.cos(a),math.sin(a); L.append(ong([(0,0,-.012),(c*.058,s*.058,.008),(c*.083,s*.083,.06),(c*.083,s*.083,.13),(c*.062,s*.062,.20)],.0035,'thep-den',n=3,nap=False))
    L.append(ong([(.083*math.cos(t),.083*math.sin(t),.095) for t in np.linspace(0,2*math.pi,12,endpoint=False)],.0035,'thep-den',n=3,kin=True)); L.append(ong([(0,0,.31),(0,0,tran-z)],.007,'thep-den',n=5,nap=False)); return bien(L,dich(0,0,z))
# ------------------------------------------------ cay
def chau(r,h,m,day=.018,n=16,r2=None,dat_=True):
    r2=r*.76 if r2 is None else r2; L=[xoay([(0,0),(r2,0),(r2+(r-r2)*.55,h*.5),(r,h),(r-day,h),(r-day-.004,h-.05)],n,m,vat=.003,goc=40)]
    if dat_: L.append(xoay([(0,h-.045),(r-day,h-.045)],n,'dat',uv=.6).bien(np.eye(4)))
    for p in L:
        if p.m=='dat': p.N[:]=(0,0,1); p.T=sua_chieu(p.V,p.N,p.T)
    return L
def la_xoe(n,dai,rong,o,m,z=0,r0=.0,nghieng=(20,70),seed=1,cong=.18,cuong=0.,tl=(.8,1.1)):
    """Chum la xoe tu goc: nghieng = goc so voi truc dung (do) tu trong ra ngoai."""
    r=np.random.default_rng(seed); L=[]; U=o_uv(o)
    for i in range(n):
        a=i*2.39996+r.uniform(-.25,.25); t=(i+.5)/n; g=math.radians(nghieng[0]+(nghieng[1]-nghieng[0])*t+r.uniform(-6,6)); d=np.array([math.cos(a)*math.sin(g),math.sin(a)*math.sin(g),math.cos(g)]); P=np.array([math.cos(a)*r0,math.sin(a)*r0,z]); k=dai*r.uniform(*tl)
        if cuong: L.append(ong([P,P+d*cuong*(1.1-.4*t)],[.007,.004],'cuong-la',n=3,nap=False)); P=P+d*cuong*(1.1-.4*t)
        L.append(the_la(P,d,np.array([-d[0]*math.cos(g),-d[1]*math.cos(g),math.sin(g)+.001]),rong*k/dai,k,U,m,cong=-cong*math.sin(g)*1.2))
    return L
def cay_agave(r=.055,h=.10,m='chau-xam',n=16,dai=.17,seed=1,ml='la-non'): return chau(r,h,m,day=.006,n=12)+la_xoe(n,dai,dai*.21,'agave',ml,z=h-.04,r0=.006,nghieng=(8,74),seed=seed,cong=.16)
def cay_co_canh(h=1.75,seed=2,n=20,chau_=(.17,.34,'chau-toi'),dai=.98):
    """Cay co canh trong chau: nhieu tau la long chim."""
    r,hh,m=chau_; L=chau(r,hh,m); R=np.random.default_rng(seed); z=hh-.05
    for i in range(n): a=i*2.39996; t=(i+.5)/n; g=math.radians(6+50*t+R.uniform(-5,5)); d=np.array([math.cos(a)*math.sin(g),math.sin(a)*math.sin(g),math.cos(g)]); c=(h-hh-dai*.72)*(1.02-.55*t); P=np.array([math.cos(a)*.03,math.sin(a)*.03,z]); Q=P+d*c; L.append(ong([P,Q],[.008,.005],'cuong-la',n=3,nap=False)); d2=chuan(d+np.array([math.cos(a),math.sin(a),0])*.35); L.append(the_la(Q,d2,np.array([-d2[0]*d2[2],-d2[1]*d2[2],d2[0]**2+d2[1]**2+.02]),dai*.36,dai*R.uniform(.8,1.08),o_uv('co'),'la-cay',cong=-.20))
    return L
def cay_thien_dieu(h=1.75,seed=3,n=11,chau_=(.17,.36,'chau-toi')):
    r,hh,m=chau_; L=chau(r,hh,m); R=np.random.default_rng(seed)
    for i in range(n): a=i*2.39996+.4; t=(i+.5)/n; g=math.radians(5+33*t+R.uniform(-4,4)); d=np.array([math.cos(a)*math.sin(g),math.sin(a)*math.sin(g),math.cos(g)]); k=(h-hh)*R.uniform(.80,1.0)*(1-.18*t); P=np.array([math.cos(a)*.03,math.sin(a)*.03,hh-.05]); L.append(ong([P,P+d*k*.45],[.010,.007],'cuong-la',n=4,nap=False)); L.append(the_la(P+d*k*.40,chuan(d+np.array([math.cos(a),math.sin(a),0])*.18),np.array([-d[0]*d[2],-d[1]*d[2],d[0]**2+d[1]**2+.03]),k*.62*.375*.98,k*.66,o_uv('chuoi'),'la-cay',cong=-.12))
    return L
def cay_bui(h,ban,chau_=None,seed=4,than=4,n=26,o='canh1',m='la-cay',tam_=.40,z0=None,mt='vo-cay-nho'):
    """Cay than go trong chau: vai than nho, tan la bang the canh."""
    L=chau(*chau_) if chau_ else []; R=np.random.default_rng(seed); zc=(chau_[1]-.05) if chau_ else 0; z0=zc+(h-zc)*.38 if z0 is None else z0; ng=[]
    for i in range(than): a=i*2*math.pi/than+R.uniform(-.4,.4); q=R.uniform(.35,.75)*ban*.75; P=muot([(math.cos(a)*.02,math.sin(a)*.02,zc),(math.cos(a)*q*.35,math.sin(a)*q*.35,zc+(h-zc)*.42),(math.cos(a+.3)*q,math.sin(a+.3)*q,h-tam_*.55)],3); L.append(ong(P,np.linspace(.014,.005,len(P)),mt,n=5)); ng.append(P)
    for i in range(n):
        P=ng[i%than]; t=R.uniform(.40,1.0) if i>=than else 1.; j=t*(len(P)-1); k=min(int(j),len(P)-2); p=P[k]+(P[k+1]-P[k])*(j-k); a=R.uniform(0,2*math.pi) if t<1 else math.atan2(p[1],p[0]); g=math.radians(R.uniform(18,78) if t<1 else 12); d=np.array([math.cos(a)*math.sin(g),math.sin(a)*math.sin(g),math.cos(g)]); s=tam_*R.uniform(.8,1.2); p=np.array(p); 
        if p[2]<z0: p[2]=z0+R.uniform(0,.1)
        x=chuan(np.cross(d,R.normal(0,1,3))); L.append(the_la(p,d,np.cross(x,d),s,s,o_uv(o),m,cong=.0))
    return L
