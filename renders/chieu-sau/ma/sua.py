# sửa bằng mặt nạ những chỗ mô hình sai
import numpy as np, cv2, os
from PIL import Image
S=os.environ['S']
def nap(n,src):
    x=np.load(f'{S}/sac/{n}.npy').astype(np.float32); H,W=x.shape
    return x,np.asarray(Image.open(src).convert('RGB').resize((W,H),Image.LANCZOS)).copy()
def ghi(n,x):
    np.save(f'{S}/sua/{n}.npy',x); Image.fromarray((x*255+.5).astype(np.uint8)).save(f'{S}/sua/{n}.png')
os.makedirs(S+'/sua',exist_ok=True)
# speaker: hai người mờ ở tiền cảnh phải bị nhoè thành vệt
n='speaker'; x,rgb=nap(n,'public/news/workshop-2709/speaker.webp'); H,W=x.shape
k=424/455
P=[(98,345),(88,262),(62,212),(58,150),(88,100),(125,74),(150,60),(180,68),(196,44),(240,30),(290,36),(342,63),(378,95),(358,120),(364,160),(357,200),(347,235),(362,290),(374,345)]
P=np.array([(600+a*k,380+b*k) for a,b in P],np.int32)
m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[P],1)
g=np.full((H,W),cv2.GC_BGD,np.uint8); e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))
g[cv2.dilate(m,e)>0]=cv2.GC_PR_BGD; g[m>0]=cv2.GC_PR_FGD; g[cv2.erode(m,e)>0]=cv2.GC_FGD
cv2.grabCut(rgb,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
f=((g==1)|(g==3)).astype(np.uint8); f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,e); f=cv2.medianBlur(f*255,7)>127
nc,lb,st,_=cv2.connectedComponentsWithStats(f.astype(np.uint8)); f=lb==1+np.argmax(st[1:,4])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# nền tường: khớp mặt phẳng từ vùng tường không dính vệt nhoè
nen=(xx>610)&(yy<430)&(x<.36)|((xx>975)&(yy>300))
A=np.c_[xx[nen],yy[nen],np.ones(nen.sum())]; c,*_=np.linalg.lstsq(A,x[nen],rcond=None); tuong=c[0]*xx+c[1]*yy+c[2]
vet=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(121,121)))>0
w=cv2.GaussianBlur((vet&(xx>628)).astype(np.float32),(0,0),6)
ghe=(x>.5)&(xx<655)                       # lưng ghế bên trái vệt giữ nguyên
y=np.where(ghe,x,x*(1-w)+tuong*w); y=np.where(f,np.clip(.90+.05*(yy-440)/250,0,1),y)
ghi(n,np.clip(y,0,1))
