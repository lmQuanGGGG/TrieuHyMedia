"""Be mat cho ngoi nha: gach the, gach khoi ba mau, go, van san, xuong ca, be tong, vai, lat da, tham, dat, vo cay, bang la (co lo), bang bien hieu."""
import numpy as np, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from be_mat import *
GOC=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
FONT='/usr/share/fonts/opentype/inter/'
def mang(L): return np.stack([lin(c) for c in L])
def hop_bo(lx,ly,hx,hy,r): qx=np.abs(lx)-hx+r;qy=np.abs(ly)-hy+r; return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
# gach the xay so le: 1 lan lap = 1,76 x 1,76 m (8 vien x 24 hang)
def gach(seed=101,nx=8,ny=24,W=1.76):
    r=np.random.default_rng(seed); a,b=W/nx,W/ny; wx=nhieu(seed+1,1.3,1,1,8,160)*.0011; wy=nhieu(seed+2,1.3,1,1,8,160)*.0010
    v=Y*ny; j=np.floor(v).astype(int)%ny; u=X*nx+.5*(j%2); i=np.floor(u).astype(int)%nx; lx=(u-np.floor(u)-.5)*a+wx; ly=(v-np.floor(v)-.5)*b+wy
    hx=a/2-.0054-r.uniform(0,.0014,(ny,nx))[j,i]; hy=b/2-.0053-r.uniform(0,.0012,(ny,nx))[j,i]; d=hop_bo(lx,ly,hx,hy,.006)
    P=mang(['#a05a42','#93503b','#b06a4c','#87493a','#a8634a','#9b5e4b','#bb7a58','#7d4437']); P=P.mean(0)+(P-P.mean(0))*.52; p=r.choice(len(P),(ny,nx),p=[.2,.17,.15,.12,.14,.1,.06,.06])[j,i]; c=P[p]*(1+.07*r.normal(0,1,(ny,nx)))[j,i][...,None]
    n1=nhieu(seed+3,.9,1,1.5,6,300);n2=nhieu(seed+4,.2,1,1,120,500);dom=buoc(1.5,2.6,nhieu(seed+5,.8,1,1,20,300)); dm2=buoc(1.7,2.6,nhieu(seed+8,.8,1,1,20,260))
    c=c*(1+.10*n1+.055*n2)[...,None]; c=pha(c,np.broadcast_to(lin('#d8b79a'),c.shape),.45*dom); c=pha(c,np.broadcast_to(lin('#5a3630'),c.shape),.35*dm2)
    m=lin('#5b5047')*(1+.09*nhieu(seed+6,.5,1,1,40,500)+.07*nhieu(seed+7,1.5,1,1,0,50))[...,None]; return pha(m,c,buoc(.0008,-.0012,d))
# gach khoi ba mau theo anh quan: e1=(.084,.112) e2=(-.084,.112) e3=(.184,0); lap .536 x .224 -> 1 anh = 2 x 5 o = 1,072 x 1,12 m
def qua_tram(seed=201,kx=2,ky=5):
    r=np.random.default_rng(seed); x=X*kx*.536; y=(1-Y)*ky*.224; e1=np.array([.084,.112]);e2=np.array([-.084,.112]);e3=np.array([.184,0.]); a1=np.array([.268,.112]);a2=np.array([0,.224]); TR,XA,NA=mang(['#e4dfd4','#a5a892','#6f655c']); c=np.zeros((S,S,3)); done=np.zeros((S,S),bool); dm=np.full((S,S),9.)
    lk=[]
    for i in range(-3,2*kx+3):
        for j in range(-8,ky*2+4): lk.append(i*a1+j*a2)
    ten=[(e1,e2,NA),(e1,e3,XA),(e2,-e3,TR)]; w=nhieu(seed+1,1.2,1,1,10,200)*.0004
    for P in lk:
        kho=(round(P[0]/.268)%(2*kx),round((P[1]-(round(P[0]/.268))*.112)/.224+ (round(P[0]/.268))*.5*0)%99)
        for q,(a,b,m) in enumerate(ten):
            D=a[0]*b[1]-a[1]*b[0]; dx=x-P[0]+w;dy=y-P[1]+w; s=(dx*b[1]-dy*b[0])/D; t=(a[0]*dy-a[1]*dx)/D; hs=abs(D)/np.hypot(*b);ht=abs(D)/np.hypot(*a); d=np.minimum(np.minimum(s,1-s)*hs,np.minimum(t,1-t)*ht); tr=(d>0)&~done
            if not tr.any(): continue
            cx,cy=((P+ (a+b)/2)/np.array([kx*.536,ky*.224]))%1; rr=np.random.default_rng(int(cx*997)*1000+int(cy*991)*7+q); k=1+.045*rr.normal(); c[tr]=m*k*np.array([1+.012*rr.normal(),1,1+.012*rr.normal()]); dm[tr]=d[tr]; done|=tr
    c*=(1+.035*nhieu(seed+2,1.2,1,1,4,120)+.02*nhieu(seed+3,.3,1,1,150,500))[...,None]; ron=lin('#c9c2b4'); return pha(np.broadcast_to(ron,c.shape),c,buoc(.0006,.0019,dm))
