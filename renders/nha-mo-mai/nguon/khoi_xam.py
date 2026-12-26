"""Khoi xam: dat may khop bon anh that + goc tong + phong chieu. Chay: python khoi_xam.py"""
import bpy, math, os, sys
from mathutils import Vector
RA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','preview')
ANH=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','public','hy-garden')
TAM=os.environ.get('TAM','/tmp')
MOC={ # ten: (mat, yaw do, pitch do, goc ngang)
 'anh-cafe':((-7.428,1.510,1.567),89.09,-5.83,73.13),
 'anh-van-phong':((6.268,7.201,1.431),178.36,-4.23,90.58),
 'anh-tren':((3.10,4.266,3.3+1.406),87.11,-6.36,85.78),
 'anh-san':((-0.60,-10.38,1.70),0.2,0.24,75.8)}
def lam_moi():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True
    s.cycles.max_bounces=3; s.view_settings.view_transform='Standard'; s.render.use_persistent_data=True
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.95,.94,.92,1)
    w.node_tree.nodes['Background'].inputs[1].default_value=.9
    return s
VL={}
def vl(ten,mau):
    if ten in VL and VL[ten].name in bpy.data.materials: return VL[ten]
    m=bpy.data.materials.new(ten); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*mau,1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9
    VL[ten]=m; return m
def gan(o,m): o.data.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def hop(x0,x1,y0,y1,z0,z1,m='xam',nhom=None):
    v=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]
    f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    me=bpy.data.meshes.new('h'); me.from_pydata(v,[],f); o=bpy.data.objects.new('h',me); 
    if nhom: o['nhom']=nhom
    return gan(o,vl(m,MAU[m]))
def tru(x,y,z0,z1,r,m='xam',n=20,r2=None):
    r2=r if r2 is None else r2
    v=[(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z0) for i in range(n)]+[(x+r2*math.cos(2*math.pi*i/n),y+r2*math.sin(2*math.pi*i/n),z1) for i in range(n)]
    f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    me=bpy.data.meshes.new('t'); me.from_pydata(v,[],f); return gan(bpy.data.objects.new('t',me),vl(m,MAU[m]))
def thanh(a,b,r,m='xam',n=8):
    a=Vector(a);b=Vector(b);d=(b-a); q=d.to_track_quat('Z','Y'); L=d.length
    o=tru(0,0,0,L,r,m,n); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q; o.location=a; return o
MAU={'xam':(.62,.62,.6),'nhat':(.8,.79,.76),'dam':(.3,.3,.31),'dat':(.86,.84,.8),'nen':(.7,.69,.66),'nhan':(.62,.33,.2),'xanh':(.2,.33,.29),'la':(.42,.5,.38)}
def ghe(x,y,goc,m='dam',z=0,cao=.45,rong=.5,lung=.85):
    g=math.radians(goc); c,s=math.cos(g),math.sin(g)
    o=[hop(-rong/2,rong/2,-rong/2,rong/2,cao-.08,cao,m), hop(-rong/2,rong/2,-rong/2,-rong/2+.06,cao,lung,m), hop(-.03,.03,-.03,.03,0,cao-.08,m)]
    for p in o: p.location=(x,y,z); p.rotation_euler=(0,0,g)
