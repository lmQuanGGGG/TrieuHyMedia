"""Be mat 1024x1024 lap lien mep, sRGB, khong co bong san trong anh. Dung bang numpy (nhieu loc theo tan so nen tu lap lien mep).
Moi ham tra ve anh TUYEN TINH (1024,1024,3); luu() ghi webp va nho mau trung binh de nhuom dung mau can."""
import numpy as np, os, json, math
from PIL import Image
S=1024
def lin(h):
    c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]) if isinstance(h,str) else np.array(h,float)
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
_f=np.fft.fftfreq(S)*S; _g=np.fft.rfftfreq(S)*S
def nhieu(seed,b=1.,kx=1.,ky=1.,lo=0.,hi=1e9,mem=.25):
    """Nhieu Gauss lap lien mep. b: do doc pho (1: min, 2: may); kx,ky: keo dai theo truc x,y; lo..hi: dai tan (so chu ky tren mot lan lap)."""
    r=np.random.default_rng(seed); F=np.fft.rfft2(r.standard_normal((S,S))); f=np.hypot(_g[None,:]*kx,_f[:,None]*ky); a=np.zeros_like(f); t=f>0
    a[t]=f[t]**-b
    a*=1/(1+np.exp(-(f-lo)/(max(lo,1)*mem*.3+1e-6))) if lo>0 else 1; a*=1/(1+np.exp(np.clip((f-hi)/(max(hi,1)*mem*.3),-60,60))) if hi<1e8 else 1; a[0,0]=0
    n=np.fft.irfft2(F*a,s=(S,S)); return (n-n.mean())/n.std()
def meo(A,dx,dy):
    """Lay mau A tai (x+dx,y+dy) diem anh, noi suy song tuyen, vong mep."""
    y,x=np.mgrid[0:S,0:S].astype(float); x=(x+dx)%S;y=(y+dy)%S; x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=x-x0;fy=y-y0;x1=(x0+1)%S;y1=(y0+1)%S;x0%=S;y0%=S
    if A.ndim==3: fx=fx[...,None];fy=fy[...,None]
    return A[y0,x0]*(1-fx)*(1-fy)+A[y0,x1]*fx*(1-fy)+A[y1,x0]*(1-fx)*fy+A[y1,x1]*fx*fy
def mo(A,s):
    """Lam mem Gauss, vong mep."""
    g=np.exp(-2*(np.pi*s/S)**2*(_g[None,:]**2+_f[:,None]**2))
    if A.ndim==2: return np.fft.irfft2(np.fft.rfft2(A)*g,s=(S,S))
    return np.stack([mo(A[...,k],s) for k in range(A.shape[2])],2)
