"""Do khe ho ngay tren hinh trinh duyet ve ra: nen to hong tim, moi vat to den (tat het den), diem nao lo nen thanh vet manh la co khe.
Khac voi va_lung.py (tim mat trai), tep nay bat duoc ca vet nut do hai mieng giap nhau ma khong chung dinh, va khe giua canh cua voi khung.
Chay: python -W ignore khe_ho.py ../out-nha <thu muc tam> [so goc toi da]       in theo cap mon ke nhau, nhieu diem truoc.
`SAT`: moi mat quanh vet deu o gan nhau, tuc khe that. `xuyen`: khoang trong giua cac thanh khung, thuong la dung."""
import bpy,sys,os,json,math,subprocess,numpy as np
from PIL import Image
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.ndimage import binary_erosion,binary_dilation,label,find_objects
DAY=os.path.dirname(os.path.abspath(__file__)); CAO={"mai-cafe":5.2,"mai-tren":9.5,"tang-tren":6.4,'':0}; W,H=1280,800
def goc(J):
    M={m['ten']:m for m in J['moc']}; L=[]
    for t,m in M.items():
        if t!='tong-dem': L.append(('moc-'+t,m['mat'],m['nhin'],m['gocNgang'],m.get('nhac',{})))
        if t.startswith('anh') and m.get('nhac'): L.append(('khep-'+t,m['mat'],m['nhin'],m['gocNgang'],{}))
    if 'tong' not in M:
        for i,p in enumerate(((.35,-6.9,1.7),(.2,-5.5,1.6),(0,-4,1.5),(0,-3,1.65),(0,-1.9,1.78))):
            for y in(-65,-30,0,30,65,180): a=math.radians(y); L.append(('dung%d-%d'%(i,y),list(p),[p[0]+math.sin(a),p[1]+math.cos(a),p[2]-.2],78.,{}))
        return L
    def vong(ten,n,el,r,nhac,lech=0,tam=(0,-.5,1.6),g=56):
        for i in range(n): a=2*math.pi*(i+lech)/n; e=math.radians(el); L.append(('%s-%02d'%(ten,i),[tam[0]+r*math.cos(e)*math.cos(a),tam[1]+r*math.cos(e)*math.sin(a),tam[2]+r*math.sin(e)],list(tam),g,nhac))
    het={'mai-tren':1,'mai-cafe':1,'tang-tren':1}; vong('khep-thap',8,9,25,{}); vong('khep-cao',8,42,25,{},.5); vong('mo-het',8,42,24,het,.5); vong('mo-tren',8,42,24,{'mai-tren':1,'mai-cafe':1},.5)
    for t in('cafe','van-phong','tren'):
        a,b=M['cao-'+t],M['anh-'+t]; q=np.array(b['qua'],float); A,B=np.array(a['mat']),np.array(b['mat']); d1=A+(q-A)*.5
        for k in(.2,.35,.5,.65,.8,.9,.96): u=1-k; L.append(('bay-%s-%d'%(t,k*100),(u**3*A+3*u*u*k*d1+3*u*k*k*q+k**3*B).tolist(),(np.array(a['nhin'])*(1-k)+np.array(b['nhin'])*k).tolist(),a['gocNgang']+(b['gocNgang']-a['gocNgang'])*k,a['nhac']))
    return L
