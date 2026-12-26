"""Va khe ho: tim nhung mat ma may nhin thay TU PHIA SAU (long coc, dau ong ho, rong ghe) roi ghi vao mat-lung.json.
Trinh duyet bo mat sau nen cho do thanh lo thung; `Canh.va_lung` doc tep nay va them ban lat nguoc cua dung cac tam giac ay.
Chay: python -W ignore va_lung.py          do lai va ghi tep (them chu `phong` thi do phong chieu, ghi mat-lung-phong.json)
      python -W ignore va_lung.py kiem     chi do, sau khi da va (con bao nhieu diem ho o tung goc nhin)
Cach do: ban mot tia qua moi diem anh cua moi moc, doc duong bay va quanh nha luc dong, mo, nhac nua chung."""
import sys,os,math,json,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from multiprocessing import get_context
PHONG='phong' in sys.argv[1:]
if PHONG: import phong as canh
else: import nha as canh
TEP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'mat-lung-phong.json' if PHONG else 'mat-lung.json'); CAO={"mai-cafe":5.2,"mai-tren":9.5,"tang-tren":6.4,'':0}
NGUONG=6      # tam giac lo ra it hon ngan ay diem anh (khung ngang 960) thi thoi
def goc_nhin(C):
    M={m['ten']:m for m in C.moc}; L=[]
    if PHONG:                                   # doc loi giua, nhin thang, nhin cheo va ngoai lai
        L=[('moc-'+t,(m['mat'],m['nhin'],m['gocNgang']),{},960,1200) for t,m in M.items()]
        for i,p in enumerate(((.35,-6.9,1.7),(.2,-5.5,1.6),(0,-4,1.5),(0,-3,1.65),(0,-1.9,1.78))):
            for yaw in(-65,-30,0,30,65,180): a=math.radians(yaw); L.append(('dung%d-%d'%(i,yaw),(list(p),[p[0]+math.sin(a),p[1]+math.cos(a),p[2]-.2],78.),{},960,900))
        return L
    for t,m in M.items():
        if t=='tong-dem': continue
        c=(m['mat'],m['nhin'],m['gocNgang']); L.append(('moc-'+t,c,m['nhac'],960,1200))
        if t.startswith('anh') and m['nhac']: L.append(('khep-'+t,c,{},960,1200))
    def vong(ten_,n,el,r,nhac,lech=0,tam=(0,-.5,1.6),g=56):
        for i in range(n): a=2*math.pi*(i+lech)/n; e=math.radians(el); L.append(('%s-%02d'%(ten_,i),([tam[0]+r*math.cos(e)*math.cos(a),tam[1]+r*math.cos(e)*math.sin(a),tam[2]+r*math.sin(e)],tam,g),nhac,960,600))
    het={'mai-tren':1,'mai-cafe':1,'tang-tren':1}; vong('khep-thap',12,9,25,{}); vong('khep-cao',8,42,25,{},.5); vong('mo-cafe',8,42,24,{'mai-cafe':1},.5); vong('mo-tren',8,42,24,{'mai-tren':1,'mai-cafe':1},.5); vong('mo-het',8,42,24,het,.5); vong('nua',8,14,27,{'mai-tren':.45,'mai-cafe':.4,'tang-tren':.4})
    for t in('cafe','van-phong','tren'):
        a,b=M['cao-'+t],M['anh-'+t]; q=np.array(b['qua'],float); A,B=np.array(a['mat']),np.array(b['mat']); d1=A+(q-A)*.5
        for k in(.2,.35,.5,.6,.7,.8,.87,.92,.96): u=1-k; L.append(('bay-%s-%d'%(t,k*100),((u**3*A+3*u*u*k*d1+3*u*k*k*q+k**3*B).tolist(),(np.array(a['nhin'])*(1-k)+np.array(b['nhin'])*k).tolist(),a['gocNgang']+(b['gocNgang']-a['gocNgang'])*k),a['nhac'],960,1000))
    return L
def gom(C):
    Vs=[];Ts=[];ten=[];roi=[];o=0
    for i,m in enumerate(C.mon):
        if m['loai'] in('kinh','la'): continue
        for p in (m['phan'] if m['khoi']=='dinh' else m['mieng']): Vs.append(p.V);Ts.append(np.asarray(p.T)+o);o+=len(p.V);ten+=[i]*len(p.T);roi+=[m['roi']]*len(p.V)
    return np.concatenate(Vs),np.concatenate(Ts),np.array(ten),np.array(roi)