def nha(mo_mai=False,tang=True):
    hop(-15,15,-13,13,-.2,-.12,'dat')
    # san truoc
    hop(-9,3,-7.5,-4.8,-.12,0,'nen'); hop(3,5,-7.5,-4.8,-.12,-.03,'xam'); hop(-9,5,-4.8,-1.5,-.12,-.03,'xam'); hop(5,9,-7.5,-.7,-.12,-.02,'la')
    # quan
    hop(-9,1.05,-1.5,4.8,-.12,0,'nen')
    hop(-9.1,-4.05,-1.6,-1.45,0,3.2,'nhat'); hop(.3,1.05,-1.75,-1.45,0,3.2,'nhan')
    for x in(-4.0,-3.28,-2.42,-.63,.27): hop(x-.03,x+.03,-1.55,-1.47,0,2.68,'dam')
    hop(-4.05,.3,-1.56,-1.46,2.66,2.74,'dam'); hop(-4.05,.3,-1.56,-1.46,0,.06,'dam')
    hop(-9.1,1.1,4.72,4.9,0,3.2,'nhat'); hop(1,1.12,-1.5,4.8,0,3.2,'nhat')
    # tuong sau quan: vom, tv, cua
    hop(.9,1,-.55,3.08,.68,3.03,'xanh'); hop(.86,.92,-.32,2.88,.86,2.85,'nhat'); hop(.82,.87,.38,2.42,1.08,2.24,'dam'); hop(.72,1,-.59,3.09,.68,.86,'xanh')
    hop(.95,1,3.12,4.04,0,2.56,'nhan')
    # bang ghe
    hop(-8.9,-.17,4.35,4.72,0,.36,'nhan'); hop(-8.9,-.17,4.2,4.72,.36,.47,'dam'); hop(-8.9,-.17,4.6,4.72,.47,1.2,'dam')
    for x,y in((-3.3,4.1),(-1.68,4.16),(-.1,4.2),(-1.2,-1.05),(-3.3,-1.1)):
        tru(x,y,.7,.74,.42,'nen'); tru(x,y,0,.7,.05,'dam'); tru(x,y,0,.03,.27,'dam')
    # ban dai
    hop(-4.62,-.46,.72,2.03,.70,.75,'nen')
    for x in(-4.55,-.6): 
        for y in(.9,1.86): hop(x-.04,x+.04,y-.04,y+.04,0,.7,'dam')
    tru(-3.77,1.46,0,.012,1.29,'xanh',40)
    for x in(-3.98,-3.0,-2.0): ghe(x,2.3,180)
    for x in(-3.98,-3.0,-2.0): ghe(x,.5,0)
    ghe(-3.55,3.55,0,'la'); ghe(-2.05,3.6,0,'nhat'); ghe(-.5,3.7,0,'nhat'); ghe(-.75,-.85,90,'la'); ghe(-1.95,-1.15,-90,'nhan'); ghe(-2.8,-1.2,90,'la')
    for y in(3.87,2.93,1.97,1.04,.08): tru(-3.5,y,2.72,2.95,.2,'dam',20,.06); tru(-3.5,y,2.95,3.2,.01,'dam')
    # hanh lang + van phong
    hop(1.05,9,-.5,7.3,-.12,0,'nen')
    hop(1.12,1.25,-.5,7.3,0,3.2,'nhat'); hop(9,9.15,-.6,7.45,0,3.2,'nhan'); hop(1.12,9.15,7.3,7.45,0,3.2,'nhan')
    hop(1.12,2.5,-.62,-.5,0,3.2,'xam'); hop(3.42,5.24,-.62,-.5,0,3.2,'nhan'); hop(7.93,9.15,-.62,-.5,0,3.2,'nhan'); hop(5.24,7.93,-.62,-.5,2.7,3.2,'nhan'); hop(2.5,3.42,-.62,-.5,2.14,3.2,'nhan')
    for x in(5.27,6.1,6.99,7.9): hop(x-.03,x+.03,-.6,-.52,0,2.7,'xanh')
    for z in(.61,1.13,1.67,2.18,2.67): hop(5.24,7.93,-.6,-.52,z-.03,z+.03,'xanh')
    for x in(2.53,2.96,3.39): hop(x-.025,x+.025,-.6,-.52,0,2.14,'xanh')
    for z in(.5,1.,1.55,2.11): hop(2.5,3.42,-.6,-.52,z-.02,z+.02,'xanh')
    for y in(-.4,.56,1.37,2.29,3.31,4.6,6,7.2): hop(3.38,3.42,y-.01,y+.01,0,3.2,'dam')
    hop(3.37,3.43,-.5,7.3,3.1,3.2,'dam'); hop(3.37,3.43,-.5,7.3,0,.06,'dam')
    hop(5.88,7.26,2.8,5.42,.70,.75,'nen'); hop(6.2,6.9,3.3,3.4,0,.7,'dam'); hop(6.2,6.9,4.95,5.05,0,.7,'dam')
    hop(4.95,8.37,2.2,5.48,0,.012,'xam')
    ghe(7.6,4.75,90,'xanh'); ghe(6.62,5.75,180,'nhan'); ghe(5.6,4.7,-90,'la'); ghe(5.55,3.7,-90,'nhat'); ghe(5.6,2.4,-120,'nhan'); ghe(6.6,2.3,0,'nhan')
    hop(8.88,9,1.82,4.33,.92,2.15,'dam'); hop(3.84,4.83,-.5,-.46,1.15,2.33,'nhat')
    hop(3.65,5.4,-.35,.6,0,.42,'la'); hop(3.65,5.4,-.4,-.1,.42,.9,'la'); tru(4.35,1.5,.38,.42,.38,'nhan'); tru(4.35,1.5,0,.01,1.1,'nhat',32)
    tru(8.53,1.58,0,.55,.2,'dam'); tru(3.72,1.5,0,.55,.18,'dam')
    for y in(5.14,4.31,3.49): tru(6.18,y,2.25,2.45,.2,'dam',20,.06)
    tru(4.23,1.11,2.2,2.42,.24,'nhat')
    # tang tren (san Z=3.3)
    if tang: tang_tren()
    san_va_gian()
    if not mo_mai: mai()
