"""Ghep hinh Cycles dung thang voi hinh WebGL ve lai tu tep xuat, do do lech. Dung: python so_sanh.py out-phong /root/lam/tam/phong"""
import sys, json, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c): return np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def thu(f,k):
    """Thu hinh to gap k ve co thuong, trung binh trong khong gian tuyen tinh."""
    a=lin(np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255); h,w=a.shape[0]//k,a.shape[1]//k; a=a[:h*k,:w*k].reshape(h,k,w,k,3).mean((1,3)); Image.fromarray((srgb(a)*255).round().clip(0,255).astype(np.uint8)).save(f)
def lech(a,b):
    """Do lech vi tri toan hinh (tuong quan pha tren vien canh), sai khac trung binh, ti le sang."""
    A,B=[np.asarray(i.convert('L')).astype(float)/255 for i in(a,b)]; g=lambda q:np.hypot(*np.gradient(q)); Fa,Fb=np.fft.fft2(g(A)),np.fft.fft2(g(B)); R=Fa*np.conj(Fb); c=np.fft.ifft2(R/np.maximum(np.abs(R),1e-9)).real; y,x=np.unravel_index(c.argmax(),c.shape); y=y-A.shape[0] if y>A.shape[0]/2 else y; x=x-A.shape[1] if x>A.shape[1]/2 else x
    P,Q=[lin(np.asarray(i.convert('RGB')).astype(float)/255) for i in(a,b)]; D=np.abs(np.asarray(a.convert('RGB')).astype(float)-np.asarray(b.convert('RGB')).astype(float))
    return dict(dich=(int(x),int(y)),saiTB=round(float(D.mean()),2),sai95=round(float(np.percentile(D,95)),1),tiLeSang=round(float(Q.mean()/P.mean()),3))
def ghep(a,b,ra,ten,nh,ghi=''):
    w,h=a.size; c=Image.new('RGB',(w*2+12,h+34),(244,241,234)); c.paste(a,(0,34)); c.paste(b,(w+12,34)); d=ImageDraw.Draw(c)
    try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
    except OSError: f=ImageFont.load_default()
    d.text((8,8),ten+' · Cycles dựng thẳng'+ghi,fill=(27,36,34),font=f); d.text((w+20,8),'Vẽ lại bằng WebGL2 từ tệp xuất · sai trung bình %.1f/255, tỉ lệ sáng %.2f'%(nh['saiTB'],nh['tiLeSang']),fill=(27,36,34),font=f); c.save(ra+'.tam','JPEG',quality=90); os.replace(ra+'.tam',ra)
def chup(out,viec,tam,w=960,h=600,bang=False,nho=False,to=1):
    f=os.path.join(tam,'viec-%d.json'%os.getpid()); json.dump(dict(w=w,h=h,to=to,viec=viec,bang=bang,nho=int(nho)),open(f,'w')); r=subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'chup.cjs'),out,f],capture_output=True,text=True); print(r.stdout.strip(),r.stderr.strip()[-600:]); os.remove(f); assert r.returncode==0
    if to>1: [thu(v['ra'],to) for v in viec]
if __name__=='__main__':
    out,tam=sys.argv[1:3]; J=json.load(open(os.path.join(out,'canh.json'))); os.makedirs(os.path.join(out,'so-sanh'),exist_ok=True); viec=json.load(open(os.path.join(tam,'viec.json'))) if os.path.exists(os.path.join(tam,'viec.json')) else [dict(ten=m['ten'],moc=m['ten'],he=m.get('heSo') or J['heSoMau'],an=m.get('nuongKhi') or []) for m in J['moc']]
    for v in viec: v['ra']=os.path.join(tam,'gl-%s.png'%v['ten'])
    chup(out,viec,tam,to=3); tk={}
    for v in viec:
        a=os.path.join(tam,'cycles-%s.png'%v['ten']); b=Image.open(v['ra']).convert('RGB')
        if not os.path.exists(a): print('thieu',a); continue
        a=Image.open(a).convert('RGB'); tk[v['ten']]=lech(a,b); ghep(a,b,os.path.join(out,'so-sanh',v['ten']+'.jpg'),v['ten'],tk[v['ten']],', ngoài trời còn bóng mái (như lúc nướng)' if v.get('an') else ''); print(v['ten'],tk[v['ten']])
