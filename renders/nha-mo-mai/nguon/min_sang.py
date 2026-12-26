"""Dat anh sang da nuong len dinh.
1. Binh phuong toi thieu CO CHAN: gia tri tai dinh khop cac diem mau trong tam giac, nhung khong vuot khoi khoang cua cac mau gan dinh do.
   Khong chan thi canh bong den noi suy bi hut, hai dinh ben canh cho sang nhat rot xuong den.
2. Chia nho luoi dung cho noi suy sai nhieu nhat khi nhin tu cac moc may quay. Diem mau cu duoc gan lai vao tam giac moi nen khong can nuong lai."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
class Mon:
    """Mot mon khoi `dinh` cung cac diem mau: ti tam giac, bc trong tam, w dien tich, S gia tri (mau x nhom x 3)."""
    def __init__(s,m,ti,bc,w,S):
        s.m=m; s.ti=ti.copy(); s.bc=bc.copy(); s.S=S; s.toi=S.sum((1,2))<1e-4; s.w0=w; s.w=w*np.where(s.toi,.03,1)+1e-9; s.chia=0
        s.V,s.N,s.U,s.T,s.vm,s.mi=[m[k].copy() for k in('V','N','U','T','vm','mi')]
    def giai(s,chan=True,vong=40):
        k=np.round(np.concatenate([s.V*5000,s.N*40],1)).astype(np.int64)
        if s.m['loai']=='la': kk=np.arange(len(k)); un=len(k)
        else: _,kk=np.unique(k,axis=0,return_inverse=True); kk=kk.ravel(); un=kk.max()+1
        n=len(s.ti); Y=s.S.reshape(n,-1); C=kk[s.T[s.ti]]; A=sp.csr_matrix((s.bc.ravel(),(np.repeat(np.arange(n),3),C.ravel())),shape=(n,un)); AtW=A.T.multiply(s.w).tocsr(); M=(AtW@A).tocsr(); dg=np.asarray(AtW.sum(1)).ravel()
        T=kk[s.T]; E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); E=np.unique(np.sort(E,1),axis=0); E=E[E[:,0]!=E[:,1]]
        Nn=np.zeros((un,3)); Nn[kk]=s.N; cn=np.clip((Nn[E[:,0]]*Nn[E[:,1]]).sum(1),0,1)
        we=.05*(dg[E[:,0]]+dg[E[:,1]])/2*cn**4+1e-10; G=sp.csr_matrix((we,(E[:,0],E[:,1])),shape=(un,un)); G=G+G.T; H=(M+sp.diags(np.asarray(G.sum(1)).ravel())-G+sp.eye(un)*1e-12).tocsc(); b=np.asarray(AtW@Y)
        if not chan: X=np.maximum(sl.splu(H).solve(b),0)
        else:
            lo=np.full((un,Y.shape[1]),np.inf); hi=np.full_like(lo,-np.inf)
            for nguong in(.45,.2):              # mau nam gan dinh; dinh nao khong co thi noi rong
                r,c=np.where((s.bc>=nguong)&~s.toi[:,None]); v=C[r,c]; can=~np.isfinite(lo[:,0]) if nguong<.45 else np.ones(un,bool); q=can[v]; r,v=r[q],v[q]
                o=np.argsort(v,kind='stable'); r,v=r[o],v[o]
                if len(v): d=np.flatnonzero(np.r_[True,v[1:]!=v[:-1]]); u=v[d]; lo[u]=np.minimum.reduceat(Y[r],d,axis=0); hi[u]=np.maximum.reduceat(Y[r],d,axis=0)
            q=~np.isfinite(lo); lo[q]=0; hi[q]=np.inf; g=np.where(np.isfinite(hi),hi-lo,0); lo=np.maximum(lo-.12*g,.6*lo); hi=hi+.12*g
            D=np.maximum(H.diagonal(),1e-12)*.6; LU=sl.splu((H+sp.diags(D)).tocsc()); Z=np.clip(sl.splu(H).solve(b),lo,hi); u=np.zeros_like(Z)
            for _ in range(vong): X=LU.solve(b+D[:,None]*(Z-u)); Z=np.clip(X+u,lo,hi); u+=X-Z
            X=np.maximum(Z,0)
        s.den=X.reshape(un,*s.S.shape[1:])[kk]; s.du=(np.asarray(A@X)).reshape(s.S.shape); return s.den
    def diem(s): return (s.V[s.T[s.ti]]*s.bc[...,None]).sum(1),(s.N[s.T[s.ti]]*s.bc[...,None]).sum(1)
    def sai(s,canh,mau):
        """Sai so nhin thay cua tung diem mau: tong theo cac moc, dien tich tren hinh nhan binh phuong lech mau sRGB. mau: mau tung vat lieu va do duc."""
        P,N=s.diem(); e=np.zeros(len(P)); ab=mau[s.mi[s.ti],:3]; mo=mau[s.mi[s.ti],3]
        for m in canh:
            if s.m['roi'] in m['an']: continue
            d=P-m['mat']; l=np.linalg.norm(d,axis=1); z=d@m['f']; x=np.abs(d@m['r'])/np.maximum(z,1e-6); y=np.abs(d@m['u'])/np.maximum(z,1e-6); cos=np.abs((d*N).sum(1))/l if s.m['loai']!='thuong' else -(d*N).sum(1)/l
            q=(z>.05)&(x<m['tx']*1.05)&(y<m['ty']*1.05)&(cos>.02)
            if not q.any(): continue
            h=m['he'][None,:,None]; a=srgb((s.S[q]*h).sum(1)*ab[q]); b=srgb((s.du[q]*h).sum(1)*ab[q]); e[q]+=np.minimum(s.w0[q]*cos[q]/np.maximum(z[q],.4)**2*m['F']**2,4000)*((a-b)**2).mean(1)*mo[q]**2*np.where(s.toi[q],.03,1)
        return e
    def canh_chia(s,e,ngan=.13):
        """Moi canh hinh hoc: (loi, so dinh them, cac tam giac ke). Chi xet canh dai nhat cua tam giac con du mau."""
        _,p=np.unique(np.round(s.V*5000).astype(np.int64),axis=0,return_inverse=True); p=p.ravel(); T=s.T; nt=len(T); et=np.bincount(s.ti,e,nt); sm=np.bincount(s.ti,minlength=nt)
        L=np.stack([np.linalg.norm(s.V[T[:,(i+1)%3]]-s.V[T[:,i]],axis=1) for i in range(3)],1); K=np.stack([np.sort(np.stack([p[T[:,i]],p[T[:,(i+1)%3]]],1),1) for i in range(3)],1); q=p.max()+1; ma=K[...,0]*q+K[...,1]
        u,ng=np.unique(ma.ravel(),return_inverse=True); ng=ng.reshape(nt,3); dai=L>=L.max(1,keepdims=True)*.93; ok=(sm>=6)[:,None]&dai&(L>ngan); g=np.bincount(ng.ravel(),(et[:,None]*ok).ravel(),len(u))
        cap=np.stack([np.minimum(T,np.roll(T,-1,1)),np.maximum(T,np.roll(T,-1,1))],2).reshape(-1,2); c2=np.unique(np.c_[ng.ravel(),cap],axis=0); them=np.bincount(c2[:,0],minlength=len(u)); return g,them,ng
    def chia_canh(s,chon,ng):
        """Chia doi cac canh da chon (khong tam giac nao co hai canh duoc chon)."""
        t,i=np.where(np.isin(ng,chon)); T=s.T; a=T[t,i];b=T[t,(i+1)%3];c=T[t,(i+2)%3]; cap=np.stack([np.minimum(a,b),np.maximum(a,b)],1); u,k=np.unique(cap,axis=0,return_inverse=True); k=k.ravel(); m=len(s.V)+k; nt=len(T)
        N=s.N[u[:,0]]+s.N[u[:,1]]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); s.V=np.concatenate([s.V,(s.V[u[:,0]]+s.V[u[:,1]])/2]); s.N=np.concatenate([s.N,N]); s.U=np.concatenate([s.U,(s.U[u[:,0]]+s.U[u[:,1]])/2]); s.vm=np.concatenate([s.vm,s.vm[u[:,0]]])
        moi=np.full(nt,-1); moi[t]=nt+np.arange(len(t)); vi=np.zeros(nt,int); vi[t]=i; s.T=np.concatenate([T,np.stack([m,b,c],1)]); s.T[t]=np.stack([a,m,c],1); s.mi=np.concatenate([s.mi,s.mi[t]])
        q=np.flatnonzero(moi[s.ti]>=0); tt=s.ti[q]; r=np.arange(len(q)); B=s.bc[q]; wa=B[r,vi[tt]]; wb=B[r,(vi[tt]+1)%3]; wc=B[r,(vi[tt]+2)%3]; dau=wa>=wb
        s.bc[q]=np.where(dau[:,None],np.stack([wa-wb,2*wb,wc],1),np.stack([2*wa,wb-wa,wc],1)); s.ti[q]=np.where(dau,tt,moi[tt]); s.chia+=len(u); return len(u)
def dat(mons,canh,mau,them=0,vong=8,bao=True):
    """mons: list Mon. them: so dinh duoc phep them. Ghi ket qua vao tung mon."""
    for q in mons: q.giai()
    if them and canh:
        E=[q.sai(canh,mau[i]) for i,q in enumerate(mons)]; dau=sum(e.sum() for e in E); con=them
        for v in range(vong):
            han=max(con//(vong-v) if v<vong-1 else con,1); G=[]
            for i,q in enumerate(mons):
                if q.m['loai']=='la' or E[i].sum()<=0: continue
                g,th,ng=q.canh_chia(E[i]); j=np.flatnonzero(g>0); G.append(np.stack([g[j]/th[j],np.full(len(j),i),j,th[j]],1)); q._ng=ng
            if not G: break
            G=np.concatenate(G); G=G[np.argsort(-G[:,0])]; chon={}; ban={}; tong=0
            for _,i,j,th in G:
                if tong+th>han: break
                i,j=int(i),int(j); b=ban.setdefault(i,set()); t=np.flatnonzero((mons[i]._ng==j).any(1))
                if any(x in b for x in t): continue
                b.update(t.tolist()); chon.setdefault(i,[]).append(j); tong+=th
            if not chon: break
            for i,js in chon.items(): con-=mons[i].chia_canh(np.array(js),mons[i]._ng); mons[i].giai(); E[i]=mons[i].sai(canh,mau[i])
            if bao: print('  chia vong %d: them %d dinh, sai so con %.0f%%'%(v+1,them-con,100*sum(e.sum() for e in E)/dau),flush=True)
            if con<=0: break
    for q in mons:
        for k in('V','N','U','T','vm','mi','den'): q.m[k]=getattr(q,k)