def tang_tren():
    T=3.3
    hop(1.12,9.15,-.62,7.45,3.2,3.3,'nen'); hop(1.12,9.15,7.3,7.45,T,6.2,'nhan'); hop(9,9.15,-.62,7.45,T,6.2,'xam')
    for x in(1.2,3.1,5.,6.9,8.95): hop(x-.03,x+.03,-.6,-.54,T,6.2,'dam')
    for y in(-.55,1.,2.6,4.2,5.8,7.25): hop(1.14,1.2,y-.03,y+.03,T,6.2,'dam')
    hop(1.12,9.1,-.6,-.52,6.1,6.2,'dam'); hop(1.12,1.2,-.6,7.4,6.1,6.2,'dam')
    for x in(9-.03,7.44,5.9,4.3,3.1): hop(x-.012,x+.012,2.65,2.67,T,6.2,'dam')
    hop(3.1,9,2.63,2.69,T,T+.05,'dam'); hop(3.1,9,2.6,2.72,6.1,6.2,'dam')
    hop(4.58,5.82,3.79,4.65,T+.70,T+.74,'nen')
    for x in(4.66,5.74):
        for y in(3.9,4.55): hop(x-.04,x+.04,y-.04,y+.04,T,T+.7,'nhan')
    hop(3.0,5.7,2.7,3.2,T+1.0,T+1.05,'nen')
    ghe(4.35,4.22,-90,'nhan',T); ghe(5.0,4.95,180,'nhan',T); ghe(5.6,4.95,180,'nhan',T); ghe(5.05,3.6,0,'nhan',T); ghe(5.8,3.45,0,'nhan',T); ghe(6.3,4.2,90,'nhan',T)
    for x in(5.75,5.2,4.6): ghe(x,3.1,180,'nhan',T,.75,.36,1.15)
    ghe(7.75,6.05,160,'la',T,.42,.66,.8); ghe(7.95,4.85,150,'la',T,.42,.66,.8); tru(7.6,5.42,T+.46,T+.5,.27,'nhan'); tru(8.6,3.3,T,T+.4,.2,'dam')
    hop(8.96,9,3.93,4.59,T+.88,T+1.95,'dam')
    n=8; zL=1.42
    for i in range(n): hop(5.2+i*.255,5.2+(i+1)*.255 if i<n-1 else 8.3,6.1,7.3,T+zL*i/n,T+zL*(i+1)/n,'dam')
    for i in range(9):
        z=zL+(i+1)*.175
        if z<2.9: hop(7.24,8.3,6.1-(i+1)*.27,6.1-i*.27,T+z-.04,T+z,'dam')
    thanh((7.24,6.1,T+zL),(7.24,2.9,T+3.6),.06,'dam'); thanh((7.24,6.1,T+zL+.9),(7.24,2.9,T+4.5),.02,'dam'); thanh((5.25,6.1,T+.95),(7.24,6.1,T+zL+.95),.02,'dam'); thanh((5.2,6.1,T+.05),(7.24,6.1,T+zL),.05,'dam')