def buoc(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def pha(a,b,t): return a+(b-a)*t[...,None]
XY=np.mgrid[0:S,0:S]; Y,X=XY[0]/S,XY[1]/S      # Y di xuong

# ------------------------------------------------ go: van chay theo truc doc
def go(mau_sang,mau_toi,seed=1,vong=7,doc=9.,lo_=.5,net=1.):
    """Go xe tam: van nui (vong nam bi keo dai) + soi + lo go. mau_*: sRGB hex."""
    w=nhieu(seed,2.1,1,doc,0,40); w2=nhieu(seed+1,1.6,1,doc*2.2,0,120)
    r=X*vong+w*.62+w2*.10; v=.5+.5*np.cos(2*np.pi*r); v=v**1.5                                  # vach van nam
    soi=nhieu(seed+2,.55,1,55,30,420); soi2=nhieu(seed+3,.4,1,26,140,500); lo=buoc(1.35,2.5,nhieu(seed+4,.25,1,16,170,500))
    may=nhieu(seed+5,1.8,1,3,0,14)
    t=.46+.30*(v-.45)*net+.085*soi+.045*soi2+.10*may; t=np.clip(t,0,1)
    c=pha(lin(mau_sang),lin(mau_toi),t); c*=(1-.42*lo_*lo)[...,None]; return c
# ------------------------------------------------ vai det
def vai(seed=11,n=170,tuong=.16):
    """Vai det thua soi to (trung tinh, de nhuom). n: so soi tren mot lan lap."""
    r=np.random.default_rng(seed); wx=X*n+nhieu(seed+6,1.2,1,6,0,60)*.10; wy=Y*n+nhieu(seed+7,1.2,6,1,0,60)*.10; ix=np.floor(wx).astype(int)%n; iy=np.floor(wy).astype(int)%n; fx=wx-np.floor(wx);fy=wy-np.floor(wy)
    tren=(ix+iy)%2==0; ax=r.normal(0,1,n)[ix]; ay=r.normal(0,1,n)[iy]; go_=np.where(tren,np.sin(np.pi*fx)*(.72+.28*np.sin(np.pi*fy)),np.sin(np.pi*fy)*(.72+.28*np.sin(np.pi*fx)))
    v=.62+.38*np.clip(go_,0,1)**.7; v=v*(1+.055*np.where(tren,ax,ay)); v*=1+.07*nhieu(seed+1,.5,1,1,60,480)+.045*nhieu(seed+2,1.6,1,1,0,40)
    v=v/v.mean(); v=1+(v-1)*tuong/.16; return np.repeat((v*.62)[...,None],3,2)
def nhung(seed=21):
    """Nhung: long min nga theo chieu doc, vet vuot rat nhe."""
    v=1+.07*nhieu(seed,.35,1,5,60,480)+.075*nhieu(seed+1,1.3,1,2.6,2,40)+.03*nhieu(seed+2,.2,1,1,200,500); return np.repeat((np.clip(v,.4,1.6)*.58)[...,None],3,2)
def tham_long(seed=31,n=96):
    """Tham long vong det: hang vong so le, moi vong lech sac mot chut."""
    r=np.random.default_rng(seed); wy=Y*n*1.0; iy=np.floor(wy).astype(int)%n; wx=X*n+(iy%2)*.5+nhieu(seed+3,1.,1,1,0,80)*.05; ix=np.floor(wx).astype(int)%n; fx=wx-np.floor(wx)-.5; fy=wy-np.floor(wy)-.5
    g=np.clip(1-(fx*fx+fy*fy)*2.6,0,1)**.6; a=r.normal(0,1,(n,n))[iy,ix]
    v=(.50+.50*g)*(1+.13*a)*(1+.10*nhieu(seed+1,.3,1,1,120,500))*(1+.05*nhieu(seed+2,1.7,1,1,0,30)); v/=v.mean(); return np.repeat((np.clip(v,.1,1.9)*.5)[...,None],3,2)
def vua(seed=41,hat=.035,may=.04):
    """Son nham / vua min trung tinh."""
    v=1+hat*nhieu(seed,.3,1,1,120,500)+may*nhieu(seed+1,1.7,1,1,0,60); return np.repeat((np.clip(v,.5,1.5)*.66)[...,None],3,2)

# ------------------------------------------------ luu
def luu(ra,ten,A,q=78,alpha=None):
    """A tuyen tinh. Ghi tex/<ten>.webp, tra ve trung binh tuyen tinh (de nhuom)."""
    os.makedirs(os.path.join(ra,'tex'),exist_ok=True); a8=np.round(srgb(A)*255).astype(np.uint8); p=os.path.join(ra,'tex',ten+'.webp')
    if alpha is not None:       # to muot mau vao phan trong suot: het vien sang quanh la, anh nhe hon mot nua
        from nuong import lap_muot
        a8=np.clip(np.round(lap_muot(a8.astype(np.float32),np.asarray(alpha)>.4)),0,255).astype(np.uint8); im=Image.fromarray(np.concatenate([a8,np.round(np.clip(alpha,0,1)*255).astype(np.uint8)[...,None]],2),'RGBA'); im.save(p+'.tam','WEBP',quality=q,method=6,exact=True,alpha_quality=60)
    else: Image.fromarray(a8).save(p+'.tam','WEBP',quality=q,method=6)
    os.replace(p+'.tam',p); B=np.asarray(Image.open(p).convert('RGB')).astype(float)/255; tb=lin(B).reshape(-1,3).mean(0)
    print('  tex %-10s %4d KB  tb %s'%(ten,os.path.getsize(p)//1024,np.round(srgb(tb)*255).astype(int))); return tb
def tb(ra,ten,_nho={}):
    """Mau trung binh (tuyen tinh) cua anh be mat, tinh thang tu tep webp."""
    p=os.path.join(ra,'tex',ten+'.webp')
    if p not in _nho: _nho[p]=lin(np.asarray(Image.open(p).convert('RGB')).astype(float)/255).reshape(-1,3).mean(0)
    return _nho[p]
def bo_phong(ra):
    luu(ra,'oc-cho',go('#8a5f41','#3a2114',seed=3,vong=6,doc=10,lo_=.8),q=74)
    luu(ra,'nhung',nhung(),q=66); luu(ra,'vai',vai(n=150),q=50); luu(ra,'tham',tham_long(),q=42); luu(ra,'vua',vua(),q=66)
if __name__=='__main__':
    import sys; ra=sys.argv[1]; bo_phong(ra)