# go trung tinh (sang) de nhuom: soi, oc cho, sung, teak
def go_sang(): return go('#e0c7a3','#a98457',seed=307,vong=5,doc=9,lo_=.45,net=.9)
def van_san(seed=401,n=14):
    """Van san doc theo truc ngang, 14 hang van tren 1,96 m, moi hang mot moi noi; mat co ranh min."""
    r=np.random.default_rng(seed); v=Y*n; j=np.floor(v).astype(int)%n; fy=v-np.floor(v)-.5; G=np.transpose(go('#cfa273','#8a5c35',seed=seed+1,vong=5,doc=10,lo_=.5),(1,0,2)); dx=r.uniform(0,1,n); noi=r.uniform(0,1,n); c=np.zeros((S,S,3))
    y,x=np.mgrid[0:S,0:S]
    for k in range(n): t=j==k; c[t]=G[(y[t]+k*0+int(dx[k]*S))%S,(x[t]+int(dx[(k*5+3)%n]*S))%S]*(1+.09*r.normal())
    ranh=.5+.5*np.cos(2*np.pi*v*9); c*=(1-.07*ranh)[...,None]; khe=buoc(.478,.490,np.abs(fy)); k2=buoc(.0022,.0008,np.abs((X-noi[j]+.5)%1-.5)); return pha(c,np.broadcast_to(lin('#3a2616'),c.shape),np.maximum(khe,k2)*.92)
def xuong_ca(seed=501,N=20,n=5):
    """Go xuong ca (truc theo canh anh; xoay 45 do khi dat len san). 1 lan lap = 20 o, thanh 1x5 o."""
    r=np.random.default_rng(seed); G=go('#b08d6b','#75583f',seed=seed+1,vong=6,doc=8,lo_=.5,net=.8); u=X*N;v=Y*N; i=np.floor(u).astype(int);j=np.floor(v).astype(int); k=(i-j)%(2*n); ng=k<n; i0=np.where(ng,(i-k)%N,i); j0=np.where(ng,j,(j-(2*n-1-k))%N); sx=np.where(ng,(k+u-i),(u-i)); sy=np.where(ng,v-j,(2*n-1-k)+v-j)     # toa do trong thanh
    doc=np.where(ng,sx,sy);nga=np.where(ng,sy,sx); a=r.uniform(0,1,(N,N,2)); s=a[j0,i0]*S; P=S/N; gx=(s[...,0]+nga*P)%S; gy=(s[...,1]+doc*P)%S; c=G[gy.astype(int)%S,gx.astype(int)%S]; to=np.array([1+.10*np.random.default_rng(q).normal() for q in range(N*N)]).reshape(N,N)[j0,i0]; am=np.random.default_rng(9).normal(0,1,(N,N))[j0,i0]
    c=c*to[...,None]*np.stack([1+.015*am,np.ones_like(am),1-.03*am],2); d=np.minimum(np.minimum(nga,1-nga),np.minimum(doc,n-doc)); return pha(np.broadcast_to(lin('#a28b6f'),c.shape),c,buoc(.012,.034,d))
def be_tong(seed=601):
    v=1+.075*nhieu(seed,1.8,1,1,0,40)+.05*nhieu(seed+1,1.2,1.8,1,8,200)+.028*nhieu(seed+2,.3,1,1,120,500); l=buoc(2.35,3.2,nhieu(seed+3,.2,1,1,60,300)); v*=1-.22*l; vet=buoc(1.2,2.4,nhieu(seed+4,1.6,.35,1.8,4,90)); v*=1-.04*vet; g=np.repeat((np.clip(v,.3,1.4)*.60)[...,None],3,2); return g*np.array([1.01,1.,.985])
def da_lat(seed=701,n=3,W=1.8):
    """Da lat 60x60 cm mau cat, so le nhe, ron nho."""
    r=np.random.default_rng(seed); u=X*n;v=Y*n; i=np.floor(u).astype(int)%n;j=np.floor(v).astype(int)%n; d=hop_bo((u-np.floor(u)-.5)*.6,(v-np.floor(v)-.5)*.6,.2965,.2965,.004); to=(1+.045*r.normal(0,1,(n,n)))[j,i]; am=r.normal(0,1,(n,n))[j,i]; c=lin('#cbbfa9')*(to*(1+.06*nhieu(seed+1,1.5,1,1,3,80)+.045*nhieu(seed+2,.5,1,1,60,480)))[...,None]; c*=np.stack([1+.012*am,np.ones_like(am),1-.02*am],2); lo=buoc(2.0,2.9,nhieu(seed+3,.4,1,1,60,300)); c*=(1-.22*lo)[...,None]; return pha(np.broadcast_to(lin('#7f7564'),c.shape),c,buoc(.0008,-.0016,d))