def san_va_gian():
    # gian + do san truoc
    for y in(-7.0,-5.64): hop(-8.2,3.06,y-.06,y+.06,3.32,3.58,'nhan')
    for x in(-8,-4.6,-3.0,-1.7,2.98): hop(x-.06,x+.06,-7.05,-1.95,3.3,3.5,'nhan')
    for x in(-8,-2.6,2.98): 
        for y in(-7.0,-5.64): 
            if not (x==-2.6 or (x>2 and y<-6)): hop(x-.08,x+.08,y-.08,y+.08,0,3.4,'nhan')
    for i in range(18): hop(-8+i*.64-.03,-8+i*.64+.03,-7.4,-5.5,3.58,3.66,'nhan')
    hop(-3.28,-.96,-5.95,-5.2,.2,.42,'nhat'); hop(-3.28,-.96,-5.35,-5.2,.42,.85,'nhat')
    hop(-2.31,-1.27,-7.0,-6.32,.30,.38,'nhan'); hop(-2.31,-1.27,-6.95,-6.4,0,.05,'nhan')
    ghe(-2.95,-6.6,-70,'nhat',0,.42,.66,.75); ghe(-.72,-6.65,70,'nhat',0,.42,.66,.75)
    hop(1.12,2.2,-6.6,-4.7,.70,.74,'nhan')
    for x in(1.2,2.12):
        for y in(-6.5,-4.8): hop(x-.03,x+.03,y-.03,y+.03,0,.7,'nhan')
    ghe(.85,-6.1,-90,'nhan'); ghe(.85,-5.4,-90,'nhan'); ghe(1.55,-6.95,0,'nhan'); ghe(2.42,-6.2,90,'nhan'); ghe(2.42,-5.3,90,'nhan'); ghe(1.6,-4.5,180,'nhan')
    for a,b in(((-3.75,-4.4,0),(-4.6,-3.9,3.4)),((-3.7,-4.3,1.4),(-3.6,-3.8,3.6)),((-3.5,-3.8,0),(-2.9,-3.2,3.2)),((5.1,-2.1,0),(5.2,-1.9,1.6)),((5.2,-1.9,1.6),(5.6,-1.8,4.)),((5.2,-1.9,1.6),(3.2,-1.9,3.9)),((2.3,-1.7,0),(2.3,-1.7,1.6))): thanh(a,b,.09,'nhan',10)
    tru(2.3,-1.7,1.5,3.3,.9,'la',12,.5)
    for x in(4.25,4.62): 
        for y in(-1.4,-1.05): hop(x-.03,x+.03,y-.03,y+.03,0,3.9,'dam')
def mai():
        hop(-9.35,1.25,-1.9,5.0,3.2,3.35,'nhat'); hop(-9.35,1.25,-1.9,-1.8,2.93,3.68,'xanh'); hop(-9.35,-9.25,-1.9,5.0,2.93,3.68,'xanh'); hop(1.15,1.25,-1.9,-.6,2.93,3.68,'xanh'); hop(-9.35,1.25,4.9,5.0,2.93,3.68,'xanh')
        hop(1.0,9.3,-.8,2.6,6.2,6.35,'nhat'); hop(1.0,5.9,2.6,7.5,6.2,6.35,'nhat'); hop(5.8,9.15,2.55,2.7,6.2,7.3,'xam'); hop(5.8,5.95,2.55,7.45,6.2,7.3,'xam'); hop(9,9.15,2.55,7.45,6.2,7.3,'xam'); hop(5.8,9.15,7.3,7.45,6.2,7.3,'xam')
def dat_may(mat,yaw=None,pitch=None,goc=74,nhin=None):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o)
    if nhin is None:
        y,p=math.radians(yaw),math.radians(pitch); d=Vector((math.cos(p)*math.sin(y),math.cos(p)*math.cos(y),math.sin(p)))
    else: d=Vector(nhin)-Vector(mat)
    o.location=mat; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.sensor_fit='HORIZONTAL'; c.angle=math.radians(goc); c.clip_start=.05; s.camera=o
