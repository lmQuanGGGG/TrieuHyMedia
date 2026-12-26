import os,sys,json,io,numpy as np; S=os.environ['S']; sys.path.insert(0,S)
from diem import D; from lam_sac import ten; from PIL import Image
L=[l.strip() for l in open(S+'/ds.txt') if l.strip()]; CHI=sys.argv[1:]; O='renders/chieu-sau'
MU={}
for i in range(4):
    for l in open(f'{S}/log/sac{i}.log'):
        if 'mũ' in l: MU[l.split()[0]]=float(l.split()[-1])
DOI={'public/careers-hero-creator.jpg':'public/home/careers-hero-creator.jpg','public/careers-shoot.webp':'public/home/careers-shoot.webp','public/careers-team-moment.webp':'public/home/careers-team-moment.webp'}
def ghi(im,p,**k):
    b=io.BytesIO(); im.save(b,'WEBP',method=6,**k); open(p+'.tmp','wb').write(b.getvalue()); os.replace(p+'.tmp',p); return len(b.getvalue())
J=[]
for p in L:
    n=ten(p); f=f'{S}/sua/{n}.npy'; f=f if os.path.exists(f) else f'{S}/sac/{n}.npy'
    x=np.load(f); a=(x*255+.5).astype(np.uint8); im=Image.fromarray(a,'L'); q=f'{O}/anh/{n}.webp'
    rgb=im.convert('RGB'); k='không mất'; s=ghi(rgb,q,lossless=True,quality=100)
    for bac in (2,3,4):                       # nặng quá thì gộp bậc xám (vẫn không mất mép) thay vì nén mất
        if s<90000: break
        z=np.clip(np.round(a/bac)*bac,0,255).astype(np.uint8); s=ghi(Image.fromarray(z,'L').convert('RGB'),q,lossless=True,quality=100); k=f'bậc {bac}'
    g=Image.open(p); W,H=im.size; back=np.asarray(Image.open(q).convert('L')); 
    di=[]
    for t,u,v in D[n]:
        X,Y=min(W-1,round(u*W)),min(H-1,round(v*H)); di.append(dict(ten=t,x=round(u,3),y=round(v,3),sau=round(float(np.median(back[max(0,Y-2):Y+3,max(0,X-2):X+3]))/255,3)))
    di.sort(key=lambda d:-d['sau'])
    e=dict(goc=DOI.get(p,p),tep=f'anh/{n}.webp',rong=W,cao=H,coGoc=list(g.size),mu=MU[n],diem=di)
    if p in DOI: e['gocTrenMain']=p
    J.append(e); print(f'{n:24s}{s//1000:4d} KB  {k:10s} sai {np.abs(back.astype(int)-a).max():3d}  '+'  '.join(f"{d['ten']}={d['sau']}" for d in di))
    h=560; w=round(W*h/H); C=Image.new('RGB',(2*w,h)); C.paste(g.convert('RGB').resize((w,h),Image.LANCZOS),(0,0)); C.paste(im.convert('RGB').resize((w,h),Image.LANCZOS),(w,0)); ghi(C,f'{O}/soi/{n}.webp',quality=80)
open(O+'/anh.json.tmp','w').write(json.dumps(J,ensure_ascii=False,indent=1)); os.replace(O+'/anh.json.tmp',O+'/anh.json')