def tham_soi(seed=801):
    """Tham long ngan trung tinh: loang nhe, co duong tia hoa van chim nhu tham trong anh van phong."""
    k=nhieu(seed+4,.5,1,1,16,40); tia=np.exp(-(k/.30)**2); v=(1+.10*nhieu(seed,.25,1,1,90,500)+.135*nhieu(seed+1,1.3,1,1,6,110)+.095*nhieu(seed+2,1.8,1,1,0,16))*(1.10-.33*tia); return np.repeat((np.clip(v,.3,1.7)*.55)[...,None],3,2)
def dat(seed=901):
    r=np.random.default_rng(seed); n1=nhieu(seed,1.3,1,1,4,200);n2=nhieu(seed+1,.3,1,1,80,480); c=lin('#5d4a37')*(1+.16*n1+.14*n2)[...,None]
    for k,(m,ng) in enumerate((('#7d6b52',1.5),('#3f4a2c',1.35),('#94856b',2.1),('#30261c',1.6))): t=buoc(ng,ng+.35,nhieu(seed+3+k,.9,1,1,18,150)); c=pha(c,lin(m)*(1+.12*n2)[...,None],t*.85)
    return np.clip(c,.004,1)
def vo_cay(seed=951):
    v=nhieu(seed,1.0,1,3.6,8,200); r_=np.abs(v); nut=buoc(.42,.06,r_); vong=buoc(.5,1.5,nhieu(seed+7,1.1,3.4,1,4,90)); w=nhieu(seed+1,.6,1,1.4,40,480); t=np.clip(.48+.30*nhieu(seed+2,1.5,1,2,2,50)+.14*w+.28*vong,0,1); c=pha(lin('#bfa27e'),lin('#6b5542'),t); return c*(1-.62*nut)[...,None]*(1-.22*vong)[...,None]*(1+.06*nhieu(seed+3,.2,1,1,150,500))[...,None]

# ------------------------------------------------ bang la (RGBA), toa do o theo diem anh 1024
O={'canh1':(0,0,512,512),'canh2':(512,0,1024,512),'co':(0,512,256,1024),'chuoi':(256,512,448,1024),'agave':(448,512,576,1024),'tre':(576,512,768,768),'may':(768,512,1024,768),'day':(576,768,832,1024),'dan':(832,768,1024,960),'nho':(832,960,1024,1024)}
def o_uv(t,lui=2):
    x0,y0,x1,y1=O[t]; return ((x0+lui)/S,1-(y1-lui)/S,(x1-lui)/S,1-(y0+lui)/S)