def ve(ra,w,h):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.filepath=ra; bpy.ops.render.render(write_still=True)
def nang(cao=38,huong=-40,manh=2.2):
    l=bpy.data.lights.new('s','SUN'); l.energy=manh; l.angle=.03; o=bpy.data.objects.new('s',l); bpy.context.scene.collection.objects.link(o)
    e,a=math.radians(cao),math.radians(huong); d=Vector((-math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),-math.sin(e))); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def phong():
    hop(-2.7,2.7,-7.4,0,-.1,0,'dam'); hop(-2.8,2.8,0,.1,0,3.5,'nhan'); hop(-2.8,-2.7,-7.4,0,0,3.5,'nhan'); hop(2.7,2.8,-7.4,0,0,3.5,'nhan'); hop(-2.8,2.8,-7.5,-7.4,0,3.5,'nhan')
    hop(-.86,.86,-.06,0,.29,3.27,'dam'); hop(-.81,.81,-.075,-.05,.34,3.22,'nhat')
    for i in range(22):
        for s in(-1,1): tru(s*(1.0+i*.077),-.16-.03*(i%2),.02,3.45,.045,'xanh',10)
    for k,(y,z) in enumerate(((-3.0,0),(-4.5,.18),(-6.0,.36))):
        if z: hop(-2.7,2.7,-7.4 if k==2 else y-.75,y+.75,0,z,'dam')
        for s in(-1,1):
            x0,x1=(.55,2.3) if s>0 else(-2.3,-.55); m='nhan' if k!=1 else 'xanh'
            hop(x0+.12,x1-.12,y-.35,y+.4,z+.2,z+.44,m); hop(x0+.12,x1-.12,y-.6,y-.35,z+.2,z+1.02,m)
            for x in(x0,(x0+x1)/2-.06,x1-.12): hop(x,x+.12,y-.5,y+.4,z,z+.62,'nen')
    for y in(-1.8,-3.9,-6.0):
        for s in(-1,1): tru(s*2.58,y,1.75,2.0,.09,'nhat',16,.06)
if __name__=='__main__':
    from PIL import Image
    viec=sys.argv[1:] or ['tong','anh-san','anh-cafe','anh-van-phong','anh-tren','phong']
    for v in viec:
        s=lam_moi(); VL.clear()
        if v=='phong':
            phong(); dat_may((.35,-6.9,1.7),nhin=(0,0,1.75),goc=74)
            l=bpy.data.lights.new('p','AREA'); l.energy=120; l.size=4; l.size_y=6; l.shape='RECTANGLE'; o=bpy.data.objects.new('p',l); o.location=(0,-3.7,3.45); s.collection.objects.link(o)
            ve(os.path.join(TAM,'phong.png'),1200,900); Image.open(os.path.join(TAM,'phong.png')).convert('RGB').save(os.path.join(RA,'6-phong-chieu.jpg'),quality=86); continue
        nha(mo_mai=(v!='tong'),tang=(v in('tong','anh-tren','anh-san')))
        if v=='tong':
            nang(); dat_may((-15,-21,15),nhin=(0,-.5,1.2),goc=49.3); ve(os.path.join(TAM,'tong.png'),1440,900)
            Image.open(os.path.join(TAM,'tong.png')).convert('RGB').save(os.path.join(RA,'1-tong.jpg'),quality=86); continue
        nang(55,-30,1.6)
        m=MOC[v]; dat_may(m[0],m[1],m[2],m[3]); f=os.path.join(TAM,v+'.png'); ve(f,1448,1086)
        t={'anh-san':('2-anh-san','front-yard.jpg'),'anh-cafe':('3-anh-cafe','coffee-workspace.jpg'),'anh-van-phong':('4-anh-van-phong','trieu-hy-office.jpg'),'anh-tren':('5-anh-tren','upstairs-workspace.jpg')}[v]
        a=Image.open(f).convert('RGB'); b=Image.open(os.path.join(ANH,t[1])).convert('RGB').resize(a.size)
        Image.blend(a,b,.5).save(os.path.join(RA,t[0]+'.jpg'),quality=86)
