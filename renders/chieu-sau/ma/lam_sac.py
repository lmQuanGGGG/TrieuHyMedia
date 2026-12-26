# Từ chiều sâu thô -> ảnh xám 1024 mép sắc theo ảnh gốc. Dùng: python lam_sac.py [ten ...]
import numpy as np, cv2, os, sys, json, unicodedata, re
from PIL import Image
S=os.environ['S']; OUT=os.environ.get('OUT',S+'/sac'); os.makedirs(OUT,exist_ok=True)
def ten(p):
    b=os.path.splitext(os.path.basename(p))[0].lower()
    b=unicodedata.normalize('NFD',b.replace('đ','d')); b=''.join(c for c in b if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+','-',b).strip('-')
def hop(d1,d2,W,H):
    # d1: thô 1022 (ổn định toàn cục), d2: thô 1512 (chi tiết). Căn d2 theo d1 rồi lấy tần thấp của d1.
    A=cv2.resize(d1,(W,H),interpolation=cv2.INTER_LINEAR); B=cv2.resize(d2,(W,H),interpolation=cv2.INTER_AREA if d2.shape[1]>W else cv2.INTER_LINEAR)
    k,c=np.polyfit(B[::4,::4].ravel(),A[::4,::4].ravel(),1); B=(B*k+c).astype(np.float32); A=A.astype(np.float32)
    r=cv2.ximgproc.guidedFilter(guide=B,src=(A-B),radius=max(W,H)//16,eps=(0.02*(A.max()-A.min()))**2)
    return B+r
def lam(rgb,d,tran=.012,vong=5):
    """Mép sắc: bộ lọc sốc, phía nào (gần/xa) do guided filter theo màu ảnh gốc quyết định."""
    lo,hi=np.percentile(d,.15),np.percentile(d,99.85); d=np.clip((d-lo)/(hi-lo),0,1).astype(np.float32)
    g=rgb.astype(np.float32)/255
    gf=cv2.ximgproc.guidedFilter(guide=g,src=d,radius=3,eps=6e-5)
    e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)); c=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
    giua=(cv2.dilate(d,e)+cv2.erode(d,e))/2          # mức giữa của hai phía mép
    s=.55*(gf-giua)+.45*(d-giua)                     # >0: thuộc phía gần
    s=cv2.GaussianBlur(s,(0,0),.7)
    x=d.copy()
    for i in range(vong):
        n=cv2.dilate(x,c); f=cv2.erode(x,c)
        # chỉ đẩy ở chỗ dốc; mặt phẳng nghiêng thoải (sàn, bàn) giữ nguyên
        m=np.clip((n-f-tran)/(tran*1.2),0,1)
        x=x*(1-m)+np.where(s>0,n,f)*m
    return np.clip(cv2.medianBlur(x.astype(np.float32),3),0,1)
def gian(x,goi=None):
    """Giãn dải: nén mềm phần quá gần (nếu có 'goi'), rồi mũ sao cho trung vị về khoảng 0,42."""
    if goi:                                   # goi: mức mà từ đó trở lên coi như sát ống kính
        x=np.where(x<goi, x/goi*.86, .86+.14*(x-goi)/(1-goi))
    md=float(np.median(x)); mu=float(np.clip(np.log(.42)/np.log(max(md,1e-3)),.5,1.0)) if md<.42 else 1.0
    y=np.clip(x,0,1)**mu; lo,hi=np.percentile(y,.1),np.percentile(y,99.9)
    return np.clip((y-lo)/(hi-lo),0,1), round(mu,3)
GOI={'company-logo':.30,'small-room':.45}
if __name__=='__main__':
    L=[l.strip() for l in open(os.environ.get('DS',S+'/ds.txt')) if l.strip()]
    for p in L:
        n=ten(p); b=os.path.splitext(os.path.basename(p))[0].lower().replace(' ','-')
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        f1=f'{S}/raw/{b}.1022.npy'; f2=f'{S}/raw/{b}.1512.npy'
        if not(os.path.exists(f1) and os.path.exists(f2)): print('thiếu',n); continue
        im=Image.open(p).convert('RGB'); k=1024/max(im.size); W,H=round(im.width*k),round(im.height*k)
        rgb=np.asarray(im.resize((W,H),Image.LANCZOS)).copy()
        x,mu=gian(lam(rgb,hop(np.load(f1),np.load(f2),W,H)),GOI.get(n))
        np.save(f'{OUT}/{n}.npy',x); Image.fromarray((x*255+.5).astype(np.uint8)).save(f'{OUT}/{n}.png')
        print(n,(W,H),'mũ',mu,flush=True)