def doc(out,J):
    lo,hi=np.array(J['hop']['min']),np.array(J['hop']['max']); S={}
    for k in('mat','dinh'):
        q=J[k]; b=open(os.path.join(out,q['tep']),'rb').read(); n=q['soDinh']; S[k]=(lo+(np.frombuffer(b,'<i2',n*4,q['luong']['viTri'][0]).reshape(-1,4)[:,:3]+32767.)/65534*(hi-lo),np.frombuffer(b,'<u4',q['soChiSo'],q['luong']['chiSo'][0]).reshape(-1,3))
    V=[];ten=[];roi=[]
    for i,m in enumerate(J['mon']):
        if m['loai']=='kinh': continue
        X,I=S[m['khoi']]; t=X[I[m['chiSoTu']//3:(m['chiSoTu']+m['soChiSo'])//3]]; V.append(t); ten+=[i]*len(t); roi+=[m['nhomRoi']]*len(t)
    return np.concatenate(V),np.array(ten),np.array(roi)
if __name__=='__main__':
    out,tam=sys.argv[1],sys.argv[2]; os.makedirs(tam,exist_ok=True); J=json.load(open(os.path.join(out,'canh.json'))); L=goc(J)[:int(sys.argv[3]) if len(sys.argv)>3 else None]
    v=[dict(ra=os.path.join(tam,g[0]+'.png'),cam=dict(mat=g[1],nhin=g[2],gocNgang=g[3]),he={},nhac=g[4]) for g in L]; json.dump(dict(w=W,h=H,nenLa=1,viec=v),open(os.path.join(tam,'viec.json'),'w'))
    subprocess.run(['node',os.path.join(DAY,'chup.cjs'),out,os.path.join(tam,'viec.json')],check=True); V0,ten,roi=doc(out,J); K={}; tong={}; bvh={}
    for tv,mat,nhin,g,nh in L:
        a=np.asarray(Image.open(os.path.join(tam,tv+'.png')).convert('RGB')).astype(int); m=(a[...,0]>84)&(a[...,2]>84)&(a[...,1]<60); day=binary_dilation(binary_erosion(m,np.ones((4,4))),np.ones((7,7))); m&=~day
        if not m.any(): continue
        kh=json.dumps(nh,sort_keys=True)
        if kh not in bvh:
            X=V0.copy()
            for q,h in nh.items(): X[roi==q,:,2]+=h*CAO[q]
            bvh={kh:BVHTree.FromPolygons(X.reshape(-1,3).tolist(),np.arange(len(X)*3).reshape(-1,3).tolist(),all_triangles=True)}
        b=bvh[kh]; f=np.array(nhin,float)-mat; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); t=math.tan(math.radians(g)/2); O=Vector(mat)
        lb,n=label(m,np.ones((3,3)))
        for i,sl in enumerate(find_objects(lb)):
            yy,xx=np.nonzero(lb[sl]==i+1); yy+=sl[0].start; xx+=sl[1].start; k=len(yy)//2; ds=[]
            for dy,dx in((-2.2,0),(2.2,0),(0,-2.2),(0,2.2),(-2,-2),(2,2),(-2,2),(2,-2)):
                q=b.ray_cast(O,(f+u*((1-(yy[k]+.5+dy)/H*2)*t*H/W)+r*(((xx[k]+.5+dx)/W*2-1)*t)).tolist())
                if q[2] is not None: ds.append((q[3],J['mon'][ten[q[2]]]['ten'],J['mon'][ten[q[2]]]['loai'],tuple(np.round(q[0],2))))
            if len(ds)<5 or any(d[2]=='la' for d in ds): continue          # canh vat ra troi hay khe giua la: khong phai loi
            ds.sort(); c=('SAT ' if ds[-1][0]-ds[0][0]<.35 else 'xuyen ')+' + '.join(sorted({d[1] for d in ds})); z=K.setdefault(c,[0,0,[]]); z[0]+=len(yy); z[1]+=1; tong[tv]=tong.get(tv,0)+len(yy)
            z[2].append((len(yy),tv,(int(xx[k]),int(yy[k])),ds[0][3]))
    print('goc nhin',len(L),'tong diem',sum(tong.values()),dict(sorted(tong.items(),key=lambda q:-q[1])[:12]))
    for c,(n,s,l) in sorted(K.items(),key=lambda q:(q[0][0]=='x',-q[1][0]))[:60]: l.sort(key=lambda q:-q[0]); print('%5d diem %3d vet'%(n,s),c,[x for x in l[:3]])