def do(viec):
    tv,(mat,nhin,g),nh,W,H=viec; X=V.copy()
    for q,a in nh.items(): X[roi==q,2]+=a*CAO[q]
    A,B,D=X[T[:,0]],X[T[:,1]],X[T[:,2]]; Nm=np.cross(B-A,D-A); b=BVHTree.FromPolygons(X.tolist(),T.tolist(),all_triangles=True)
    f=np.array(nhin,float)-mat; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); t=math.tan(math.radians(g)/2); O=Vector(mat); d={}
    for y in range(H):
        R=(f+u*((1-(y+.5)/H*2)*t*H/W)+r*(((np.arange(W)+.5)/W*2-1)*t)[:,None])
        for x,h in enumerate(R.tolist()):
            q=b.ray_cast(O,h); i=q[2]
            if i is not None and Nm[i]@h>0:
                z=d.setdefault(i,[0,[]]); z[0]+=1
                if len(z[1])<900: p=q[0]; p[2]-=nh.get(roi[T[i][0]],0)*CAO[roi[T[i][0]]]; z[1].append(tuple(p))
    return tv,d
if __name__=='__main__':
    kiem='kiem' in sys.argv[1:]; canh.VA=kiem; canh.dung(); C=canh.C; V,T,ten,roi=gom(C); L=goc_nhin(C); a=time.time(); tong={}; xem={}; theo={}; diem={}
    with get_context('fork').Pool(4) as P:
        for tv,d in P.imap_unordered(do,L):
            theo[tv]=sum(q[0] for q in d.values())
            for i,(n,pp) in d.items(): tong[i]=tong.get(i,0)+n; xem[i]=max(xem.get(i,(0,'')),(n,tv)); diem.setdefault(i,[]).extend((tv,)+p for p in pp)
    print('do %d goc nhin %.0fs; diem ho moi goc:'%(len(L),time.time()-a),dict(sorted(theo.items(),key=lambda q:-q[1])[:24]),'tong',sum(theo.values()))
    c=V[T].mean(1); g=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-12); ra={}; mat={}; nang=[]
    for i,n in sorted(tong.items(),key=lambda q:-q[1]):
        m=C.mon[ten[i]]
        if m['khoi']=='mat': mat.setdefault((m['ten'],tuple(np.round(g[i],1)+0.)),[]).append((n,xem[i],np.round(V[T[i]].min(0),2).tolist(),np.round(V[T[i]].max(0),2).tolist(),i)); continue
        nang.append((n,xem[i][0],m['ten'])); 
        if n>=NGUONG or xem[i][0]>=NGUONG/2: ra.setdefault(m['ten'],[]).append([int(round(q*1000)) for q in c[i]]+[int(round(q*100)) for q in g[i]])
    print('mat lon con ho (sua tay):')
    for k,z in sorted(mat.items(),key=lambda q:-sum(z[0] for z in q[1]))[:22]:
        P=[q for z_ in z for q in diem[z_[4]]]; print('  ',k[0],np.array(k[1]).tolist(),sum(q[0] for q in z)); o={}
        for q in P: o.setdefault(tuple(int(math.floor(w/.4)) for w in q[1:]),[]).append(q)
        for z_ in sorted(o.values(),key=lambda q:-len(q))[:5]: A=np.array([q[1:] for q in z_]); g_={}; [g_.__setitem__(q[0],g_.get(q[0],0)+1) for q in z_]; print('       ',len(z_),A.min(0).round(3).tolist(),A.max(0).round(3).tolist(),sorted(g_.items(),key=lambda q:-q[1])[:2])
    print('so tam giac theo nguong:',{q:sum(a>=q or b>=q/2 for a,b,_ in nang) for q in(3,4,6,8,10,12,16,20,30)})
    so={k:len(z) for k,z in ra.items()}; print('mon nho:',sum(so.values()),'tam giac',so)
    if not kiem and 'xem' not in sys.argv[1:]:
        with open(TEP+'.tam','w') as f: f.write('{\n'+',\n'.join('"%s":%s'%(k,json.dumps(z,separators=(',',':'))) for k,z in sorted(ra.items()))+'\n}\n')
        os.replace(TEP+'.tam',TEP); print('ghi',TEP,os.path.getsize(TEP))
