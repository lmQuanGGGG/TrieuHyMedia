"""Giai he so den de hinh 3D gan anh that nhat o bon moc `anh-*`, luc mai da khep lai (tran den nhu anh). Dung: python khop_anh.py ../out-nha <thu muc tam> [giai] [doi]
giai: chup tung nhom den bang WebGL, tim bo he so lech it nhat, ghi khop-anh.json canh tep nay (nha.py doc de dua vao canh.json).
doi : chup lai o trang thai `tanAnh` trong canh.json, dat canh anh that, ghi so-sanh/doi-anh-*.jpg."""
import json,os,sys,numpy as np
from PIL import Image
from scipy.optimize import minimize
from so_sanh import chup,lin
DAY=os.path.dirname(os.path.abspath(__file__)); GOC=os.path.join(DAY,'../../../public/hy-garden')
ANH={'anh-cafe':'coffee-workspace','anh-van-phong':'trieu-hy-office','anh-tren':'upstairs-workspace','anh-san':'front-yard'}
# nhom duoc dung o tung moc: (diem xuat phat, muc tran[, muc san]). Anh quan, van phong, san chup luc toi; anh tang tren chup cuoi chieu, sang troi tu tren cao
NHOM={'anh-cafe':{'den-nha':(1.,1.5),'den-vuon':(1.,1.6),'dem':(1.,1.6)},'anh-van-phong':{'den-nha':(1.,1.6),'den-vuon':(1.2,2.),'dem':(1.,1.6)},'anh-tren':{'den-nha':(1.,1.5),'den-vuon':(.3,.6),'troi':(.45,1.),'nang-trua':(.05,.4),'nang-chieu':(.1,.35)},'anh-san':{'den-vuon':(1.,1.6),'den-nha':(1.,1.4),'dem':(1.,1.8,.35),'troi':(.03,.10)}}
S=.25; CO=(16,12)          # chup o he so nho cho khoi chay trang; so tren luoi tho cho khoi le vai diem anh
sr=lambda c:255*np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def doc(p,co): a=lin(np.asarray(Image.open(p).convert('RGB')).astype(float)/255); h,w=a.shape[:2]; a=a[:h//co[1]*co[1],:w//co[0]*co[0]]; return a.reshape(co[1],h//co[1],co[0],w//co[0],3).mean((1,3))
def anhthat(t,co): return Image.open(os.path.join(GOC,ANH[t]+'.jpg')).convert('RGB').resize(co,Image.LANCZOS)
def giai(out,tam):
    J=json.load(open(os.path.join(out,'canh.json'))); V=[]
    for t in ANH:
        for n in NHOM[t]: V.append(dict(ra=os.path.join(tam,'n-%s-%s.png'%(t,n)),moc=t,he={n:S},nhac={},an=[]))
    chup(out,V,tam,512,384); K={}
    for t in ANH:                                          # do lech tinh theo mat nhin (sRGB), keo nhe ve diem xuat phat de he so khong lech la
        p=os.path.join(tam,'that-%s.png'%t); anhthat(t,(512,384)).save(p); y=doc(p,CO); N=list(NHOM[t]); A=np.stack([doc(os.path.join(tam,'n-%s-%s.png'%(t,n)),CO)/S for n in N],-1); x0,tran,day=np.array([(NHOM[t][n]+(0.,))[:3] for n in N]).T; ve=lambda x:sr(np.clip(A@np.clip(x,day,tran),0,1))
        f=lambda x:np.abs(ve(x)-sr(y)).mean()+.6*(((x-x0)/x0)**2).mean()+40*np.maximum(0,np.maximum(day-x,x-tran)).sum(); r=min((minimize(f,x0*k,method='Nelder-Mead',options=dict(maxiter=2500,xatol=.002,fatol=.002)) for k in(1.,.7)),key=lambda r:r.fun); x=np.clip(r.x,day,tran)
        K[t]={n:round(float(v),3) for n,v in zip(N,x)}; print(t,K[t],'lech %.1f -> %.1f / 255, sang anh %.0f ve %.0f'%(np.abs(ve(x0)-sr(y)).mean(),np.abs(ve(x)-sr(y)).mean(),sr(y).mean(),ve(x).mean()))
    json.dump(K,open(os.path.join(DAY,'khop-anh.json'),'w'),indent=1)
def doi(out,tam):
    J=json.load(open(os.path.join(out,'canh.json'))); V=[dict(ra=os.path.join(tam,'d-%s.png'%m['ten']),moc=m['ten'],he=m['tanAnh']['heSo'],nhac=m['tanAnh']['nhac'],an=[]) for m in J['moc'] if m.get('tanAnh')]; chup(out,V,tam,1200,900,to=2)
    for v in V:
        a=anhthat(v['moc'],(800,600)); b=Image.open(v['ra']).convert('RGB').resize((800,600),Image.LANCZOS); W=Image.new('RGB',(1608,600),(244,241,234)); W.paste(a,(0,0)); W.paste(b,(808,0)); p=os.path.join(out,'so-sanh','doi-%s.jpg'%v['moc']); W.save(p+'.tam','JPEG',quality=88); os.replace(p+'.tam',p); print(p,'sang tb anh %.0f, ve %.0f'%(np.asarray(a).mean(),np.asarray(b).mean()))
if __name__=='__main__':
    out,tam=sys.argv[1:3]; v=sys.argv[3:] or ['giai','doi']; os.makedirs(tam,exist_ok=True); os.makedirs(os.path.join(out,'so-sanh'),exist_ok=True)
    if 'giai' in v: giai(out,tam)
    if 'doi' in v: doi(out,tam)