def bang_la(seed=77):
    K=3; im=Image.new('RGB',(S*K,S*K),(74,92,52)); al=Image.new('L',(S*K,S*K),0); d=ImageDraw.Draw(im); a=ImageDraw.Draw(al); r=np.random.default_rng(seed)
    def la(cx,cy,goc,dai,rong,mau,cong=0.,nhon=.75,gan=True,o=None):
        """Mot chiec la: goc cuong (cx,cy), huong goc (do, 90 = len), dai, rong; hai nua lech sac, gan giua sang."""
        t=np.linspace(0,1,15); w=rong/2*np.sin(np.pi*t**nhon)**.9; th=math.radians(goc); g=th+cong*t; dx=np.cumsum(np.concatenate([[0],np.cos(g[1:])*dai/14])); dy=np.cumsum(np.concatenate([[0],-np.sin(g[1:])*dai/14])); nx,ny=np.sin(g),np.cos(g); C=np.stack([cx+dx,cy+dy],1); A=C+np.stack([nx,ny],1)*w[:,None]; B=C-np.stack([nx,ny],1)*w[:,None]; m=np.array(mau,float)*r.uniform(.84,1.16)
        def ve(D,P,f): D.polygon([tuple(q*K) for q in P],fill=f)
        ve(d,np.concatenate([A,C[::-1]]),tuple(np.clip(m*1.10,0,255).astype(int)));ve(d,np.concatenate([B,C[::-1]]),tuple(np.clip(m*.88,0,255).astype(int))); ve(a,np.concatenate([A,B[::-1]]),255)
        if gan: d.line([tuple(q*K) for q in C],fill=tuple(np.clip(m*1.32+12,0,255).astype(int)),width=max(1,int(rong*.05*K)))
    def cuong(P,w,mau): 
        for D,f in((d,mau),(a,255)): D.line([tuple(np.array(q)*K) for q in P],fill=f,width=int(w*K),joint='curve')
    X1=[(56,78,40),(70,94,48),(86,110,56),(46,66,36),(98,118,62),(62,88,46)]
    def nhanh(o,n,dai,rong,may):
        x0,y0,x1,y1=O[o]; cx=(x0+x1)/2; cuong([(cx,y1-3),(cx-8,y1-140),(cx+10,y1-290),(cx,y0+70)],6,(88,72,50)); V=[]
        for k in range(may):       # nhanh phu
            t=(k+.5)/may; s=1 if k%2 else -1; py=y1-70-t*(y1-y0-190); g=90-s*(66-34*t); L=(190-95*t)*r.uniform(.9,1.05); P=[(cx+s*2,py)]
            for q in range(1,5): a_=math.radians(g+s*q*3.5); P.append((P[-1][0]+math.cos(a_)*L/4,P[-1][1]-math.sin(a_)*L/4))
            cuong(P,3,(92,78,50)); V+=[(P[q],g+s*q*3.5,s) for q in range(1,5)]
        V+=[((cx,y0+70+q*26),90,1 if q%2 else -1) for q in range(4)]
        for k in range(n):
            (px,py),g,s=V[k%len(V)]; ss=1 if (k//len(V)+k)%2 else -1; gg=g+ss*r.uniform(18,62); L=dai*r.uniform(.8,1.15); co_=math.cos(math.radians(gg));si=math.sin(math.radians(gg)); hx=(x1-px-5) if co_>0 else (px-x0-5); hy=(py-y0-5) if si>0 else (y1-py-5); L=min(L,hx/max(.12,abs(co_)),hy/max(.12,abs(si)))
            if L>dai*.45: la(px,py,gg,L,rong*L/dai,X1[r.integers(len(X1))],cong=r.uniform(-.3,.3),nhon=.8)
        la(cx,y0+78,90,72,rong*.8,X1[2])
    def canh_thua(o,NH,dai,rong,buoc,sm):
        """Canh thua: moi nhanh phu mang la so le, giua cac nhanh co khe ho de tan cay trong thay tung la chu khong thanh khoi."""
        x0,y0,x1,y1=O[o]; cx=(x0+x1)/2; rr=np.random.default_rng(sm); than=[(cx,y1-3),(cx-10,y1-150),(cx+12,y1-300),(cx+2,y0+dai*.8)]; cuong(than,6,(88,72,50)); G_=[]
        def tren(t): 
            q=t*3; i=min(2,int(q)); f=q-i; a,b=than[i],than[i+1]; return a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f
        for t,g,L in NH+[(.93,90,46)]:
            P=[tren(t)]; s=1 if g<90 else -1; n=max(3,int(L/12)); gg=g
            for q in range(n): gg+=s*(-26/n if q>n*.35 else 8/n); a_=math.radians(gg); P.append((P[-1][0]+math.cos(a_)*L/n,P[-1][1]-math.sin(a_)*L/n))
            cuong(P,2.6,(96,84,52)); D_=np.concatenate([[0],np.cumsum([math.dist(P[i],P[i+1]) for i in range(n)])]); k=0; d=dai*.32
            while d<D_[-1]:
                i=min(n-1,int(np.searchsorted(D_,d))-1); f=(d-D_[i])/max(1e-6,D_[i+1]-D_[i]); p=(P[i][0]+(P[i+1][0]-P[i][0])*f,P[i][1]+(P[i+1][1]-P[i][1])*f); h=math.degrees(math.atan2(P[i][1]-P[i+1][1],P[i+1][0]-P[i][0])); G_.append((p,h+(1 if k%2 else -1)*rr.uniform(36,62),dai*rr.uniform(.78,1.08))); d+=buoc*rr.uniform(.85,1.15); k+=1
            G_.append((P[-1],math.degrees(math.atan2(P[-2][1]-P[-1][1],P[-1][0]-P[-2][0]))+rr.uniform(-8,8),dai))
        for i in rr.permutation(len(G_)):
            (px,py),g,L=G_[i]; co_,si=math.cos(math.radians(g)),math.sin(math.radians(g)); hx=(x1-px-5) if co_>0 else (px-x0-5); hy=(py-y0-5) if si>0 else (y1-py-5); L=min(L,hx/max(.12,abs(co_)),hy/max(.12,abs(si)))
            if L>dai*.4: la(px,py,g,L,rong*L/dai,X1[rr.integers(len(X1))],cong=rr.uniform(-.3,.3),nhon=.8)
    canh_thua('canh1',[(.20,24,170),(.27,152,205),(.40,30,215),(.50,146,150),(.60,38,165),(.70,138,190),(.80,48,120),(.86,128,95)],104,40,40,21)
    canh_thua('canh2',[(.16,18,150),(.21,160,205),(.29,26,232),(.36,150,160),(.44,32,175),(.50,146,228),(.58,36,220),(.65,142,150),(.71,44,140),(.78,134,170),(.84,50,125),(.89,124,88)],52,20.5,21,23)
    # la co: song la va la chet hai ben
    x0,y0,x1,y1=O['co']; cx=(x0+x1)/2; cuong([(cx,y1-3),(cx,y0+30)],4.5,(120,134,70))
    for k in range(15):
        t=k/14; py=y1-60-(y1-y0-150)*t; L=min(150*math.sin(math.pi*(.20+.66*t))**.6+14,(x1-cx-6)/max(.2,math.sin(math.radians(58-34*t))+.13))
        for s in(-1,1): la(cx,py,90-s*(58-34*t),L,12.,[(42,72,36),(56,90,42),(68,104,50)][r.integers(3)],cong=-s*.5,nhon=.5,gan=False)
    la(cx,y0+66,90,60,10,(68,104,50),gan=False)
    # la chuoi canh (thien dieu)
    x0,y0,x1,y1=O['chuoi']; cx=(x0+x1)/2; cuong([(cx,y1-3),(cx,y1-120)],7,(112,130,70)); la(cx,y1-112,90,390,166,(70,104,50),nhon=.82)
    for k in range(26):
        yy=y1-140-k*13
        for s in(-1,1): d.line([(cx*K,yy*K),((cx+s*74)*K,(yy-30)*K)],fill=(84,120,60),width=2)
    # agave: la nhon dai
    x0,y0,x1,y1=O['agave']; cx=(x0+x1)/2; la(cx,y1-3,90,500,96,(92,122,70),nhon=.52); 
    # tre
    x0,y0,x1,y1=O['tre']; cx=(x0+x1)/2; cuong([(cx,y1-2),(cx+6,y0+50)],3,(120,128,66))
    for k in range(20): s=1 if k%2 else -1; py=y1-20-k*9.6; la(cx+s*2,py,90-s*r.uniform(38,92),r.uniform(56,88),11,[(96,122,58),(120,140,72),(78,104,50)][r.integers(3)],cong=-s*.3,nhon=.6,gan=False)
    # ba o dan ve rieng tung khung roi dan vao, de net khong tran sang o ben
    def rieng(t,nen,ve):
        x0,y0,x1,y1=O[t]; w,h=(x1-x0),(y1-y0); I=Image.new('RGB',(w*K,h*K),nen); L=Image.new('L',(w*K,h*K),0); ve(ImageDraw.Draw(I),ImageDraw.Draw(L),w,h); im.paste(I,(x0*K,y0*K)); al.paste(L,(x0*K,y0*K))
    def v_may(D,A,w,h):
        n=12; b=w/n
        for k in range(-n,2*n+1):
            for P,f,wd in((((k*b,0),(k*b,h)),(214,176,122),3.4),(((0,k*b),(w,k*b)),(200,158,104),3.4),(((k*b,0),(k*b+h,h)),(208,168,114),2.7),(((k*b,h),(k*b+h,0)),(192,150,98),2.7)): P=[(x*K,y*K) for x,y in P]; D.line(P,fill=f,width=int(wd*K)); A.line(P,fill=255,width=int(wd*K))
    def v_day(D,A,w,h):
        n=16; b=w/n
        for k in range(n):
            xx=(k+.5)*b; m=r.uniform(.88,1.1); D.rectangle([(xx-b*.42)*K,0,(xx+b*.42)*K,h*K],fill=tuple(int(q*m) for q in(184,154,114))); A.rectangle([(xx-b*.36)*K,0,(xx+b*.36)*K,h*K],fill=255)
            for q in range(0,h,5): D.line([((xx-b*.36)*K,q*K),((xx+b*.36)*K,(q+4)*K)],fill=tuple(int(z*m) for z in(152,122,86)),width=3)
    def v_dan(D,A,w,h):
        n=12; b=w/n
        for k in range(-n,2*n+1):
            for q in(0,1): P=[((k*b)*K,(0 if q==0 else h)*K),((k*b+h)*K,(h if q==0 else 0)*K)]; D.line(P,fill=(222,188,136) if q else (196,158,104),width=int(b*.5*K)); A.line(P,fill=255,width=int(b*.5*K))
    rieng('may',(188,148,98),v_may); rieng('day',(150,122,88),v_day); rieng('dan',(206,170,118),v_dan)
    # cat rieng tung o de net khong tran sang o ben
    im=im.resize((S,S),Image.LANCZOS); al=al.resize((S,S),Image.LANCZOS); A=np.asarray(im).astype(float)/255; Q=np.asarray(al).astype(float)/255; vien=np.zeros((S,S),bool)
    for x0,y0,x1,y1 in O.values():
        if (x0,y0) not in((768,512),(576,768),(832,768)): vien[y0:y0+2,x0:x1]=vien[y1-2:y1,x0:x1]=True; vien[y0:y1,x0:x0+2]=vien[y0:y1,x1-2:x1]=True
    Q=np.where(vien,0,Q)
    # loang mau la ra vung trong de thu nho khong bi vien sam
    vet=(1+.07*nhieu(seed+9,.9,1,1,8,120)+.05*nhieu(seed+10,.3,1,1,120,500))[...,None]; m=Q>.5; B=lin(A)*vet*m[...,None]; wq=m.astype(float)
    for s in(2,5,12,30): 
        n_=mo(wq,s); Bm=mo(B,s); t=(~m)&(n_>.02)&(wq<=0); B[t]=Bm[t]/n_[t][:,None]; wq=np.where(t,1e-3,wq)
    B[~m & (B.sum(2)<=0)]=lin('#4a5c34'); return np.clip(B,0,1),Q
# ------------------------------------------------ bang bien hieu, tranh, man hinh (o theo diem anh)
B_={'tv':(0,0,512,288),'hy':(0,288,512,432),'tranh':(512,0,752,288),'poster':(760,0,992,376),'phim':(512,288,752,432),'giua':(0,432,384,592),'mayquay':(384,432,496,592),'bp':(512,440,752,600),'sach1':(760,384,880,544),'sach2':(888,384,1008,544),'bang':(0,600,640,920),'vd':(648,608,1016,856),'trang':(0,930,64,1016),'odien':(80,930,176,1016)}
TRANG='#e9e4da'
def b_uv(t,lui=1.5):
    x0,y0,x1,y1=B_[t]; return ((x0+lui)/S,1-(y1-lui)/S,(x1-lui)/S,1-(y0+lui)/S)
def bang_bien():
    K=3; im=Image.new('RGB',(S*K,S*K),(128,124,116)); r=np.random.default_rng(5); f=lambda t,c:ImageFont.truetype(FONT+t+'.otf',int(c*K))
    def o(t,nen): x0,y0,x1,y1=B_[t]; w,h=x1-x0,y1-y0; I=Image.new('RGB',(w*K,h*K),nen); return I,ImageDraw.Draw(I),w,h
    def dan(t,I): im.paste(I,(B_[t][0]*K,B_[t][1]*K))
    # man hinh COCO: nen trang, bieu tuong that cat thanh dang rong
    I,d,w,h=o('tv',(250,250,248)); ic=Image.open(os.path.join(GOC,'public','cocodrama','app-icon.png')).convert('RGBA'); b=Image.new('RGBA',ic.size,(255,255,255,255)); b.alpha_composite(ic); a=np.asarray(b.convert('RGB')).astype(int); m=(a.max(2)-a.min(2))>60; ys,xs=np.where(m); x0,x1,y0,y1=np.percentile(xs,.5),np.percentile(xs,99.5),np.percentile(ys,.5),np.percentile(ys,99.5); W=x1-x0; yc=(y0+y1)/2-.02*W; hh=W/1.78; c=b.convert('RGB').crop((int(x0),int(yc-hh/2),int(x1),int(yc+hh/2))).resize((int(300*K),int(300/1.78*K)),Image.LANCZOS); ma=Image.new('L',c.size,0); ImageDraw.Draw(ma).rounded_rectangle([0,0,c.width-1,c.height-1],radius=34*K,fill=255); I.paste(c,((w*K-c.width)//2,(h*K-c.height)//2),ma); dan('tv',I)
    # bien HY GARDEN tren tuong trang: vong logo that + chu
    nen=tuple(int(TRANG[k:k+2],16) for k in(1,3,5)); I,d,w,h=o('hy',nen); lg=Image.open(os.path.join(GOC,'public','company-logo.png')).convert('RGB'); a=np.asarray(lg).astype(float); do=np.clip((a.max(2)-a.min(2)*.55-52)/38,0,1); do=np.where(a[...,2]>a[...,0]+18,np.clip((a[...,1]-105)/30,0,1),do); xanh=np.clip((a[...,1]-a[...,2]-14)/16,0,1)*np.clip((a[...,1]-a[...,0]+12)/14,0,1); do=np.maximum(do,xanh); mk=Image.fromarray((do*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)); k=128*K/lg.height; lg=lg.resize((int(lg.width*k),int(lg.height*k)),Image.LANCZOS); mk=mk.resize(lg.size,Image.LANCZOS); I.paste(lg,(4*K,8*K),mk)
    d.text((150*K,23*K),'HỶ',font=f('Inter-ExtraBold',55),fill=(203,104,42)); x=150*K+d.textlength('HỶ ',font=f('Inter-ExtraBold',55)); d.text((x,23*K),'GARDEN',font=f('Inter-ExtraBold',55),fill=(92,112,46)); fo=f('Inter-SemiBold',16.5); t='COFFEE & WORK SPACE'; xx=212*K
    for ch in t: d.text((xx,101*K),ch,font=fo,fill=(58,56,50)); xx+=d.textlength(ch,font=fo)+2.4*K
    d.line([(154*K,112*K),(200*K,112*K)],fill=(58,56,50),width=2*K); d.line([(xx+6*K,112*K),(xx+52*K,112*K)],fill=(58,56,50),width=2*K); dan('hy',I)
    # tranh truu tuong trong van phong
    I,d,w,h=o('tranh',(232,222,203)); d.ellipse([-30*K,150*K,150*K,360*K],fill=(196,146,88)); d.rectangle([118*K,24*K,226*K,262*K],fill=(232,222,203)); d.polygon([(150*K,20*K),(226*K,20*K),(226*K,268*K),(170*K,268*K),(128*K,190*K)],fill=(38,56,45)); d.ellipse([120*K,132*K,222*K,250*K],fill=(29,33,31)); d.ellipse([44*K,44*K,148*K,166*K],fill=(182,84,42)); d.rounded_rectangle([140*K,36*K,206*K,128*K],radius=32*K,fill=(150,150,120)); d.line([(96*K,44*K),(96*K,268*K)],fill=(52,46,40),width=2*K); dan('tranh',I)
    # poster FOCUS COFFEE CREATE
    I,d,w,h=o('poster',(27,28,28)); fo=f('InterDisplay-Medium',33)
    for k,t in enumerate(('FOCUS','COFFEE','CREATE')):
        xx=40*K
        for ch in t: d.text((xx,(74+k*43)*K),ch,font=fo,fill=(222,216,204)); xx+=d.textlength(ch,font=fo)+2.6*K
    d.line([(42*K,214*K),(188*K,214*K)],fill=(170,164,152),width=int(1.4*K)); fo=f('Inter-Medium',14)
    for k,t in enumerate(('GOOD COFFEE','GOOD PEOPLE','GOOD IDEAS')):
        xx=42*K
        for ch in t: d.text((xx,(238+k*24)*K),ch,font=fo,fill=(188,182,170)); xx+=d.textlength(ch,font=fo)+1.8*K
    dan('poster',I)
    # khung phim va nut phat (bien hop den)
    I,d,w,h=o('phim',(62,38,24)); g=Image.fromarray(np.round(srgb(go('#7a4d30','#3c2314',seed=61,vong=3,doc=8))*255).astype(np.uint8)).resize((w*K,w*K)).crop((0,0,w*K,h*K)); I.paste(g); d=ImageDraw.Draw(I); dan('phim',I)
    # o giua: vach vua am + dong MEDIA
    I,d,w,h=o('giua',(206,186,158)); v=be_tong(66)[:160,:384]; v=np.clip(v/v.mean(),.7,1.3); g=Image.fromarray(np.round(srgb(lin('#d2bfa4')*v)*255).astype(np.uint8)).resize((w*K,h*K),Image.LANCZOS); I.paste(g); d=ImageDraw.Draw(I); fo=f('Inter-ExtraBold',29); t='MEDIA'; L=sum(d.textlength(c_,font=fo) for c_ in t)+4*17*K; xx=(w*K-L)/2
    for ch in t: d.text((xx,109*K),ch,font=fo,fill=(40,24,15)); xx+=d.textlength(ch,font=fo)+17*K
    for s0,s1 in((12,(w-L/K)/2-14),((w+L/K)/2+14,w-12)): d.line([(s0*K,int(126.5*K)),(s1*K,int(126.5*K))],fill=(40,24,15),width=10)
    dan('giua',I)
    # may quay phim
    I,d,w,h=o('mayquay',(70,44,28)); I.paste(g0:=Image.fromarray(np.round(srgb(go('#6d4429','#38200f',seed=63,vong=3,doc=8))*255).astype(np.uint8)).resize((w*K*2,w*K*2)).crop((0,0,w*K,h*K))); d=ImageDraw.Draw(I); m=(228,140,66)
    for cx,cy,rr in((44,48,15),(74,46,12)): d.ellipse([(cx-rr)*K,(cy-rr)*K,(cx+rr)*K,(cy+rr)*K],fill=m); d.ellipse([(cx-5)*K,(cy-5)*K,(cx+5)*K,(cy+5)*K],fill=(70,44,28))
    d.rounded_rectangle([32*K,64*K,80*K,90*K],radius=4*K,fill=m); d.polygon([(80*K,74*K),(94*K,66*K),(94*K,90*K),(80*K,82*K)],fill=m)
    for xx in(38,56,74): d.line([(56*K,90*K),(xx*K,134*K)],fill=m,width=int(3*K))
    dan('mayquay',I)
    # ban phim may tinh
    I,d,w,h=o('bp',(158,160,162))
    d.rounded_rectangle([14*K,10*K,226*K,92*K],radius=5*K,fill=(30,31,33))
    for j in range(5):
        for i in range(14): d.rounded_rectangle([(17+i*14.9)*K,(13+j*15.7)*K,(29.6+i*14.9)*K,(26.4+j*15.7)*K],radius=2*K,fill=(48,50,53))
    d.rounded_rectangle([78*K,100*K,162*K,152*K],radius=5*K,fill=(170,172,174),outline=(140,142,144),width=K); dan('bp',I)
    for t,nen,ch,mau in(('sach1',(52,56,54),'HỶ',(226,214,190)),('sach2',(214,203,180),'喜',(178,63,53))):
        I,d,w,h=o(t,nen); d.rectangle([10*K,10*K,(w-10)*K,(h-10)*K],outline=mau,width=2*K)
        if ch=='HỶ': d.text((w*K/2,h*K/2),ch,font=f('InterDisplay-Light',44),fill=mau,anchor='mm')
        else: d.ellipse([34*K,54*K,86*K,106*K],fill=mau)
        dan(t,I)
    # bang trang ve phan canh
    I,d,w,h=o('bang',(243,242,238)); fo=f('Inter-SemiBold',20); d.text((26*K,18*K),'Phân cảnh',font=fo,fill=(40,60,84))
    for j in range(2):
        for i in range(4):
            x0,y0=26+i*150,58+j*126; d.rectangle([x0*K,y0*K,(x0+132)*K,(y0+78)*K],outline=(52,56,60),width=2*K); q=(i+j*4)%4; hz=y0+50
            if q==0: d.line([(x0*K,hz*K),((x0+132)*K,(hz-6)*K)],fill=(90,94,98),width=2*K); d.ellipse([(x0+84)*K,(y0+14)*K,(x0+106)*K,(y0+36)*K],outline=(198,87,43),width=2*K)
            if q==1: d.ellipse([(x0+50)*K,(y0+16)*K,(x0+76)*K,(y0+42)*K],outline=(52,56,60),width=2*K); d.arc([(x0+34)*K,(y0+42)*K,(x0+92)*K,(y0+110)*K],180,360,fill=(52,56,60),width=2*K)
            if q==2: d.line([(x0*K,(y0+78)*K),((x0+62)*K,(y0+34)*K),((x0+132)*K,(y0+78)*K)],fill=(90,94,98),width=2*K); d.line([((x0+62)*K,(y0+34)*K),((x0+62)*K,y0*K)],fill=(90,94,98),width=2*K)
            if q==3:
                for z in(38,84): d.ellipse([(x0+z)*K,(y0+20)*K,(x0+z+20)*K,(y0+40)*K],outline=(52,56,60),width=2*K); d.arc([(x0+z-12)*K,(y0+40)*K,(x0+z+32)*K,(y0+96)*K],180,360,fill=(52,56,60),width=2*K)
            for z in range(2): d.line([(x0*K,(y0+90+z*12)*K),((x0+r.uniform(60,124))*K,(y0+90+z*12)*K)],fill=(120,124,128),width=2*K)
    dan('bang',I)
    # man hinh dung phim, o trang, o dien
    I,d,w,h=o('vd',(24,26,28)); fm=Image.open(os.path.join(GOC,'public','cocodrama','app-player-vi.webp')).convert('RGB'); ww,hh=fm.size; fm=fm.crop((0,72,ww,72+int(ww*16/9))); c=fm.resize((int(80*K),int(142*K)),Image.LANCZOS); d.rectangle([92*K,8*K,276*K,154*K],fill=(12,13,14)); I.paste(c,(144*K,10*K)); d.rectangle([8*K,8*K,84*K,154*K],fill=(34,37,39)); d.rectangle([284*K,8*K,360*K,154*K],fill=(34,37,39))
    for j in range(4):
        for i in range(2): t_=fm.crop((int(ww*(.1+.1*i)),int(hh*(.08+.14*j)),int(ww*(.8+.1*i)),int(hh*(.2+.14*j)))).resize((int(32*K),int(24*K)),Image.LANCZOS); I.paste(t_,(int((13+i*36)*K),int((14+j*34)*K)))
    for j in range(9): d.rectangle([290*K,(16+j*15)*K,(290+r.integers(24,60))*K,(20+j*15)*K],fill=(96,102,104))
    for j,(m_,y0_) in enumerate((((87,101,82),166),((160,84,50),182),((58,80,110),198),((58,80,110),214),((120,112,92),230))):
        xx=30
        while xx<352: L_=int(r.integers(16,62)); L_=min(L_,356-xx); d.rectangle([xx*K,y0_*K,(xx+L_-2)*K,(y0_+12)*K],fill=tuple(int(q*r.uniform(.85,1.12)) for q in m_)); xx+=L_+(int(r.integers(4,26)) if r.random()<.25 else 0)
        d.rectangle([8*K,y0_*K,26*K,(y0_+12)*K],fill=(46,50,52))
    d.line([(196*K,160*K),(196*K,244*K)],fill=(236,230,216),width=int(1.4*K)); dan('vd',I); I,d,w,h=o('trang',nen); dan('trang',I)
    I,d,w,h=o('odien',(30,30,31)); [d.rounded_rectangle([(8+q*30)*K,20*K,(30+q*30)*K,64*K],radius=4*K,fill=(16,16,17),outline=(70,70,72),width=K) for q in range(3)]; dan('odien',I)
    return lin(np.asarray(im.resize((S,S),Image.LANCZOS)).astype(float)/255)
if __name__=='__main__':
    import sys; ra=sys.argv[1]; T={'gach':(gach,62),'qua-tram':(qua_tram,70),'go':(go_sang,72),'van-san':(van_san,72),'xuong-ca':(xuong_ca,72),'be-tong':(be_tong,66),'da-lat':(da_lat,70),'tham':(tham_soi,38),'dat':(dat,38),'vo-cay':(vo_cay,26),'vua':(vua,60),'vai':(lambda:__import__('be_mat').vai(n=150),26)}
    from scipy.ndimage import gaussian_filter; MUOT={'tham':.62,'vo-cay':.55,'dat':.6}
    for t in(sys.argv[2:] or list(T)+['la','bien']):
        if t=='la': B,Q=bang_la(); luu(ra,'la',B,q=72,alpha=Q)
        elif t=='bien': luu(ra,'bien',bang_bien(),q=82)
        else:
            A=T[t][0]()
            if t in MUOT: A=gaussian_filter(A,(MUOT[t],MUOT[t],0),mode='wrap')      # bo hat nho hon 1 diem: mat khong thay, anh nhe di mot phan ba
            luu(ra,t,A,q=T[t][1])
