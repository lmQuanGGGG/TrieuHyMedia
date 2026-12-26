"""Canh Blender, nuong anh sang theo nhom den, khu hat, xuat canh.json + *.bin + *.webp, dung hinh doi chieu.
Cong thuc trong trinh duyet: mau = beMat * tong_k(heSo_k*S_k) + phat*anh*heSo[phatNhom]   (khong gian tuyen tinh)."""
import bpy, numpy as np, os, json, math, time, sys
from mathutils import Vector
from luoi import *

def lin(h):
    """'#rrggbb' hoac (r,g,b) sRGB 0..1 -> tuyen tinh."""
    c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]) if isinstance(h,str) else np.array(h,float)
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def lin_(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)

class Canh:
    def __init__(s,ten,ra,tam,co_=2048,diem=.014):
        s.ten=ten;s.ra=ra;s.tam=tam;s.co=co_;s.diem=diem;s.vl={};s.tex=[];s.mon=[];s.den={};s.moc=[];s.ch={};s.hs={}
        s.nen={};s.nenmau=np.ones(3)      # S cua tung nhom tren dat trong xa nha; mau dat (tuyen tinh)
        os.makedirs(ra,exist_ok=True);os.makedirs(tam,exist_ok=True)
    def vatlieu(s,ten,mau='#ffffff',anh=None,bong=0.,phat=None,phatNhom=None,mo=None,la=False,phim=None,sang=1.):
        """mau: sRGB. phat: mau phat sang tuyen tinh. mo: do duc cua kinh. sang: he so mau khi may quay nhin (bu cho tam mo mong), khong doi luc nuong."""
        s.vl[ten]=dict(mau=lin(mau),anh=anh,bong=bong,phat=np.array(phat if phat is not None else (0,0,0),float),phatNhom=phatNhom,mo=mo,la=la,phim=phim,sang=sang)
        if anh is not None and anh not in s.tex: s.tex.append(anh)
        return ten
    def them(s,ten,ds,khoi='dinh',loai='thuong',roi='',ch='A',khongbong=False):
        """Them mot mon. ch: cau hinh canh luc nuong (xem s.ch)."""
        if khoi=='mat': L=[]; [L.append(q) if isinstance(q,Mieng) else L.extend(q) for q in (ds if isinstance(ds,(list,tuple)) else [ds])]; s.mon.append(dict(ten=ten,khoi=khoi,loai=loai,roi=roi,ch=ch,mieng=L))
        else:
            # la co lo va kinh phai nam o mon rieng de trinh duyet ve dung cach
            nh={'thuong':[],'la':[],'kinh':[]}; k=dict(khoi=khoi,roi=roi,ch=ch,khongbong=khongbong)
            for p in gop(ds): v=s.vl.get(p.m,{}); nh['thuong' if loai=='man' else 'la' if v.get('la') else 'kinh' if v.get('mo') is not None else 'thuong'].append(p)
            co_=[q for q in nh if nh[q]]
            for q in co_: s.mon.append(dict(ten=ten if q==co_[0] else ten+'-'+q,loai=loai if loai=='man' else q,phan=nh[q],**k))
    def va_lung(s,tep,lui=.0006):
        """Them ban lat nguoc cho cac tam giac ma may nhin thay tu phia sau (danh sach do bang va_lung.py: trong tam mm, phap tuyen x100)."""
        if not os.path.exists(tep): return
        J=json.load(open(tep)); n=0; hut=0
        for m in s.mon:
            K=J.get(m['ten']); 
            if not K or m['khoi']!='dinh' or m['loai']!='thuong': continue
            K=np.array(K,float); con=np.ones(len(K),bool)
            for p in list(m['phan']):
                A,B,C=p.V[p.T[:,0]],p.V[p.T[:,1]],p.V[p.T[:,2]]; g=np.cross(B-A,C-A); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-12); c=(A+B+C)/3; chon=[]
                for i,q in enumerate(K):
                    if con[i]:
                        z=np.where((np.abs(c-q[:3]/1000).max(1)<.0015)&(g@(q[3:]/100)>.95))[0]
                        if len(z): chon.append(z[0]); con[i]=False
                if chon: T=p.T[sorted(set(chon))]; u,ng=np.unique(T,return_inverse=True); n+=len(T); m['phan'].append(Phan(p.V[u]-p.N[u]*lui,-p.N[u],p.U[u],ng.reshape(-1,3)[:,::-1],p.m))
            m['phan']=gop(m['phan']); hut+=con.sum()
        print('VA LUNG them',n,'tam giac mat sau, khong khop',hut,flush=True)
    def cat_khuat(s,gan=.075,tia=24,thoat=2,bao=True):
        """Bo cac tam giac ap sat vat khac: tai bon diem thu, gan het tia phia mat truoc deu cham vat trong `gan` met
        (cho phep `thoat` tia lot ra). Tam giac bi loai con duoc thu lai doc ba canh, cach canh 1,5 mm va 4 mm: vien man hinh, khung canh tu, chan tuong
        chi ho mot dai hep nen bon diem kia khong thay. Chi xet vat chan cung cum roi, vi cum khac se duoc nhac di."""
        from mathutils.bvhtree import BVHTree
        r=np.random.default_rng(2); D=r.normal(size=(tia,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); tr=sau=vot=0
        for roi in sorted({m['roi'] for m in s.mon}):
            Vs=[];Ts=[];o=0
            for m in s.mon:
                if m['roi']!=roi or m['loai']!='thuong': continue
                for p in (m['phan'] if m['khoi']=='dinh' else m['mieng']): Vs.append(p.V);Ts.append(p.T+o);o+=len(p.V)
            if not Vs: continue
            b=BVHTree.FromPolygons(np.concatenate(Vs).tolist(),np.concatenate(Ts).tolist(),all_triangles=True)
            for m in s.mon:
                if m['roi']!=roi or m['loai']!='thuong' or m['khoi']!='dinh': continue
                for p in m['phan']:
                    A,B,C=p.V[p.T[:,0]],p.V[p.T[:,1]],p.V[p.T[:,2]]; g=np.cross(B-A,C-A); l=np.linalg.norm(g,axis=1); n=g/np.maximum(l,1e-12)[:,None]; c=(A+B+C)/3; giu=np.ones(len(p.T),bool); tr+=len(p.V)
                    for i in range(len(p.T)):
                        ho=False; H=D+n[i]*1.02; H/=np.linalg.norm(H,axis=1,keepdims=True)
                        for q in (c[i],c[i]+(A[i]-c[i])*.85,c[i]+(B[i]-c[i])*.85,c[i]+(C[i]-c[i])*.85):
                            q=q+n[i]*2e-4; k=0
                            for h in H:
                                if b.ray_cast(q,h,gan)[0] is None:
                                    k+=1
                                    if k>thoat: break
                            if k>thoat: ho=True;break
                        if not ho:                                  # dai ho hep doc canh
                            K=(A[i],B[i],C[i]); hh=l[i]/max(max(np.linalg.norm(K[(z+1)%3]-K[z]) for z in range(3)),1e-9)
                            for z in range(3):
                                a_,b_,c_=K[z],K[(z+1)%3],K[(z+2)%3]; e=b_-a_; le=np.linalg.norm(e)
                                if le<.012: continue
                                e=e/le; v=c_-a_; v=v-e*(v@e); lv=np.linalg.norm(v); v=v/max(lv,1e-9); so=min(max(int(le/.035),2),40)
                                for t_ in (np.arange(so)+.5)/so:
                                    for sau_ in (.0015,.004):
                                        if sau_*2.2>lv: continue
                                        k_=sau_/lv; q=a_*(1-t_)*(1-k_)+b_*t_*(1-k_)+c_*k_+n[i]*2e-4; k=0
                                        for j,h in enumerate(H):
                                            if b.ray_cast(q,h,gan)[0] is None:
                                                k+=1
                                                if k>thoat+2: break
                                            elif j==9 and k==0: break
                                        if k>thoat+2: ho=True;break
                                    if ho: break
                                if ho: break
                            vot+=ho
                        giu[i]=ho
                    if not giu.all():
                        p.T=p.T[giu]; u,ng=np.unique(p.T,return_inverse=True); p.V,p.N,p.U=p.V[u],p.N[u],p.U[u]; p.T=ng.reshape(-1,3)
                    sau+=len(p.V)
                m['phan']=[p for p in m['phan'] if len(p.T)]
        s.mon=[m for m in s.mon if m['khoi']=='mat' or m['phan']]
        if bao: print('CAT KHUAT dinh %d -> %d, giu lai %d tam giac ho mot dai hep'%(tr,sau,vot),flush=True)
    def nhom(s,ten,*den): s.den.setdefault(ten,[]).extend(den)

    # ------------------------------------------------ lap canh Blender
    def lap(s,kinh=False):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.max_bounces=8;c.diffuse_bounces=6;c.transparent_max_bounces=16;c.caustics_reflective=False;c.caustics_refractive=False
        c.sample_clamp_indirect=8; c.use_light_tree=True; sc.render.use_persistent_data=True; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
        s.bw=bpy.data.worlds.new('w'); sc.world=s.bw; s.bw.use_nodes=True; nt=s.bw.node_tree; nt.nodes.clear(); N=nt.nodes.new
        g=N('ShaderNodeBackground'); g.name='troi'; g2=N('ShaderNodeBackground'); g2.name='nen'; lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); ra=N('ShaderNodeOutputWorld'); s.nut={'troi':g,'nen':g2,'mep':[]}
        for n_ in(g,g2): n_.inputs[0].default_value=(0,0,0,1)
        nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(g.outputs[0],mx.inputs[1]); nt.links.new(g2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ra.inputs[0])
        s.bm={}; s.anh={}
        for t in s.tex:
            im=bpy.data.images.load(os.path.join(s.ra,'tex',t+'.webp')); im.colorspace_settings.name='sRGB'; s.anh[t]=im
        for t,v in s.vl.items(): s.bm[t]=s._bvl(t,v)
        s.ob={}
        s._xep()
        for i,m in enumerate(s.mon):
            if m['khoi']=='mat': continue
            s.ob[i]=s._ob_dinh('%02d-%s'%(i,m['ten']),m); s.ob[i].visible_shadow=not m['khongbong']
            if m['loai']=='kinh':        # kinh khong chan sang: chi may quay thay
                for a in('visible_shadow','visible_diffuse','visible_transmission'): setattr(s.ob[i],a,False)
        for kh in sorted({(m['ch'],m['roi']) for m in s.mon if m['khoi']=='mat'}): s.ob[kh]=s._ob_mat(*kh)
        s.bd={}
        for t,L in s.den.items(): s.bd[t]=[s._den(t,k,d) for k,d in enumerate(L)]
    def _bvl(s,t,v):
        m=bpy.data.materials.new(t); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; K=nt.links.new
        out=N('ShaderNodeOutputMaterial'); mau=(*v['mau'],1)
        if v['anh'] is not None:
            uv=N('ShaderNodeUVMap'); uv.uv_map='uv'; tx=N('ShaderNodeTexImage'); tx.image=s.anh[v['anh']]; K(uv.outputs[0],tx.inputs[0])
            mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; K(tx.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=mau; col=mx.outputs[2]
        else:
            rg=N('ShaderNodeRGB'); rg.outputs[0].default_value=mau; col=rg.outputs[0]; tx=None
        df=N('ShaderNodeBsdfDiffuse'); K(col,df.inputs[0]); kq=df.outputs[0]
        if v['la']:
            tl=N('ShaderNodeBsdfTranslucent'); K(col,tl.inputs[0]); a=N('ShaderNodeMixShader'); a.inputs[0].default_value=.5; K(df.outputs[0],a.inputs[1]); K(tl.outputs[0],a.inputs[2]); kq=a.outputs[0]
            if tx is not None:
                gt=N('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.5; K(tx.outputs[1],gt.inputs[0]); tr=N('ShaderNodeBsdfTransparent'); b=N('ShaderNodeMixShader'); K(gt.outputs[0],b.inputs[0]); K(tr.outputs[0],b.inputs[1]); K(kq,b.inputs[2]); kq=b.outputs[0]
        if v['mo'] is not None:
            # moi lop chi mang anh sang cua mat truoc (nhu du lieu xuat), nhin tu phia sau thi anh sang do lot qua: Translucent. Chi ap cho tia may quay nen khong doi ket qua nuong
            vm=N('ShaderNodeVectorMath'); vm.operation='SCALE'; vm.inputs['Scale'].default_value=v['sang']; K(col,vm.inputs[0]); d1=N('ShaderNodeBsdfDiffuse'); K(vm.outputs[0],d1.inputs[0]); t1=N('ShaderNodeBsdfTranslucent'); K(vm.outputs[0],t1.inputs[0]); ge=N('ShaderNodeNewGeometry'); hm=N('ShaderNodeMixShader'); K(ge.outputs['Backfacing'],hm.inputs[0]); K(d1.outputs[0],hm.inputs[1]); K(t1.outputs[0],hm.inputs[2])
            lq=N('ShaderNodeLightPath'); cm=N('ShaderNodeMixShader'); K(lq.outputs['Is Camera Ray'],cm.inputs[0]); K(kq,cm.inputs[1]); K(hm.outputs[0],cm.inputs[2]); kq=cm.outputs[0]
            tr=N('ShaderNodeBsdfTransparent'); b=N('ShaderNodeMixShader'); b.inputs[0].default_value=v['mo']; K(tr.outputs[0],b.inputs[1]); K(kq,b.inputs[2]); kq=b.outputs[0]
        v['nutphat']=None
        if v['phat'].max()>0:
            em=N('ShaderNodeEmission'); lp=N('ShaderNodeLightPath'); em.inputs[1].default_value=0
            if v['phim']:
                uv=N('ShaderNodeUVMap'); uv.uv_map='uv'; tp=N('ShaderNodeTexImage'); tp.image=bpy.data.images.load(v['phim']); tp.image.colorspace_settings.name='sRGB'; tp.extension='EXTEND'; K(uv.outputs[0],tp.inputs[0]); K(tp.outputs[0],em.inputs[0])
            elif tx is not None:
                m2=N('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; m2.inputs[0].default_value=1; m2.clamp_result=False; K(tx.outputs[0],m2.inputs[6]); m2.inputs[7].default_value=(*v['phat'],1); mp_=m2.outputs[2]
                if v['la']: sc=N('ShaderNodeVectorMath'); sc.operation='SCALE'; K(mp_,sc.inputs[0]); K(gt.outputs[0],sc.inputs['Scale']); mp_=sc.outputs[0]      # cho thung khong phat sang
                K(mp_,em.inputs[0])
            else: em.inputs[0].default_value=(*v['phat'],1)
            ch=N('ShaderNodeMixShader'); den=N('ShaderNodeEmission'); den.inputs[1].default_value=0; K(lp.outputs['Is Camera Ray'],ch.inputs[0]); K(den.outputs[0],ch.inputs[1]); K(em.outputs[0],ch.inputs[2])
            ad=N('ShaderNodeAddShader'); K(kq,ad.inputs[0]); K(ch.outputs[0],ad.inputs[1]); kq=ad.outputs[0]; v['nutphat']=em
        if v.get('mep'):          # mat dat: ra gan mep thi tan dan vao mau nen (chi tia may quay, chi khi dung hinh doi chieu)
            mx_,my_,rong=v['mep']; ge=N('ShaderNodeNewGeometry'); ab=N('ShaderNodeVectorMath'); ab.operation='ABSOLUTE'; K(ge.outputs['Position'],ab.inputs[0]); sp=N('ShaderNodeSeparateXYZ'); K(ab.outputs[0],sp.inputs[0]); d=[]
            for q,gh in((0,mx_),(1,my_)): z=N('ShaderNodeMath'); z.operation='SUBTRACT'; z.inputs[0].default_value=gh; K(sp.outputs[q],z.inputs[1]); d.append(z)
            mi=N('ShaderNodeMath'); mi.operation='MINIMUM'; K(d[0].outputs[0],mi.inputs[0]); K(d[1].outputs[0],mi.inputs[1]); mr=N('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=0; mr.inputs['From Max'].default_value=rong; mr.inputs['To Min'].default_value=1; mr.inputs['To Max'].default_value=0; K(mi.outputs[0],mr.inputs['Value'])
            bt=N('ShaderNodeMath'); bt.operation='MULTIPLY'; bt.inputs[1].default_value=0; K(mr.outputs[0],bt.inputs[0]); lp=N('ShaderNodeLightPath'); b2=N('ShaderNodeMath'); b2.operation='MULTIPLY'; K(bt.outputs[0],b2.inputs[0]); K(lp.outputs['Is Camera Ray'],b2.inputs[1])
            em=N('ShaderNodeEmission'); ms=N('ShaderNodeMixShader'); K(b2.outputs[0],ms.inputs[0]); K(kq,ms.inputs[1]); K(em.outputs[0],ms.inputs[2]); kq=ms.outputs[0]; s.nut['mep'].append((bt,em))
        K(kq,out.inputs[0]); m.cycles.emission_sampling='NONE' if hasattr(m.cycles,'emission_sampling') else m.cycles.emission_sampling
        return m
    def _luoi(s,ten,V,N,T,mats,mi,U,Ud=None):
        me=bpy.data.meshes.new(ten); nv,nt=len(V),len(T)
        me.vertices.add(nv); me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); me.loops.add(nt*3); me.loops.foreach_set('vertex_index',np.asarray(T,np.int32).ravel())
        me.polygons.add(nt); me.polygons.foreach_set('loop_start',np.arange(nt,dtype=np.int32)*3)
        if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
        me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(nt,bool))
        for t in mats: me.materials.append(s.bm[t] if isinstance(t,str) else t)
        if U is not None: u=me.uv_layers.new(name='uv'); u.data.foreach_set('uv',np.asarray(U,np.float32)[np.asarray(T).ravel()].ravel())
        if Ud is not None: u=me.uv_layers.new(name='den'); u.data.foreach_set('uv',np.asarray(Ud,np.float32)[np.asarray(T).ravel()].ravel())
        me.normals_split_custom_set_from_vertices(np.asarray(N,np.float32))
        o=bpy.data.objects.new(ten,me); bpy.context.scene.collection.objects.link(o); return o
    def _ob_dinh(s,ten,m):
        P=m['phan']; o=np.cumsum([0]+[len(p.V) for p in P]); mats=[p.m for p in P]
        m['V']=np.concatenate([p.V for p in P]);m['N']=np.concatenate([p.N for p in P]);m['U']=np.concatenate([p.U for p in P]);m['T']=np.concatenate([p.T+o[i] for i,p in enumerate(P)]);m['mi']=np.concatenate([np.full(len(p.T),i) for i,p in enumerate(P)]);m['mats']=mats
        m['vm']=np.concatenate([np.full(len(p.V),i) for i,p in enumerate(P)])
        return s._luoi(ten,m['V'],m['N'],m['T'],mats,m['mi'],m['U'])
    def _xep(s):
        L=[q for m in s.mon if m['khoi']=='mat' for q in m['mieng']]
        if not L: s.xepkq=None; return
        d,uvs,hopm,dung=xep(L,s.co,s.diem); s.xepkq=(d,dung,hopm)
        for q,u,h in zip(L,uvs,hopm): q.den=u; q.hop=h
        print('XEP %d mieng, %.2f cm/diem, dung %.0f%%'%(len(L),d*100,dung*100),flush=True)
    def _ob_mat(s,chn,roi='',chi=None,nhac=0.):
        L=[q for m in s.mon if m['khoi']=='mat' and m['ch']==chn and m['roi']==roi and (chi is None or m['ten'] in chi) for q in m['mieng']]; mats=sorted({t for q in L for t in q.mv}); vtm={t:i for i,t in enumerate(mats)}; o=np.cumsum([0]+[len(q.V) for q in L])
        N=np.concatenate([q.N for q in L]);V=np.concatenate([q.V for q in L])+N*nhac;U=np.concatenate([q.U for q in L]);D=np.concatenate([q.den for q in L])/s.co; T=np.concatenate([q.T+o[i] for i,q in enumerate(L)]); mi=np.concatenate([np.array([vtm[t] for t in q.mv])[q.T[:,0]] for q in L])
        D=np.stack([D[:,0],1-D[:,1]],1)      # hang 0 la mep tren anh
        return s._luoi('mat-%s-%s'%(chn,roi),V,N,T,mats,mi,U,D)
    def _den(s,nh,k,d):
        """d: dict(kieu, ...). Nang luong theo don vi Blender."""
        if d['kieu']=='TROI': return d
        l=bpy.data.lights.new('%s-%d'%(nh,k),d['kieu']); l.color=d.get('mau',(1,1,1)); l.energy=d['w']; o=bpy.data.objects.new(l.name,l); bpy.context.scene.collection.objects.link(o)
        if d['kieu']=='SUN': l.angle=math.radians(d.get('goc',1.2))
        elif d['kieu']=='POINT': l.shadow_soft_size=d.get('r',.03)
        elif d['kieu']=='SPOT': l.shadow_soft_size=d.get('r',.03); l.spot_size=math.radians(d.get('mo',70)); l.spot_blend=d.get('nhoe',.5)
        elif d['kieu']=='AREA':
            l.shape=d.get('hinh','RECTANGLE'); l.size=d['co'][0]
            if l.shape in('RECTANGLE','ELLIPSE'): l.size_y=d['co'][1]
            l.spread=math.radians(d.get('xoe',180))
        if 'vt' in d: o.location=d['vt']
        if 'huong' in d:
            h=Vector(d['huong']); q=h.to_track_quat('-Z','Y'); o.rotation_euler=q.to_euler()
            if 'ngang' in d:       # truc x cua den nam theo huong nay
                z=-h.normalized(); x=Vector(d['ngang']); x=(x-z*x.dot(z)).normalized(); y=z.cross(x)
                from mathutils import Matrix
                o.rotation_euler=Matrix((x,y,z)).transposed().to_euler()
        o.visible_camera=False; d['e0']=d['w']; d['ob']=o; return d
    # ------------------------------------------------ dieu khien nhom den / cau hinh
    loc_den=staticmethod(lambda m:True)
    noi=.003                                     # met noi mep mieng `mat` luc xuat
    def bat(s,heso):
        """heso: {nhom: he so}. Den cua nhom khac tat. Den co `roi` di theo cum roi cua no: cum vang mat thi den do cung tat."""
        nen=s.nut['troi']; w=np.zeros(3)
        for t,L in s.bd.items():
            h=np.broadcast_to(np.asarray(heso.get(t,0),float),(3,)); hm=float(h.max())
            for d in L:
                if d['kieu']=='TROI': w+=np.array(d['mau'])*d['w']*h
                else: d['ob'].hide_render=hm<=0 or (bool(d.get('roi')) and not s.loc_den(dict(ten='',khoi='den',loai='',roi=d['roi'],ch=''))); d['ob'].data.energy=d['e0']*hm; d['ob'].data.color=np.array(d.get('mau',(1,1,1)))*h/max(hm,1e-9)
        nen.inputs[0].default_value=(*w,1); nen.inputs[1].default_value=1
        for t,v in s.vl.items():
            if v['nutphat'] is not None: v['nutphat'].inputs[1].default_value=1 if v['phim'] or not v['phatNhom'] else float(np.max(heso.get(v['phatNhom'],0)))
    def cauhinh(s,chn,kinh=False):
        """Hien/an theo cau hinh. s.ch[chn] = ham(mon)->bool: mon co mat trong canh khi nuong cau hinh nay."""
        f=s.ch.get(chn,lambda m:True); s.loc_den=f
        for i,m in enumerate(s.mon):
            if m['khoi']=='dinh': s.ob[i].hide_render=(not f(m)) or (m['loai']=='kinh' and not kinh and not m.get('chan'))
        for k,o in s.ob.items():
            if isinstance(k,tuple): o.hide_render=not f(dict(ten='',khoi='mat',loai='thuong',roi=k[1],ch=k[0]))
    def kiem_chieu(s,tia=14,bao=True):
        """Do mat lat nguoc: tu mat truoc cua tung tam giac ban tia ngau nhien; neu phan lon cham mat sau cua vat khac thi mat truoc dang quay vao trong."""
        from mathutils.bvhtree import BVHTree
        Vs=[];Ts=[];nh=[];o=0
        for i,m in enumerate(s.mon):
            if m['loai'] in('la',): continue
            if m['khoi']=='dinh': V,T=m['V'],m['T']; ml=[m['mats'][k] for k in m['mi']]
            else:
                oo=np.cumsum([0]+[len(q.V) for q in m['mieng']]); V=np.concatenate([q.V for q in m['mieng']]); T=np.concatenate([q.T+oo[k] for k,q in enumerate(m['mieng'])]); ml=[q.mv[t[0]] for q in m['mieng'] for t in q.T]
            Vs.append(V);Ts.append(T+o);o+=len(V);nh+=[(m['ten'],a) for a in ml]
        V=np.concatenate(Vs);T=np.concatenate(Ts); b=BVHTree.FromPolygons(V.tolist(),T.tolist(),all_triangles=True); A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; g=np.cross(B-A,C-A); dt=np.linalg.norm(g,axis=1)/2; n=g/np.maximum(2*dt[:,None],1e-12); c=(A+B+C)/3; r=np.random.default_rng(1); D=r.normal(size=(tia,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); xau={}
        def trong(p,h):
            k=0
            for d in D:
                q=d+h*1.02; q=q/np.linalg.norm(q); hit=b.ray_cast(p,q,60)
                if hit[0] is not None and float(np.dot(n[hit[2]],q))>0: k+=1
            return k/tia
        for i in np.where(dt>2e-6)[0]:
            if trong(c[i]+n[i]*2e-4,n[i])>.6 and trong(c[i]-n[i]*2e-4,-n[i])<.45: xau[nh[i]]=xau.get(nh[i],0)+dt[i]
        L=sorted(xau.items(),key=lambda q:-q[1])
        if bao: print('MAT NGUOC',len(L),[(k[0],k[1],round(v,4)) for k,v in L[:24]],flush=True)
        return L
    # ------------------------------------------------ nuong
    def _mau_dinh(s,chn,ct=.09,chi=None):
        """Luoi mau: thu nho moi tam giac con ve tam roi nhac len 0,4 mm; moi dinh la mot diem lay mau. chi: chi giu cac bo ba diem duoc chon."""
        Vs=[];Ns=[];gh=[];n0=0
        for i,m in enumerate(s.mon):
            if m['khoi']!='dinh' or m['ch']!=chn: continue
            V,N,T=m['V'],m['N'],m['T']; A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; g=np.cross(B-A,C-A); dt=np.linalg.norm(g,axis=1)/2; gn=g/np.maximum(2*dt[:,None],1e-12)
            laT=np.array([bool(s.vl[a]['la']) for a in m['mats']])[m['mi']]
            canh=np.max(np.stack([np.linalg.norm(B-A,axis=1),np.linalg.norm(C-B,axis=1),np.linalg.norm(A-C,axis=1)]),0); cao=2*dt/np.maximum(canh,1e-9)
            lech=np.min(np.stack([(N[T[:,0]]*N[T[:,1]]).sum(1),(N[T[:,1]]*N[T[:,2]]).sum(1),(N[T[:,2]]*N[T[:,0]]).sum(1)]),0)
            vat=(cao<.009)&(lech<.75); k=np.clip(np.ceil(np.sqrt(dt*2)/ct),1,4).astype(int); k=np.maximum(k,np.clip(np.ceil(canh/.16),1,3).astype(int)); k[vat]=1
            for kk in range(1,5):
                idx=np.where(k==kk)[0]
                if not len(idx): continue
                # tam giac con trong toa do trong tam
                con=[]
                for a in range(kk):
                    for b in range(kk-a):
                        p=lambda x,y:np.array([1-(x+y)/kk,x/kk,y/kk]); con.append([p(a,b),p(a+1,b),p(a,b+1)])
                        if a+b<kk-1: con.append([p(a+1,b),p(a+1,b+1),p(a,b+1)])
                for tri in con:
                    tri=np.array(tri); c=tri.mean(0); tri=c+(tri-c)*.72
                    bc=np.tile(tri,(len(idx),1)); ti=np.repeat(idx,3)
                    P=(V[T[ti]]*bc[...,None]).sum(1); Q=(N[T[ti]]*bc[...,None]).sum(1); Q/=np.maximum(np.linalg.norm(Q,axis=1,keepdims=True),1e-9)
                    w=np.repeat(dt[idx],3)/len(con)/3*np.where(np.repeat(vat[idx],3),.05,1)
                    for sg in(1,-1):
                        if sg<0:
                            q=laT[ti]
                            if not q.any(): continue
                            P,Q,w,bc,ti=P[q],Q[q],w[q],bc[q],ti[q]
                        O=gn[ti]*sg; Vv=P+O*.0004; Tt=np.arange(len(Vv)).reshape(-1,3)
                        if sg<0:    # dao chieu tam giac: doi cho hai dinh, ghi lai chi so
                            pm=np.arange(len(Vv)).reshape(-1,3)[:,[0,2,1]].ravel(); Vs.append(Vv[pm]);Ns.append(-Q[pm]); gh.append((i,ti[pm],bc[pm],w[pm]))
                        else: Vs.append(Vv);Ns.append(Q); gh.append((i,ti,bc,w))
        if not Vs: return None
        V=np.concatenate(Vs);N=np.concatenate(Ns); s.dm=getattr(s,'dm',{}); s.dm[chn]=s._bang_diem(gh,V,N)
        if chi is not None: q=np.repeat(chi,3); V,N=V[q],N[q]
        m=bpy.data.materials.new('trang'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); u=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0],u.inputs[0])
        o=s._luoi('mau-'+chn,V,N,np.arange(len(V)).reshape(-1,3),[m],None,None); 
        for a in('visible_diffuse','visible_glossy','visible_transmission','visible_shadow','visible_volume_scatter'): setattr(o,a,False)
        at=o.data.color_attributes.new('den','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=at; o.data.color_attributes.render_color_index=0
        o['gh']=1; s.gh=getattr(s,'gh',{}); s.gh[chn]=gh; return o
    def _bang_diem(s,gh,V,N):
        """Moi mon nam o doan nao trong day diem mau, cung vi tri diem: de biet mon nao doi hinh so voi lan nuong truoc."""
        ten=[];dau=[];so=[];o=0
        for g in gh:
            t=s.mon[g[0]]['ten']
            if ten and ten[-1]==t: so[-1]+=len(g[1])
            else: ten.append(t);dau.append(o);so.append(len(g[1]))
            o+=len(g[1])
        assert len(set(ten))==len(ten),'trung ten mon'; return dict(V=V.astype(np.float32),N=N.astype(np.float32),ten=ten,dau=dau,so=so)
    def _nuong_dinh(s,od,t,spp):
        """Nuong mot luoi mau cho nhom den t, tra ve mau x 3."""
        sc=bpy.context.scene; s.bat({t:1})
        for q in sc.objects: q.select_set(False)
        od.hide_render=False; od.select_set(True); bpy.context.view_layer.objects.active=od; sc.cycles.samples=spp; sc.render.bake.target='VERTEX_COLORS'
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS',use_clear=True); B=np.empty(len(od.data.vertices)*4,np.float32); od.data.color_attributes['den'].data.foreach_get('color',B); od.select_set(False); return B.reshape(-1,4)[:,:3].copy()
    def nuong_bu(s,nhoms=None,spp=160,trong=(),ngoai='A',bu=None):
        """Nuong bu cho luoi `dinh`, khong dung toi ban do anh sang:
        1. mon nao doi hinh so voi lan nuong truoc (tep diem-*.npz) thi nuong lai rieng mon do;
        2. trong cau hinh `ngoai` (nha dong kin), diem den thui vi ap sat mai, hoac diem quay vao trong nha (hop `trong`), lay anh sang luc da nhac: bu={roi: cau hinh}."""
        s.lap(); tat=list(s.den); nhoms=nhoms or tat
        for bt,_ in s.nut['mep']: bt.inputs[1].default_value=0
        def chay(chn,chi,cau,B):
            od=s._mau_dinh(chn,chi=chi); s.cauhinh(cau); od.hide_render=False; q=np.repeat(chi,3); a=time.time()
            for t in nhoms: B[t][q]=s._nuong_dinh(od,t,spp)
            bpy.data.objects.remove(od); print('  bu %s theo cau hinh %s: %d diem, %.0fs'%(chn,cau,q.sum(),time.time()-a),flush=True)
        for chn in sorted({m['ch'] for m in s.mon if m['khoi']=='dinh'}):
            o=s._mau_dinh(chn); bpy.data.objects.remove(o); d=s.dm[chn]; n=len(d['V']); p=os.path.join(s.tam,'diem-%s.npz'%chn); z=np.load(p); cu={t:(a,b) for t,a,b in zip(z['ten'].tolist(),z['dau'].tolist(),z['so'].tolist())}; Vc=z['V']
            B={t:np.zeros((n,3),np.float32) for t in tat}; R={t:np.load(os.path.join(s.tam,'dinh-%s-%s.npy'%(chn,t))) for t in tat};      # doc du moi nhom: diem toi la diem khong nhom nao chieu toi
            moi=np.zeros(n,bool); doi=[]
            for t,a,b in zip(d['ten'],d['dau'],d['so']):
                if t in cu and cu[t][1]==b and np.abs(Vc[cu[t][0]:cu[t][0]+b]-d['V'][a:a+b]).max()<1e-4:
                    for k in tat: B[k][a:a+b]=R[k][cu[t][0]:cu[t][0]+b]
                else: moi[a:a+b]=True; doi.append(t)
            print('cau hinh',chn,'mon doi hinh:',doi,flush=True)
            assert not moi.any() or set(nhoms)==set(tat),'co mon doi hinh thi phai bu du moi nhom den'
            if moi.any(): chay(chn,moi[::3],chn,B)
            if chn==ngoai and bu:
                den=sum(B[t].sum(1) for t in tat)<1e-3; P=d['V']+d['N']*.05; tr=np.zeros(n,bool)
                for lo,hi in trong: tr|=((P>np.array(lo))&(P<np.array(hi))).all(1)
                for roi,cau in bu.items():
                    q=np.zeros(n,bool)
                    for t,a,b in zip(d['ten'],d['dau'],d['so']):
                        if next(m for m in s.mon if m['ten']==t)['roi']==roi: q[a:a+b]=(den|tr)[a:a+b]
                    if q.any(): chay(chn,q.reshape(-1,3).any(1),cau,B)
            for t in nhoms: s._luu(os.path.join(s.tam,'dinh-%s-%s.npy'%(chn,t)),B[t])
            np.savez(p,V=d['V'],ten=np.array(d['ten']),dau=np.array(d['dau']),so=np.array(d['so']))
    def nuong_bu_mat(s,tens,nhoms=None,spp=64):
        """Nuong lai vai mon cua luoi `mat` (doi cho nhung khong doi co, nen ban do van xep nhu cu) roi ghep vao ban do tho."""
        s.lap(); sc=bpy.context.scene; nhoms=nhoms or list(s.den)
        for bt,_ in s.nut['mep']: bt.inputs[1].default_value=0
        im=s._anh_bando()
        for kh in sorted({(m['ch'],m['roi']) for m in s.mon if m['khoi']=='mat' and m['ten'] in tens}):
            o=s._ob_mat(*kh,chi=tens,nhac=.0004); s.cauhinh(kh[0]); o.hide_render=False; hs=[q.hop for m in s.mon if m['khoi']=='mat' and m['ten'] in tens and (m['ch'],m['roi'])==kh for q in m['mieng']]
            for t in nhoms:
                s.bat({t:1})
                for q in sc.objects: q.select_set(False)
                a=time.time(); B=s._nuong_mat(o,im,spp); R=np.load(s._tep(kh,t)); assert R.shape==B.shape
                for x,y,w,h in hs: R[y:y+h,x:x+w]=B[y:y+h,x:x+w].astype(R.dtype)
                s._luu(s._tep(kh,t),R); print('  bu mat %s%s %s %.0fs'%(*kh,t,time.time()-a),flush=True)
            bpy.data.objects.remove(o)
    def _anh_bando(s):
        """Anh dich de nuong ban do, gan vao moi vat lieu."""
        im=bpy.data.images.new('bando',s.co,s.co,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'
        for b in s.bm.values():
            t=b.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; b.node_tree.nodes.active=t; t.select=True
        return im
    def _nuong_mat(s,om,im,spp):
        """Nuong mot luoi vao ban do; tra ve anh hang 0 la mep tren."""
        sc=bpy.context.scene; om.select_set(True); bpy.context.view_layer.objects.active=om; om.data.uv_layers['den'].active=True; sc.cycles.samples=spp; sc.render.bake.target='IMAGE_TEXTURES'
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=0,use_clear=True,uv_layer='den')
        B=np.empty(s.co*s.co*4,np.float32); im.pixels.foreach_get(B); om.select_set(False); return B.reshape(s.co,s.co,4)[::-1,:,:3].copy()
    def nuong(s,nhoms=None,spp_mat=64,spp_dinh=128,chs=None):
        """Nuong tung nhom, tung cau hinh; luu ket qua tho vao s.tam de xuat lai khong can nuong."""
        s.lap(); sc=bpy.context.scene; nhoms=nhoms or list(s.den); chs=chs or sorted({m['ch'] for m in s.mon})
        for bt,_ in s.nut['mep']: bt.inputs[1].default_value=0
        im=s._anh_bando()
        for chn in chs:
            oms=[(k,o) for k,o in s.ob.items() if isinstance(k,tuple) and k[0]==chn]; od=s._mau_dinh(chn); s.cauhinh(chn)
            if od is not None: d=s.dm[chn]; np.savez(os.path.join(s.tam,'diem-%s.npz'%chn),V=d['V'],ten=np.array(d['ten']),dau=np.array(d['dau']),so=np.array(d['so'])); print('CAU HINH',chn,'diem mau dinh',len(od.data.vertices),flush=True)
            for t in nhoms:
                s.bat({t:1}); 
                for q in sc.objects: q.select_set(False)
                if od is not None: od.hide_render=True
                for kh,om in oms:
                    a=time.time(); B=s._nuong_mat(om,im,spp_mat)
                    s._luu(s._tep(kh,t),B.astype(np.float16)); print('  mat %s%s %s %.0fs tb %.3f'%(*kh,t,time.time()-a,B.mean()),flush=True)
                if od is not None:
                    a=time.time(); od.hide_render=False; od.select_set(True); bpy.context.view_layer.objects.active=od; sc.cycles.samples=spp_dinh; sc.render.bake.target='VERTEX_COLORS'
                    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS',use_clear=True)
                    B=np.empty(len(od.data.vertices)*4,np.float32); od.data.color_attributes['den'].data.foreach_get('color',B); B=B.reshape(-1,4)[:,:3]
                    s._luu(os.path.join(s.tam,'dinh-%s-%s.npy'%(chn,t)),B); od.select_set(False); od.hide_render=True; print('  dinh %s %s %.0fs tb %.3f'%(chn,t,time.time()-a,B.mean()),flush=True)
            if od is not None: bpy.data.objects.remove(od)
    def _tep(s,kh,t): return os.path.join(s.tam,'mat-%s%s-%s.npy'%(kh[0],'_'+kh[1] if kh[1] else '',t))
    def _luu(s,p,B): np.save(p+'.tam.npy',B); os.replace(p+'.tam.npy',p)
    # ------------------------------------------------ giai anh sang dinh
    def _muc(s,nhoms,B):
        """dinh_k: muc 99,7% cua ban do anh sang, chi tinh cho nhom do chieu toi (tren 10% cua muc): den vuon chi roi san, tinh ca trong nha thi muc qua thap. s.muc: dat tay cho nhom nao can cao hon."""
        kq=[]
        for k,t in enumerate(nhoms):
            if B: a=B[k][s.phu].max(1)
            else: a=np.concatenate([np.load(os.path.join(s.tam,'dinh-%s-%s.npy'%(c,t))).max(1) for c in sorted({m['ch'] for m in s.mon if m['khoi']=='dinh'})])
            a=a[a>.1*np.percentile(a,99.7)]; kq.append(max(float(getattr(s,'muc',{}).get(t,0)),float(np.percentile(a,99.7)) if len(a) else 0,1e-3))
        return kq
    def _giai(s,nhoms,dinhk):
        """Dat anh sang len dinh, chia nho luoi cho noi suy sai nhieu (min_sang.py). s.them_dinh: so dinh duoc phep them."""
        import min_sang; from be_mat import tb
        KH=('V','N','U','T','vm','mi'); ds=[]; mau=[]
        for m in s.mon:
            if m['khoi']!='dinh': continue
            if 'goc' in m: m.update(m['goc'])       # goi lai lan nua: ve luoi goc, vi diem mau tho theo luoi goc
            m['goc']={k:m[k] for k in KH}; m['den']=np.zeros((len(m['V']),len(nhoms),3))
        for chn in sorted({m['ch'] for m in s.mon if m['khoi']=='dinh'}):
            if not hasattr(s,'gh') or chn not in s.gh: o=s._mau_dinh(chn); bpy.data.objects.remove(o)
            gh=s.gh[chn]; D=np.stack([np.load(os.path.join(s.tam,'dinh-%s-%s.npy'%(chn,t))) for t in nhoms],1).astype(float); D=cat_muc(D,np.array(dinhk)[None,:,None]); o=np.cumsum([0]+[len(g[1]) for g in gh])   # mau x nhom x 3
            for i in sorted({g[0] for g in gh}):
                J=[j for j,g in enumerate(gh) if g[0]==i]; ds.append(min_sang.Mon(s.mon[i],*[np.concatenate([gh[j][k] for j in J]) for k in(1,2,3)],np.concatenate([D[o[j]:o[j+1]] for j in J])))
                mau.append(np.array([[*(s.vl[t]['mau']*(tb(s.ra,s.vl[t]['anh']) if s.vl[t]['anh'] is not None else 1)),1 if s.vl[t]['mo'] is None else s.vl[t]['mo']] for t in s.mon[i]['mats']]))
        canh=[]
        for m in s.moc:
            f=np.array(m['nhin'],float)-m['mat']; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); t=math.tan(math.radians(m['gocNgang'])/2); canh.append(dict(mat=np.array(m['mat'],float),f=f,r=r,u=np.cross(r,f),tx=t,ty=t*.76,F=480/t,he=np.array([np.broadcast_to(np.asarray((m.get('heSo') or s.hs).get(q,0),float),3) for q in nhoms]),an=set(m.get('nuongKhi') or [])))
        min_sang.dat(ds,canh,mau,getattr(s,'them_dinh',0))
    # ------------------------------------------------ ghep ban do + khu hat
    def _bando(s,nhoms,khu=True):
        """Ghep moi manh vao mot ban do, khu hat, lap muot phan khong dung (lo cua, khe giua cac manh) de anh nen gon."""
        from pyoidn import Device,Filter,OIDN_FILTER_TYPE_RT_LIGHTMAP
        import pyoidn
        L=[((m['ch'],m['roi']),q) for m in s.mon if m['khoi']=='mat' for q in m['mieng']]; ra=[]; O=[q.hop for _,q in L]; doc=lambda c,t:np.load(s._tep(c,t),mmap_mode='r')
        s.phu=np.zeros((s.co,s.co),bool)
        for t in nhoms:         # diem nao co anh sang o it nhat mot nhom la diem thuoc be mat
            for c in {c for c,_ in L}:
                R=doc(c,t)
                for c2,q in L:
                    if c2==c: x,y,w,h=q.hop; s.phu[y:y+h,x:x+w]|=np.asarray(R[y:y+h,x:x+w]).sum(2)>0
        vien=chua_vien(s.phu[...,None].astype(np.float32),O,4)[...,0]>0
        for t in nhoms:
            raw={c:doc(c,t) for c in {c for c,_ in L}}; B=np.zeros((s.co,s.co,3),np.float32)
            for c,q in L: x,y,w,h=q.hop; B[y:y+h,x:x+w]=raw[c][y:y+h,x:x+w]
            B=lap_muot(B,s.phu)
            if khu:
                dv=Device(); dv.commit(); kq=np.zeros_like(B); ci=np.ascontiguousarray(B); f=Filter(dv,OIDN_FILTER_TYPE_RT_LIGHTMAP)
                f.set_image('color',ci,pyoidn.OIDN_FORMAT_FLOAT3); f.set_image('output',kq,pyoidn.OIDN_FORMAT_FLOAT3); f.commit(); f.execute(); dv.wait(); e=dv.get_error()
                assert not e and abs(kq.mean()/max(B.mean(),1e-9)-1)<.05,('khu hat hong',e,kq.mean(),B.mean()); f.release(); B=np.maximum(kq,0)
            for _,q in L:           # dat: mep tan vao gia tri nen de hoa vao nen trang
                mp=s.vl[q.mv[0]].get('mep')
                if not mp: continue
                A=np.linalg.lstsq(np.c_[q.den,np.ones(len(q.den))],q.V[:,:2],rcond=None)[0]; x,y,w,h=q.hop; gx,gy=np.meshgrid(np.arange(x,x+w)+.5,np.arange(y,y+h)+.5); W=np.stack([gx,gy,np.ones_like(gx)],-1)@A
                d=np.clip(np.minimum(mp[0]-np.abs(W[...,0]),mp[1]-np.abs(W[...,1]))/mp[2],0,1); f_=(1-d*d*(3-2*d))[...,None]; B[y:y+h,x:x+w]=B[y:y+h,x:x+w]*(1-f_)+np.array(s.nen.get(t,(0,0,0)),np.float32)*f_
            B=lap_muot(B,s.phu); B=chua_vien(B,O,4); ra.append(lap_muot(B,vien))
        return ra
    # ------------------------------------------------ xuat
    def xuat(s,nhoms=None,khu=True,nen_=None,them=None):
        from PIL import Image
        nhoms=nhoms or list(s.den); B=s._bando(nhoms,khu) if s.xepkq else []; dinhk=s._muc(nhoms,B); s._giai(nhoms,dinhk)
        xa=None
        if s.moc:                           # la va kinh xep tu xa toi gan theo may tong the, de tron dung thu tu
            hg=np.array(s.moc[0]['nhin'],float)-s.moc[0]['mat']; hg/=np.linalg.norm(hg); xa=lambda V:-(V-np.array(s.moc[0]['mat']))@hg
        os.makedirs(os.path.join(s.ra,'den'),exist_ok=True); tepden=[]
        for k in range(len(B)):
            q=np.round(255*np.sqrt(np.clip(cat_muc(B[k],dinhk[k])/dinhk[k],0,1))).astype(np.uint8); f='den/%d.webp'%k; p=os.path.join(s.ra,f); Image.fromarray(q).save(p+'.tam','WEBP',quality=84,method=6); os.replace(p+'.tam',p); tepden.append(f)
        noi=noi_het(s.mon,s.noi)
        # hop bao
        P=np.concatenate([m['V'] for m in s.mon if m['khoi']=='dinh']+[noi[id(q)] for m in s.mon if m['khoi']=='mat' for q in m['mieng']]); lo,hi=P.min(0),P.max(0)
        vli=list(s.vl); 
        dung=[]                                             # chi giu vat lieu dang dung
        for m in s.mon: dung+= [t for q in m['mieng'] for t in set(q.mv)] if m['khoi']=='mat' else m['mats']
        vli=[v for v in vli if v in set(dung)]; vi={v:i for i,v in enumerate(vli)}; assert len(vli)<32768
        def vt(V,mi): return np.concatenate([np.round((V-lo)/(hi-lo)*65534-32767),mi[:,None]],1).astype('<i2')
        def pt(N): return np.concatenate([np.round(N*127),np.zeros((len(N),1))],1).astype('i1')
        thu={'thuong':0,'man':1,'la':2,'kinh':3}; js_mon=[]; kho={}
        for kh in('mat','dinh'):
            Va=[];Na=[];Ua=[];Da=[];Ia=[];nv=0;ni=0
            for m in sorted([m for m in s.mon if m['khoi']==kh],key=lambda m:(thu[m['loai']],xa(m['V']).mean() if kh=='dinh' and xa and m['loai'] in('la','kinh') else 0,m['roi'])):
                if kh=='mat':
                    L=m['mieng']; o=np.cumsum([0]+[len(q.V) for q in L]); V=np.concatenate([noi[id(q)] for q in L]);N=np.concatenate([q.N for q in L]);U=np.concatenate([q.U for q in L]);D=np.round(np.concatenate([q.den for q in L])/s.co*65535).astype('<u2');T=np.concatenate([q.T+o[i] for i,q in enumerate(L)]); mi=np.concatenate([np.array([vi[t] for t in q.mv]) for q in L])
                else:
                    V,N,U,T=m['V'],m['N'],m['U'],m['T']; T=T[np.argsort(xa(V[T].mean(1)),kind='stable')] if xa and m['loai'] in('la','kinh') else T; mi=np.array([vi[t] for t in m['mats']])[m['vm']]; dk=np.array(dinhk)[None,:,None]; E=np.sqrt(np.clip(cat_muc(m['den'],dk)/dk,0,1)); D=np.concatenate([np.round(255*E),np.full((len(V),len(nhoms),1),255)],2).astype('u1').reshape(len(V),-1)
                U=np.stack([U[:,0],1-U[:,1]],1).astype('<f4'); kv=np.concatenate([vt(V,mi).view('u1').reshape(len(V),-1),pt(N).view('u1').reshape(len(V),-1),np.round(U*4096).astype('<i4').view('u1').reshape(len(V),-1),D.view('u1').reshape(len(V),-1)],1)
                _,dau,ng=np.unique(kv,axis=0,return_index=True,return_inverse=True); ng=ng.ravel(); thutu=np.argsort(dau); vtri=np.empty_like(thutu); vtri[thutu]=np.arange(len(thutu)); dau=dau[thutu]; T=vtri[ng[T]]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,2]!=T[:,0])]
                T=toi_uu(T,len(dau)); mp=np.full(len(dau),-1); u,ii=np.unique(T.ravel(),return_index=True); tt=u[np.argsort(ii)]; mp[tt]=np.arange(len(tt)); dau=dau[tt]; T=mp[T]
                Va.append(vt(V[dau],mi[dau]));Na.append(pt(N[dau]));Ua.append(U[dau]);Da.append(D[dau]);Ia.append((T+nv).astype('<u4'))
                js_mon.append(dict(ten=m['ten'],khoi=kh,chiSoTu=ni,soChiSo=int(T.size),nhomRoi=m['roi'],loai=m['loai'])); nv+=len(dau);ni+=int(T.size)
            if not Va: continue
            Va,Na,Ua,Da,Ia=[np.concatenate(q) for q in(Va,Na,Ua,Da,Ia)]
            if kh=='dinh':       # sap den theo dung 4 byte moi nhom
                pass
            dem=0;lu={};khoi=[]
            for t,a,kd,so in(('viTri',Va,'i16',4),('phapTuyen',Na,'i8',4),('uv',Ua,'f32',2),('uvDen' if kh=='mat' else 'den',Da,'u16' if kh=='mat' else 'u8',2 if kh=='mat' else 4),('chiSo',Ia,'u32',1)):
                b=a.tobytes(); b+=b'\0'*((-len(b))%4); lu[t]=[dem,kd,so]; dem+=len(b); khoi.append(b)
            p=os.path.join(s.ra,kh+'.bin'); open(p+'.tam','wb').write(b''.join(khoi)); os.replace(p+'.tam',p); kho[kh]=dict(tep=kh+'.bin',soDinh=nv,soChiSo=ni,luong=lu)
        nen=nen_(B,nhoms) if nen_ else [[0,0,0]]*len(nhoms)
        r=lambda a,k=5:[round(float(x),k) for x in a]
        js=dict(v=2,hop=dict(min=r(lo,6),max=r(hi,6)),nhom=[dict(ten=t,dinh=round(dinhk[k],5),nen=r(nen[k])) for k,t in enumerate(nhoms)],anh=['tex/%s.webp'%t for t in s.tex],
            vatlieu=[dict(ten=v,anh=s.tex.index(s.vl[v]['anh']) if s.vl[v]['anh'] is not None else -1,mau=r(s.vl[v]['mau']*s.vl[v]['sang']),bong=s.vl[v]['bong'],phat=r(s.vl[v]['phat']),phatNhom=nhoms.index(s.vl[v]['phatNhom']) if s.vl[v]['phatNhom'] in nhoms else -1,**({'mo':s.vl[v]['mo']} if s.vl[v]['mo'] is not None else {})) for v in vli],
            bando=dict(co=s.co,tep=tepden),mat=kho.get('mat'),dinh=kho.get('dinh'),mon=js_mon,moc=s.moc,heSoMau=s.hs,**(them or {}))
        p=os.path.join(s.ra,'canh.json'); open(p+'.tam','w').write(gon(js)); os.replace(p+'.tam',p); s.js=js
        tong=0
        for g,_,f in os.walk(s.ra):
            if 'so-sanh' in g: continue
            for q in f:
                if q!='xem.html': tong+=os.path.getsize(os.path.join(g,q))
        print('XUAT mat %s dinh %s, tam giac %d, tong %.2f MB'%(kho.get('mat',{}).get('soDinh'),kho.get('dinh',{}).get('soDinh'),sum(k['soChiSo'] for k in kho.values())//3,tong/1e6),'dinh_k',np.round(dinhk,3),flush=True); return js
    # ------------------------------------------------ hinh Cycles doi chieu
    def ve(s,ra,moc,heso,chn=None,kinh=True,w=960,h=600,spp=64,an=()):
        sc=bpy.context.scene; s.cauhinh(chn or '',kinh=kinh); f=s.loc_den; s.loc_den=lambda m:f(m) and m['roi'] not in an; s.bat(heso)
        mn=s.nenmau*sum((np.asarray(s.nen[t],float)*np.asarray(heso.get(t,0),float) for t in s.nen),np.zeros(3)); s.nut['nen'].inputs[0].default_value=(*mn,1)
        for bt,em in s.nut['mep']: bt.inputs[1].default_value=1; em.inputs[0].default_value=(*mn,1)
        for i,m in enumerate(s.mon):
            if m['khoi']=='dinh' and (m['roi'] in an or m['ten'] in an): s.ob[i].hide_render=True
        for k,o in s.ob.items():
            if isinstance(k,tuple) and k[1] in an: o.hide_render=True
        c=bpy.data.cameras.new('m'); o=bpy.data.objects.new('m',c); sc.collection.objects.link(o); d=Vector(moc['nhin'])-Vector(moc['mat']); o.location=moc['mat']; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.sensor_fit='HORIZONTAL'; c.angle=math.radians(moc['gocNgang']); c.clip_start=.03;c.clip_end=200
        sc.camera=o; sc.cycles.samples=spp; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.02; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.filepath=ra; sc.render.film_transparent=False
        bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
    def ve_ngoai(s,ra,moc,heso,an,trong=(),ngoai='A',spp=64,lai=False):
        """Moc nhac mai: tep xuat lay anh sang ngoai troi luc nha dong kin, trong nha luc mai da nhac. Hinh doi chieu ghep dung nhu vay:
        phan ngoai troi dung lai voi mai van do bong nhung an voi may quay, chon bang mat na cung dung bang Cycles.
        Mat bi mai dong ap sat thi lay phan trong nha, nhu nuong_bu. lai: dung lai hinh ngoai troi da co."""
        from PIL import Image; from mathutils.bvhtree import BVHTree
        kinh=[m['ten'] for m in s.mon if m['roi'] in an and m['loai']=='kinh']; O=[(m,s.ob[i]) for i,m in enumerate(s.mon) if m['khoi']=='dinh']+[(dict(ten='',khoi='mat',loai='thuong',roi=k[1],ch=k[0]),o) for k,o in s.ob.items() if isinstance(k,tuple)]
        for m,o in O:
            if m['roi'] in an: o.visible_camera=False
        p2=ra[:-4]+'-ngoai.png'; p3=ra[:-4]+'-na.png'
        if not lai or not os.path.exists(p2): s.ve(p2,moc,heso,spp=spp,an=kinh)
        Pm=[];Tm=[];o_=0
        for m,o in O:                           # be mat cac cum da nhac
            if m['roi'] in an and m['loai']!='kinh': me=o.data; v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); t=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',t); Pm.append(v.reshape(-1,3)); Tm.append(t.reshape(-1,3)+o_); o_+=len(v)//3
        bv=BVHTree.FromPolygons(np.concatenate(Pm).tolist(),np.concatenate(Tm).tolist())
        def vl(la):
            m=bpy.data.materials.new('na'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; K=nt.links.new; q=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); t=N('ShaderNodeAttribute'); t.attribute_name='ngoai'; K(t.outputs['Fac'],e.inputs[0]); kq=e.outputs[0]
            if la: uv=N('ShaderNodeUVMap'); uv.uv_map='uv'; tx=N('ShaderNodeTexImage'); tx.image=s.anh['la']; K(uv.outputs[0],tx.inputs[0]); g=N('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.5; K(tx.outputs[1],g.inputs[0]); tr=N('ShaderNodeBsdfTransparent'); b=N('ShaderNodeMixShader'); K(g.outputs[0],b.inputs[0]); K(tr.outputs[0],b.inputs[1]); K(kq,b.inputs[2]); kq=b.outputs[0]
            K(kq,q.inputs[0]); return m
        nl={la:vl(la) for la in((False,True) if 'la' in s.anh else (False,))}; giu=[]
        for m,o in O:
            me=o.data; n=len(me.polygons); v=np.full(n,float(m['ch']==ngoai),np.float32)
            if m['ch']==ngoai and trong:
                c=np.empty(n*3,np.float32); me.polygons.foreach_get('center',c); h=np.empty(n*3,np.float32); me.polygons.foreach_get('normal',h); P=c.reshape(-1,3)+h.reshape(-1,3)*.05
                for lo,hi in trong: v[((P>np.array(lo))&(P<np.array(hi))).all(1)]=0
                if m['roi'] not in an:
                    for i,(p_,h_) in enumerate(zip(c.reshape(-1,3).tolist(),h.reshape(-1,3).tolist())):
                        if not v[i] or bv.ray_cast(Vector(p_)+Vector(h_)*2e-4,Vector(h_),.2)[0] is None: continue
                        z=Vector(h_); x=z.orthogonal().normalized(); y=z.cross(x)      # che kin tu moi phia thi moi la mat den luc nha dong
                        if all(bv.ray_cast(Vector(p_)+z*2e-4,z*.5+(x*math.cos(a_)+y*math.sin(a_))*.87,.6)[0] is not None for a_ in np.arange(6)*math.pi/3): v[i]=0
            a=me.attributes.get('ngoai') or me.attributes.new('ngoai','FLOAT','FACE'); a.data.foreach_set('value',v); giu.append((o,[x for x in me.materials]))
            for i in range(len(me.materials)): me.materials[i]=nl[m['loai']=='la']
        cu=(s.nenmau,); s.nenmau=np.zeros(3); s.ve(p3,moc,{},spp=48,an=list(an)+[m['ten'] for m in s.mon if m['loai']=='kinh']); s.nenmau=cu[0]
        for o,L in giu:
            for i,x in enumerate(L): o.data.materials[i]=x
        for m,o in O: o.visible_camera=True
        A,B,M=[lin_(np.asarray(Image.open(q).convert('RGB')).astype(float)/255) for q in(ra,p2,p3)]; M=np.where((B.max(-1)<4e-4)&(A.max(-1)>1.5e-3),0,M.max(-1))[...,None]      # den thui luc dong mai: tep xuat lay anh sang luc da nhac
        Image.fromarray(np.round(srgb(A*(1-M)+B*M)*255).astype(np.uint8)).save(ra+'.tam','PNG'); os.replace(ra,ra[:-4]+'-trong.png'); os.replace(ra+'.tam',ra)

def cat_muc(S,d):
    """Diem vuot muc d: cat rieng tung kenh. Chi con cho sat bong den, noi mau that da chay trang; ha deu ba kenh thi bong den nga vang."""
    return np.minimum(S,d)

def gon(js):
    """JSON gon ma van doc duoc: moi truong mot dong, moi phan tu cua danh sach dai mot dong."""
    g=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
    return '{'+',\n'.join('%s:%s'%(g(k),'['+',\n '.join(g(x) for x in v)+']' if isinstance(v,list) and len(v)>1 and isinstance(v[0],dict) else g(v)) for k,v in js.items())+'}\n'
def noi_het(mon,e=.003):
    """Vi tri xuat cua moi mieng `mat`: day theo q.day (truc, tri, doi) roi noi mep. Tra ve {id(mieng): dinh}."""
    from mathutils.bvhtree import BVHTree
    Vs=[];Ts=[];o=0
    for m in mon:
        for V,T in ([(q.V,q.T) for q in m['mieng']] if m['khoi']=='mat' else [(m['V'],m['T'])] if m['loai'] in('thuong','man') else []): Vs.append(V);Ts.append(T+o);o+=len(V)
    if not Vs: return {}
    V=np.concatenate(Vs);T=np.concatenate(Ts); bv=BVHTree.FromPolygons(V.tolist(),T.tolist(),all_triangles=True); n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); kq={}
    for m in mon:
        if m['khoi']!='mat': continue
        for q in m['mieng']:
            W=noi_mep(q,(bv,n),e)
            for k,a,d in getattr(q,'day',()): W[np.abs(q.V[:,k]-a)<1e-4,k]+=d
            kq[id(q)]=W
    return kq
def noi_mep(q,bv,e=.003):
    """Day dinh o vien mot mieng `mat` ra ngoai toi da e met trong mat phang cua no. Hai mieng giap nhau (tuong voi san, tuong voi dau tuong) khong chung dinh,
    trinh duyet lam tron toa do nen ho nhung vet nut mot diem anh; goi len nhau vai mi li thi kin, ke ca tren may chi lam tron toi 1/16 diem anh. Toa do anh sang giu nguyen.
    O goc loi thi khong day: mep se tho ra khoi mat ngoai cua mieng ke ben, thanh duong cham sang."""
    bv,nm=bv
    def cho(P,o,ben,n):
        """Day duoc bao xa theo huong o thi mep chua tho ra khoi mat truoc cua vat khac."""
        r=e
        for lech in(-.001,.0005):
            S=P-o*.004+n*lech-ben*.0011; t=0.
            for _ in range(6):
                h=bv.ray_cast(Vector((S+o*t).tolist()),Vector(o.tolist()),.004+e+.0004-t)
                if h[0] is None: break
                t+=h[3]+1e-5
                if nm[h[2]]@o>.3: r=min(r,max(0.,t-.004-6e-5)); break
        return r
    k=np.round(q.V*2e4).astype(np.int64); _,g=np.unique(k,axis=0,return_inverse=True); g=g.ravel(); dem={}
    for t in q.T:
        for a,b,c in((0,1,2),(1,2,0),(2,0,1)): dem.setdefault(frozenset((g[t[a]],g[t[b]])),[]).append((t[a],t[b],t[c]))
    d={}
    for L in dem.values():
        if len(L)!=1: continue
        a,b,c=L[0]; u=q.V[b]-q.V[a]; l=np.linalg.norm(u)
        if l<1e-9: continue
        u=u/l; o=q.V[a]-q.V[c]; o=o-u*(o@u); o/=max(np.linalg.norm(o),1e-12)
        for z in(a,b): d.setdefault(g[z],[]).append(o)
    V=q.V.astype(float).copy()
    for z,L in d.items():
        i=np.where(g==z)[0]; P=V[i[0]].copy(); n=q.N[i[0]]; o2=next((o for o in L[1:] if abs(o@L[0])<.98),None); m=L[0]*cho(P,L[0],o2 if o2 is not None else 0*n,n)
        if o2 is not None: m=m+o2*cho(P,o2,L[0],n)
        V[i]+=m
    return V
def lap_muot(B,dung):
    """Lap cac diem khong dung bang trung binh nhieu tang (keo xuong roi day len): giu nguyen diem dung, phan con lai bien doi cham."""
    n=B.shape[0]; T=[(np.where(dung[...,None],B,0).astype(np.float32),dung.astype(np.float32))]
    while n>1:
        C,W=T[-1]; n//=2; W2=W.reshape(n,2,n,2).sum((1,3)); C2=(C*(W[...,None] if len(T)==1 else 1)).reshape(n,2,n,2,3).sum((1,3)); q=np.maximum(W2,1e-9)
        T.append((C2/q[...,None]*np.minimum(q,1)[...,None],np.minimum(W2,1)))      # nhan san voi trong so
    X=T[-1][0]/max(float(T[-1][1][0,0]),1e-9)
    for C,W in T[-2::-1]:
        m=C.shape[0]; U=np.repeat(np.repeat(X,2,0),2,1); P=np.pad(U,((1,1),(1,1),(0,0)),'edge'); U=(P[:-2,1:-1]+P[2:,1:-1]+P[1:-1,:-2]+P[1:-1,2:]+4*U)/8; X=C+(1-W[...,None])*U
    return np.where(dung[...,None],B,X).astype(np.float32)
def lap_lo(K,co_):
    """Dien cac diem khong phu bang trung binh lan can (loang dan)."""
    K=K.copy();c=co_.copy()
    for _ in range(max(K.shape)):
        if c.all(): break
        S=np.zeros_like(K);n=np.zeros(c.shape)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
            a=np.roll(np.where(c[...,None],K,0),(dy,dx),(0,1)); b=np.roll(c,(dy,dx),(0,1)).copy()
            if dy==1: b[0]=False
            if dy==-1: b[-1]=False
            if dx==1: b[:,0]=False
            if dx==-1: b[:,-1]=False
            S+=a*b[...,None];n+=b
        t=(~c)&(n>0); K[t]=S[t]/n[t][:,None]; c|=t
    return K
def chua_vien(B,hops,v):
    """Keo mep moi mieng ra vien v diem."""
    for x,y,w,h in hops:
        y0,y1,x0,x1=max(0,y-v),min(B.shape[0],y+h+v),max(0,x-v),min(B.shape[1],x+w+v)
        yy=np.clip(np.arange(y0,y1),y,y+h-1);xx=np.clip(np.arange(x0,x1),x,x+w-1); B[y0:y1,x0:x1]=B[np.ix_(yy,xx)]
    return B
def toi_uu(T,nv):
    """Sap tam giac cho gan nhau trong bo dem dinh (tham lam, du dung)."""
    return T
