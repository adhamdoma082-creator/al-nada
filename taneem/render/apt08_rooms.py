# فرش شقة 08 من موديلات المكتبة (بيتنفذ من جوه apt08_v4.py)
from mathutils import Matrix
import glob
BKP=lambda n:(glob.glob(f'{LIB}/BlenderKit/{n}/{n}.blend') or glob.glob(f'{LIB}/BlenderKit/{n}/*.blend'))[0]
_img={};PRE={'z':Matrix(),'y':Matrix.Rotation(math.pi/2,4,'X'),'-z':Matrix.Rotation(math.pi,4,'X')};ANG={'S':0,'E':90,'N':180,'W':-90};LOG=[]
HID=re.compile('boolean|hole for|^text|ctrlbtn|^wdg|opject',re.I)
def grab(path,names=None):
    old=set(bpy.data.images)
    with bpy.data.libraries.load(path) as (A,B):B.objects=[x for x in A.objects if not re.search('_LOD[1-9]',x) and (names is None or names(x))]
    for i in [i for i in bpy.data.images if i not in old]:
        k=(path,re.sub(r'\.\d{3}$','',i.name),i.filepath,tuple(i.size))
        if k in _img:i.user_remap(_img[k]);bpy.data.images.remove(i)
        else:_img[k]=i
    return [o for o in B.objects if o]
def bbox(M):
    P=[o.matrix_world@Vector(c) for o in M for c in o.bound_box];return Vector(map(min,zip(*P))),Vector(map(max,zip(*P)))
def raw(path,up='z',drop=None,only=None,names=None):
    n=grab(path,names);keep=[]
    for o in n:
        if o.type in('LIGHT','CAMERA','SPEAKER'):continue
        keep.append(o);C.objects.link(o)
    for o in keep:
        if o.parent and o.parent not in keep:o.parent=None
    bpy.context.view_layer.update()
    bad=lambda o:HID.search(o.name) or o.display_type in('WIRE','BOUNDS') or o.hide_render or (o.type=='MESH' and not o.data.polygons and not o.modifiers) or (drop and re.search(drop,o.name)) or (only and not re.search(only,o.name))
    vis=[o for o in keep if o.type in('MESH','CURVE','CURVES','FONT') and not bad(o)]
    for o in keep:
        if o not in vis and o.type!='EMPTY':o.hide_render=True;o.hide_viewport=True
    r=bpy.data.objects.new('grp',None);r.empty_display_size=.05;C.objects.link(r)
    for o in keep:
        if o.parent is None:m=o.matrix_world.copy();o.parent=r;o.matrix_world=m
    a,b=bbox([o for o in vis if o.type!='CURVES'] or vis);Q=[PRE[up]@Vector((x,y,z)) for x in(a.x,b.x) for y in(a.y,b.y) for z in(a.z,b.z)]
    return r,vis,Vector(map(min,zip(*Q))),Vector(map(max,zip(*Q)))
def rec(name,vis):
    bpy.context.view_layer.update();a,b=bbox([o for o in vis if o.type!='CURVES']);LOG.append((name,[round(q,3) for q in(a.x,b.x,-b.y,-a.y,a.z,b.z)]))
def put(n,u,back,z,face,sc=1,up='z',size=None,path=None,**k):
    """على حائط: u مركزها بطول الحائط، back خط الحائط، face اتجاه وشّها (N شمال المخطط...)"""
    r,vis,a,b=raw(path or BKP(n),up,**k);d=b-a;S=[(q/e if q else sc) for q,e in zip(size or(0,0,0),d)];S=Vector([q for q in S])
    off=Matrix.Translation(Vector((-(a.x+b.x)/2,-b.y,-a.z)));loc=(u,-back,z) if face in'NS' else (back,-u,z)
    r.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(math.radians(ANG[face]),4,'Z')@Matrix.Diagonal((*S,1))@off@PRE[up];r.name=n;rec(n,vis);return vis
def stand(n,x,y,z=0,rot=0,sc=1,up='z',size=None,path=None,**k):
    r,vis,a,b=raw(path or BKP(n),up,**k);S=[(q/e if q else sc) for q,e in zip(size or(0,0,0),b-a)]
    r.matrix_world=Matrix.Translation((x,-y,z))@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Diagonal((*S,1))@Matrix.Translation(Vector((-(a.x+b.x)/2,-(a.y+b.y)/2,-a.z)))@PRE[up];r.name=n;rec(n,vis);return vis
def P3(n,x,y,z,rot=0,sc=1,**k):return stand(n,x,y,z,rot,sc,path=PH(n),**k)
def libmat(n,name=None):
    with bpy.data.libraries.load(BKP(n)) as (A,B):B.materials=[name] if name else A.materials[:1]
    return B.materials[0]
def paint(M,mat,rx='.'):
    for o in M:
        for sl in o.material_slots:
            if sl.material and re.search(rx,sl.material.name):sl.link='OBJECT';sl.material=mat
def uvm(me,size=1,vert=True):
    """إحداثيات خامة بالمتر، والتجزيعة رأسية"""
    l=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n=p.normal;ax=max(range(3),key=lambda i:abs(n[i]))
        for i in p.loop_indices:
            c=me.vertices[me.loops[i].vertex_index].co;h,v=(c.y,c.z) if ax==0 else (c.x,c.z) if ax==1 else (c.x,c.y)
            l.data[i].uv=((v/size,h/size) if vert else (h/size,v/size))
wood=libmat('mat_wood');marble=libmat('mat_marble2');blackf=libmat('kitchen_black','KitchenFronts.002');metalb=libmat('door_flush','Black Metal');blackplate=libmat('switch_black')
_bar={}
def bar(name,k,out,led=None):
    """بروفايل معدن أو ليد حقيقي من موديل التراك، بيتمد على المقاس. out: اتجاه الوش"""
    kind='LED' if led else 'Cover'
    if kind not in _bar:
        o=grab(BKP('track'),lambda x:x==('Magnetic Profile LED' if led else 'Magnetic Bar Cover'))[0];me=o.data;me.transform(o.matrix_basis.to_3x3().to_4x4());P=[v.co for v in me.vertices];a=Vector(map(min,zip(*P)));b=Vector(map(max,zip(*P)));me.transform(Matrix.Translation(-(a+b)/2));_bar[kind]=(me,b-a)
    me,d=_bar[kind];x,y,z,X_,Y_,Z_=k;c=Vector(((x+X_)/2,-(y+Y_)/2,(z+Z_)/2));D3=(abs(X_-x),abs(Y_-y),abs(Z_-z));o3=Vector(out);io=max(range(3),key=lambda i:abs(o3[i]));il=max((i for i in range(3) if i!=io),key=lambda i:D3[i]);iw=3-io-il
    ax=Vector([1.0 if i==il else 0 for i in range(3)]);ay=o3.cross(ax);M=Matrix((ax,ay,o3)).transposed().to_4x4();o=bpy.data.objects.new(name,me);C.objects.link(o);o.matrix_world=Matrix.Translation(c)@M@Matrix.Diagonal((D3[il]/d.x,D3[iw]/d.y,D3[io]/d.z,1))
    for i,sl in enumerate(o.material_slots):
        if led and 'lamp' in sl.material.name.lower():sl.link='OBJECT';sl.material=led
        elif not led:sl.link='OBJECT';sl.material=metalb
    return o
doorwood=wood.copy();doorwood.name='door_walnut'
def _lift(m,v):
    # نفس خشب المكتبة بس أفتح درجة زي صور الأبواب في الموقع
    t=m.node_tree;q=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'];h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=v;h.inputs['Saturation'].default_value=.92
    if q.links:t.links.new(q.links[0].from_socket,h.inputs['Color'])
    else:h.inputs['Color'].default_value=q.default_value
    t.links.new(h.outputs[0],q)
_lift(doorwood,2.1)
ORIG='E:/تنيم/3D/Taneem View/interior/apt08/Apt08_final.blend'
def orig(rx,skip='sled frame'):
    """قطع من ملف الشقة الأصلي في مكانها بالظبط"""
    if not os.path.exists(ORIG):print('NO ORIG');return []
    with bpy.data.libraries.load(ORIG,link=False) as (A,B):B.objects=[n for n in A.objects if re.search(rx,n) and not re.search(skip,n)]
    L=[o for o in B.objects if o]
    for o in list(L):
        p=o.parent
        while p and p not in L:L.append(p);p=p.parent
    for o in L:
        if not o.users_collection:C.objects.link(o)
        o.hide_render=o.hide_viewport=False;o.animation_data_clear()
    bpy.context.view_layer.update();print('ORIG',rx[:30],len(L));return L
def clearglass(m):
    """زجاج يعدّي ضوء الشمس والسما من غير ضل غلط"""
    t=m.node_tree;out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');src=out.inputs[0].links[0].from_socket;lp=t.nodes.new('ShaderNodeLightPath');mx=t.nodes.new('ShaderNodeMath');mx.operation='MAXIMUM';tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.93,.95,.94,1);mi=t.nodes.new('ShaderNodeMixShader')
    t.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);t.links.new(lp.outputs['Is Diffuse Ray'],mx.inputs[1]);t.links.new(mx.outputs[0],mi.inputs[0]);t.links.new(src,mi.inputs[1]);t.links.new(tr.outputs[0],mi.inputs[2]);t.links.new(mi.outputs[0],out.inputs[0])
# ===== وحدات المطبخ: قطع حقيقية من موديل kitchen_walnut بتتركب على مقاس الحوائط =====
def islands():
    o=grab(BKP('kitchen_walnut'),lambda x:x=='Kitchen cabinet')[0];me=o.data;M=o.matrix_basis;co=[M@v.co for v in me.vertices];pa=list(range(len(co)))
    def f(i):
        while pa[i]!=i:pa[i]=pa[pa[i]];i=pa[i]
        return i
    for e in me.edges:
        a,b=f(e.vertices[0]),f(e.vertices[1])
        if a!=b:pa[a]=b
    G={}
    for p in me.polygons:G.setdefault(f(p.vertices[0]),[]).append(p)
    R=[]
    for g in G.values():
        vs=sorted({i for p in g for i in p.vertices});P=[co[i] for i in vs];lo=[min(p[i] for p in P) for i in range(3)];hi=[max(p[i] for p in P) for i in range(3)];ix={k:j for j,k in enumerate(vs)}
        R.append((lo,hi,P,[[ix[i] for i in p.vertices] for p in g],g[0].material_index))
    return R
_isl=None
def cab(name,sel,src,dst,back,face,mat,uv=(1,True)):
    """sel: اختيار القطع، src: صندوق المصدر (x,y,z)، dst: (u0,u1,عمق,z0,z1)"""
    global _isl
    _isl=_isl or islands();V=[];F=[];(x0,x1),(y0,y1),(z0,z1)=src;u0,u1,D_,Z0,Z1=dst;c=(u0+u1)/2;w=u1-u0;A=Matrix.Rotation(math.radians(ANG[face]),4,'Z');L=(c,-back,0) if face in'NS' else (back,-c,0)
    for lo,hi,P,fs,mi in _isl:
        if sel(lo,hi,mi):
            k=len(V);V+=[Matrix.Translation(L)@A@Vector((((p.x-x0)/(x1-x0)-.5)*w,-(y1-p.y)/(y1-y0)*D_,Z0+(p.z-z0)/(z1-z0)*(Z1-Z0))) for p in P];F+=[[k+i for i in (f if x1>x0 else f[::-1])] for f in fs]
    assert V,name;o=mesh(name,V,F,mat);uvm(o.data,*uv);o.data.shade_smooth();o.data.set_sharp_from_angle(angle=.6);rec(name,[o]);return o
def base(u0,u1,back,face,drawers=True,body=1,D_=.60,top=.87):
    X=(.609,1.240);Y=(-.305,.305);Zs=(0,.85);I=lambda lo,hi:lo[0]>.608 and hi[0]<1.2405 and hi[2]<.8231 and lo[1]>-.31
    front=lambda lo,hi,m:I(lo,hi) and hi[1]<-.262;bod=lambda lo,hi:lo[1]<-.262 and hi[1]>.30 and lo[2]>.11 and hi[2]>.8 and lo[0]>.62 and hi[0]<1.2255 and hi[1]-lo[1]<.57
    cab('kitchen_unit',lambda lo,hi,m:I(lo,hi) and not front(lo,hi,m) and not bod(lo,hi) and lo[2]>-.01 and not(hi[2]<.1005 and hi[0]-lo[0]>.5),(X,Y,Zs),(u0,u1,D_,0,top),back,face,wood)
    cab('kitchen_plinth',lambda lo,hi,m:I(lo,hi) and hi[2]<.1005 and hi[0]-lo[0]>.5,(X,Y,Zs),(u0,u1,D_,0,.87),back,face,blackf)
    if body:cab('kitchen_body',lambda lo,hi,m:I(lo,hi) and bod(lo,hi),(X,Y,Zs),(u0,u1,D_,0,.87 if body==1 else body),back,face,blackf)
    if drawers:cab('kitchen_drawer',front,(X,Y,Zs),(u0,u1,D_,0,.87),back,face,wood)
def upper(u0,u1,back,face,cuts,z0=1.45,D_=.335):
    X=(-1.240,1.240);Y=(-.013,.305);Zs=(1.45,2.80);I=lambda lo,hi:lo[0]>-1.2405 and hi[0]<1.2405 and lo[2]>1.449 and lo[1]>-.0135
    door_=lambda lo,hi:hi[1]<.003
    cab('kitchen_upper_body',lambda lo,hi,m:I(lo,hi) and not door_(lo,hi),(X,Y,Zs),(u0,u1,D_,z0,H-.003),back,face,blackf)
    for a,b in zip(cuts,cuts[1:]):cab('kitchen_upper_door',lambda lo,hi,m:I(lo,hi) and door_(lo,hi) and lo[0]>.0 and hi[0]<.609,((.0005,.6095),Y,Zs),(a,b,D_,z0,H-.003),back,face,blackf)
def kitchen():
    E_,S_=7.19,7.09
    # الشمال: التلاجة
    [o.data.materials.append(blackf) for o in put('fridge_black',5.305,E_-.02,0,'W',1.04) if o.name.startswith('Legs') and not o.data.materials]
    # السفلي خشب غامق: ظهر حمام الضيوف (أدراج - فرن - أدراج) ثم الحوض والغسالة
    base(5.20,5.66,S_,'N');base(6.26,6.59,S_,'N');base(5.66,6.26,S_,'N',drawers=False,body=0);base(6.215,6.495,E_,'W',body=.58,top=.58)
    cab('oven_drawer',lambda lo,hi,m:lo[0]>.608 and hi[0]<1.2405 and hi[1]<-.262 and lo[2]<.12 and lo[1]>-.31 and hi[2]<.5,((.609,1.240),(-.305,.305),(.116,.461)),(5.66,6.26,.60,.115,.262),S_,'N',wood)
    put('oven_black',5.96,S_-.02,.272,'N',size=(.592,.585,.592));W_=put('washer_grey',5.908,E_-.01,.0,'W',size=(.60,.615,.855))
    # نفس ستانلس الموديل بس رمادي غامق
    for m in {sl.material for o in W_ for sl in o.material_slots if sl.material and sl.material.name.startswith('Stainless')}:
        for n in m.node_tree.nodes:
            for i in n.inputs:
                if n.type=='MIX' and i.type=='RGBA' and .3<i.default_value[0]<.4:i.default_value=(.075,.077,.08,1)
    # الرخام
    mu=(1.3,False);top_=lambda lo,hi,m:lo[2]>1.4495 and hi[2]<1.4705 and hi[0]-lo[0]>2;spl=lambda lo,hi,m:m==5 and hi[0]<.001;ZT=((.822,.85),(.87,.90));ex=((1.240,-1.239),(-.305,.305),ZT[0]);ed=(5.60,S_,.625,*ZT[1])
    cab('worktop',top_,((-1.240,1.240),(-.013,.305),(1.45,1.47)),(5.185,E_-.625,.625,.87,.90),S_,'N',marble,mu);cab('worktop',lambda lo,hi,m:m==2,ex,ed,E_,'W',marble,mu)
    sp=((-1.240,-.0),(.293,.305),(.85,1.45));cab('splash',spl,sp,(5.185,E_-.012,.012,.90,1.452),S_,'N',marble,mu);cab('splash',spl,sp,(5.60,S_,.012,.90,1.452),E_,'W',marble,mu)
    cab('sink',lambda lo,hi,m:m==3 and lo[2]>.59 and hi[2]<.8525 and hi[0]<0,ex,ed,E_,'W',libmat('sink_black','mattblack'))
    put('tap_black',6.53,7.172,.90,'W');put('hob_induction',5.96,S_-.055,.9002,'N')
    # العلوي أسود بحرف L من أول الحائط لآخره فوق الفرن
    upper(5.00,5.60,E_,'W',(5.0,5.60),1.80,.60);upper(5.60,S_,E_,'W',(5.60,6.177,6.755));upper(5.20,E_-.335,S_,'N',(5.20,5.66,6.26,E_-.335))
    put('hood_insert',5.96,S_-.02,1.440,'N')
    # الأجهزة على الرخام
    put('microwave_b',5.93,E_-.02,.90,'W');put('coffee_black',5.36,S_-.05,.90,'N');put('knives',6.42,S_-.05,.90,'N');put('decor_ribbed',6.88,S_-.06,.90,'N',.8);put('board',5.52,S_-.03,.90,'N',1.0) if 0 else None
    track(6.5,5.25,6.5,6.25);track(5.55,6.45,6.25,6.45,e=16)
# ===== أبواب وشبابيك =====
def door(face,u,at,w,latch):
    M=put('door_flush',u,at,0,face,size=(w+.004,None,D+.006),only='Edging|Door Leaf')
    r=M[0]
    while r.parent:r=r.parent
    # وش الباب على نفس مستوى الحائط والمقبض بس هو البارز
    lf=[o for o in M if o.name.startswith('Aluminium')];a,b=bbox(lf);mv={'N':(0,-at+.002-b.y,0),'S':(0,-at-.002-a.y,0),'E':(at+.002-b.x,0,0),'W':(at-.002-a.x,0,0)}[face];r.location+=Vector(mv)
    for o in M:
        if o.name.startswith('Door Leaf'):
            bpy.context.view_layer.update();me=o.data=o.data.copy();mw=o.matrix_world;l=me.uv_layers.active or me.uv_layers.new()
            for p in me.polygons:
                for i in p.loop_indices:c=mw@me.vertices[me.loops[i].vertex_index].co;l.data[i].uv=(c.z/1.2,(c.x+c.y)/1.2)
            me.uv_layers.active=l;l.active_render=True;[o.modifiers.remove(q) for q in list(o.modifiers) if q.type=='NODES'] ;o.data.materials.clear();o.data.materials.append(doorwood)
    rec('door_'+face,M)
    # أوكرة وردة مربعة سودا
    sg={'S':1,'N':-1,'E':-1,'W':1}[face];o_={'S':-1,'N':1,'E':-1,'W':1}[face];h=put('door_square',u+latch*(w/2-.115),at+o_*.115,1.0,face,only='^handle');paint(h,metalb)
    if latch==sg:
        r=h[0];q=u+latch*(w/2-.115)
        while r.parent:r=r.parent
        X=face in'NS';r.matrix_world=Matrix.Translation((2*q,0,0) if X else (0,-2*q,0))@Matrix.Diagonal((-1,1,1,1) if X else (1,-1,1,1))@r.matrix_world
def doors():
    # المقاسات وناحية القفل من ملف الشقة الأصلي
    for f,u,at,w,l in(('S',4.15,3.39,.90,1),('N',4.15,3.19,.90,1),('S',5.49,3.39,.80,-1),('N',5.49,3.19,.80,-1),('S',2.85,3.99,1.0,-1),('N',2.85,3.80,1.0,-1),('W',7.93,5.19,.80,1),('E',7.93,5.40,.80,1),('W',9.78,5.19,1.0,-1),('E',4.49,2.30,.80,1),('W',4.49,2.10,.80,1)):door(f,u,at,w,l)
def plates(face,u,at,sockets=1):
    put('switch_black',u,at,1.215,face,up='y');put('switch_black',u,at,1.120,face,up='y')
    if sockets:paint(put('socket_uk',u,at,1.025,face,up='y'),blackplate)
def switches():
    for f,u,at in(('S',4.70,3.39),('N',4.70,3.19),('N',4.985,3.19),('N',2.25,3.80),('W',9.18,5.19),('W',8.43,5.19),('E',4.99,2.30)):plates(f,u,at)
    for u in(5.50,6.42):paint(put('socket_uk',u,7.078,1.14,'N',up='y'),blackplate)
    paint(put('socket_uk',2.62,10.876,.72,'N',up='y'),blackplate)
def joints(face,at,a,b,skip=(),pitch=1.2):
    """فواصل ألومنيوم سودا رفيعة بين ألواح الحائط + خط أسود تحت السقف"""
    s_=1 if face in'SE' else -1;P_=lambda u0,u1,z0,z1:bar('wall_joint',(u0,at,z0,u1,at+s_*.0012,z1) if face in'NS' else (at,u0,z0,at+s_*.0012,u1,z1),{'N':(0,1,0),'S':(0,-1,0),'E':(1,0,0),'W':(-1,0,0)}[face])
    n=max(1,round((b-a)/pitch));P_(a,b,H-.010,H)
    for i in range(1,n):
        u=a+(b-a)*i/n
        if not any(p-.06<u<q+.06 for p,q in skip):P_(u-.003,u+.003,0,H-.01)
def walls_detail():
    joints('S',5.59,.44,3.6);joints('W',5.19,7.29,10.88,((7.53,8.33),(9.28,10.28),(8.37,8.49),(9.12,9.24)));joints('S',3.39,3.6,4.8,((3.7,4.6),));joints('W',4.8,3.39,4.99);joints('E',3.6,3.39,5.59,((4.7,4.8),))
    joints('N',10.88,3.82,5.19);joints('N',3.19,4.21,7.99,((5.09,5.89),(4.9,5.05)));joints('W',7.99,.2,3.19);joints('E',3.6,2.45,3.19)
    joints('S',.2,1.62,3.4,((2.0,2.7),));joints('W',3.4,.2,3.8);joints('E',.2,1.62,3.19)
def windows():
    W=orig(r'^Window \| ');[clearglass(m) for m in {x for o in W if o.type=='MESH' for x in o.data.materials if x and 'Glass' in x.name}]
    for ax,a,b,z0,z1 in WINS:
        light('AREA',(-.03,-(a+b)/2,(z0+z1)/2) if ax=='x' else ((a+b)/2,.03,(z0+z1)/2),1,(1,1,1),(0,math.radians(-90),0) if ax=='x' else (math.radians(-90),0,0),shape='RECTANGLE',**(dict(size=z1-z0,size_y=b-a) if ax=='x' else dict(size=b-a,size_y=z1-z0))).data.cycles.is_portal=True
# ===== ستائر بيج سادة من موديل الستارة =====
_cv={}
def curtain(ax,s0,s1,d,sh=False,flip=1):
    if sh not in _cv:
        r,vis,a,b=raw(BKP('curtain' if sh else 'curtain_b'));o=next(o for o in vis if o.name.startswith('Voilage' if sh else 'Rideau'))
        for p in list(bpy.data.objects):
            if p.name in C.objects:p.update_tag()
        bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));me.transform(o.matrix_world);P=[v.co for v in me.vertices];a=Vector(map(min,zip(*P)));b=Vector(map(max,zip(*P)));me.transform(Matrix.Translation((-(a.x+b.x)/2,-(a.y+b.y)/2,-a.z)))
        if not sh:me.materials.clear();me.materials.append(drape)
        me.shade_smooth();kill=[r]+list(r.children_recursive);[bpy.data.objects.remove(q) for q in kill];_cv[sh]=(me,b-a)
    me,q=_cv[sh];o=bpy.data.objects.new('curtain_sheer' if sh else 'curtain',me);C.objects.link(o);c=(s0+s1)/2;o.scale=(flip*(s1-s0)/q.x,.17/q.y if not sh else .07/q.y,3.06/q.z);o.location=(c,-d,.008) if ax=='y' else (d,-c,.008);o.rotation_euler.z=0 if ax=='y' else math.pi/2;rec(o.name,[o])
    if not sh:o.modifiers.new('t','SOLIDIFY').thickness=.0012
# ===== إضاءة =====
GROOVE=[]
def track(x0,y0,x1,y1,spots=None,lin=None,e=30):
    """تراك مغناطيسي غاطس في السقف بوحدات خطية مسطحة (زي صورة الموقع)"""
    dx,dy=x1-x0,y1-y0;ln=math.hypot(dx,dy);n=max(1,round(ln/1.64));q=ln/n;GROOVE.append((min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1)))
    for i in range(n):
        cx,cy=x0+dx*(i+.5)/n,y0+dy*(i+.5)/n;r=stand('track',cx,cy,H-.001,-math.degrees(math.atan2(dy,dx)),up='-z',size=(q,None,None),only='Track in side|Bar Cover|Unlenked')
        LOG.pop();rec('track',r)
        for o in r:
            if 'Unlenked' in o.name:
                m,M_=bbox([o]);c=(m+M_)/2
                for k in(-.13,0,.13):light('SPOT',(c.x+k*dx/ln,c.y-k*dy/ln,H-.006),e*.75,WARM,spot_size=math.radians(80),spot_blend=.8,shadow_soft_size=.02)
def grooves():
    for o in [o for o in C.objects if o.name.startswith('ceiling')]:
        a,b=bbox([o])
        for x0,y0,x1,y1 in GROOVE:
            if x1>a.x and x0<b.x and -y0>a.y and -y1<b.y:
                c=pb('cut',(x0-.021 if x1-x0<.01 else x0-.002,y0-.021 if y1-y0<.01 else y0-.002,H-.05,x1+.021 if x1-x0<.01 else x1+.002,y1+.021 if y1-y0<.01 else y1+.002,H+.045),dark);q=o.modifiers.new('b','BOOLEAN');q.object=c;q.solver='EXACT';bpy.context.view_layer.update();m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=m;bpy.data.objects.remove(c)
def downlight(x,y,z=2.6,e=48):
    r=stand('downlight',x,y,z-.029);light('SPOT',(x,-y,z-.035),e,WARM,spot_size=math.radians(115),spot_blend=.9,shadow_soft_size=.035)
def lampon(x,y,z,sc=.85,e=3.2):stand('tablelamp',x,y,z,0,sc);light('POINT',(x,-y,z+.33*sc),e,(1,.66,.40),shadow_soft_size=.025)
rugmat=fabric('rug_plain_plush',(.47,.405,.32),.5,tex='curly_teddy_natural',sheen=.45,var=.07,bump=.004)
def rug(x,y,w,d):
    for o in stand('rug_fur',x,y,.012,0,size=(w,d,None)):
        o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(rugmat)
        for p in o.particle_systems:
            q=p.settings=p.settings.copy();q.count=int(9000*w*d);q.rendered_child_count=30;q.child_percent=3;q.display_percentage=25;q.material=1;q.brownian_factor=.004
def bedlight(x,y0,y1,z=.80):
    for k in((x,y0,z,x+.01,y1,z+.014),(x,y0,.2,x+.01,y0+.014,z),(x,y1-.014,.2,x+.01,y1,z)):bar('bed_led',k,(1,0,0),bedled)
def cushions(x):pass
def dressing(u,back,face,w):
    """دولاب بأبواب زجاج، جواه وحدة أرفف وعلّاقات حقيقية وهدوم ونور"""
    A=Matrix.Rotation(math.radians(ANG[face]),4,'Z');L=Matrix.Translation((u,-back,0) if face in'NS' else (back,-u,0))@A;pt=lambda a,d:(lambda v:(v.x,-v.y))(L@Vector((a,-d,0)));fx=w/1.96;zs=2.62/2.05
    paint(put('wardrobe_glass',u,back,0,face,size=(w,.60,2.80)),blackf,'plastic_simple');W_=1.86*fx
    paint(put('wardrobe_open2',u,back+(.045 if face=='E' else -.045)*(1 if face in'ES' else 1),.012,face,size=(W_,.45,2.62)),wood,'Desk wood')
    for lo,rod,n in((-.42,1.97,7),(-.42,.89,7),(.05,1.97,7)): # علّاقات فاضية مستنية الأثواب
        for i in range(n):x,y=pt((lo+.37*i/(n-1))*fx,.27);stand('hanger',x,y,rod*zs-.115,ANG[face]+90,up='y',size=(.40,.012,.115))
    for a in(-.915,-.46,0,.46,.90):
        p,q=pt(a*fx,.515),pt(a*fx+.008,.523);v=A.to_3x3()@Vector((0,1,0));bar('dress_led',(p[0],p[1],.10,q[0],q[1],2.60),[round(c) for c in v],dressled)
    p,q=pt(-w/2-.01,0),pt(w/2+.01,.60);pb('wall_over_wardrobe',(p[0],p[1],2.802,q[0],q[1],H),wall)
# ===== الصالة والسفرة =====
def living():
    tiles('tv_panel',(1.42,-10.878,0),(1,0,0),(0,0,1),2.4,2.9,seed=9)
    paint(put('tvunit',2.70,10.875,.28,'N',up='y',size=(3.4,.42,.32)),wood,'^Black wood');put('tv',2.70,10.865,1.02,'N',.86)
    for o in load(BKP('living_sofa_beige_velvet'),(2.76,-8.63,0),0,1,drop=lambda o:re.match('cushion.0(09|11|12)|throw.003',o.name)):
        m_={'cushion.013':olivev,'cushion.010':rust}.get(o.name[:11])
        if m_:o.data.materials.clear();o.data.materials.append(m_)
    rug(2.7,9.70,3.4,1.8);stand('coffee_travertine',2.70,9.92,.0)
    for o in orig(r'^Decor \| Coffee table'):o.location.z+=.0
    orig(r'^Decor \| (Dining bowl|Ledge|Living plant|TV unit)|^Dining \| Floating ledge|^Living \| Lounge chair William 1|^Skirting shadow \| Living')
    for o in bpy.data.objects:
        if o.name.startswith('Dining | Floating ledge'):o.data.materials.clear();o.data.materials.append(doorwood);uvm(o.data)
    for a,b,q in((5.95,6.39,1),(7.51,7.95,-1),(8.90,9.32,1),(10.36,10.78,-1)):curtain('x',a,b,.325,flip=q)
    stand('floorlamp',.56,9.05,0,0,1.12,drop='(?i)wire|plug|cable|curve');light('POINT',(.56,-9.05,1.46),8,(1,.64,.38),shadow_soft_size=.11)
    paint(stand('table_round',2.55,6.87,size=(1.0,1.0,.75)),wood,'marble')
    for dx,dy,r_ in((0,.68,0),(.68,0,90),(-.68,0,270),(0,-.68,180)):
        for o in load(BKP('dining_chair_upholstered'),(2.55+dx,-6.87-dy,0),r_+180,1):
            for sl in o.material_slots:
                m=sl.material
                if 'Cushion' in m.name:sl.link='OBJECT';sl.material=olive
                elif m.name.startswith('Leg'):sl.link='OBJECT';sl.material=metalb
    put('ac_split',1.15,5.59,2.42,'S',up='y');track(1.45,6.87,3.65,6.87);track(.8,7.785,4.6,7.785);track(.55,9.87,4.85,9.87);track(4.195,3.85,4.195,5.05)
def bed1():
    put('bed_soft',1.695,7.90,0,'W',drop='^Frame|^Plane');bedlight(7.95,.78,2.61)
    for u in(.47,2.92):put('nightstand_float',u,7.985,.24,'W',.70,up='y',drop='^Book')
    lampon(7.86,.38,.487);lampon(7.86,2.83,.487);dressing(1.45,3.605,'E',1.96)
    rug(6.25,1.695,2.9,2.5);stand('pouf',5.15,2.55,0);stand('plant_bird2',4.72,.98,0,60,.72)
    curtain('y',4.28,4.92,.325);curtain('y',6.70,7.30,.325,flip=-1);curtain('y',4.90,6.72,.24,True)
    put('ac_split',7.35,3.19,2.42,'N',up='y');track(4.9,.7,4.9,2.7);track(7.15,.42,7.55,.42,e=10);track(7.15,2.97,7.55,2.97,e=10)
def bed2():
    put('bed_gamma',1.62,3.31,0,'W');bedlight(3.355,.72,2.52,.82)
    for u in(.44,2.80):put('nightstand_float',u,3.395,.24,'W',.64,up='y',drop='^Book')
    lampon(3.27,.35,.466,.8);lampon(3.27,2.71,.466,.8);dressing(1.19,3.795,'N',1.95)
    rug(1.75,1.62,2.3,2.4);stand('pouf',.75,2.35,0);stand('plant_bird2',.95,.95,0,120,.70)
    curtain('y',.98,1.55,.325);curtain('x',.98,1.55,.325,flip=-1)
    put('ac_split',2.35,.2,2.45,'S',up='y');track(1.795,.75,1.795,2.85,e=26)
# ===== الحمامات =====
def bathtiles(xa,xb,y0,yw,Zc,gaps,seed):
    """نفس البورسلين على كل الحوائط، gaps: فتحات الأبواب (حائط، من، إلى)"""
    for n_ in'SNWE':
        ln=(xb-xa) if n_ in'SN' else (yw-y0);g=[(a,b) for w_,a,b in gaps if w_==n_];O=lambda q:{'S':(q,-yw+.002),'N':(q,-y0-.002),'W':(xa+.002,-q),'E':(xb-.002,-q)}[n_];U={'S':(1,0,0),'N':(-1,0,0),'W':(0,-1,0),'E':(0,1,0)}[n_];A_,B_=(xa,xb) if n_ in'SN' else (y0,yw)
        def seg(a,b,z0,z1):
            o=O(a if n_ in'SW' else b);tiles('bathwall',(*o,z0),U,(0,0,1),b-a,z1-z0,seed=seed+ord(n_))
        if g:a,b=g[0];seg(A_,a,0,Zc);seg(b,B_,0,Zc);seg(a,b,D,Zc)
        else:seg(A_,B_,0,Zc)
def bath_shower(xs,d,W_,y0,yw,gaps,seed,tow):
    X=lambda a:xs+d*a;xa,xb=min(xs,X(W_)),max(xs,X(W_));bathtiles(xa,xb,y0,yw,2.6,gaps,seed);in_='W' if d>0 else 'E'
    put('vanity_white',X(.40),yw-.003,.50,'N',.88,up='y');put('toilet',X(.98),yw-.003,.10,'N',up='y');put('shower_panel',yw-.495,X(W_)-d*.003,.004,in_,up='y',size=(.98,W_-1.24,2.12));put('shower_black',(y0+yw)/2+.02,X(W_)-d*.003,.33,in_,up='y')
    mx_=(1.24+W_)/2;stand('floor_drain',X(mx_),(y0+yw)/2,.0015);stand('floor_drain',X(.98),y0+.45,.0015);put('towel_rack',tow[1],tow[2],.85,tow[0],.8,up='y')
    for x in(.45,1.0,mx_):downlight(X(x),(y0+yw)/2)
def bath_e():bath_shower(5.0,1,2.19,3.39,4.8,[('N',5.14,5.85)],3,('E',3.90,5.003))
def bath_s():bath_shower(2.1,-1,1.9,3.99,5.39,[('E',4.30,5.0)],11,('S',1.55,3.993))
def bath_g():
    bathtiles(5.4,7.19,7.29,8.39,2.6,[('W',7.55,8.31)],7);put('vanity_white',6.18,7.293,.50,'S',.85,up='y');put('toilet',7.95,7.187,.10,'W',up='y');stand('floor_drain',6.35,8.10,.0015);put('towel_rack',6.15,8.387,.85,'N',.8,up='y')
    for x in(5.85,6.75):downlight(x,7.84)
def coves():
    for k in [(.42,5.62,2.98,.437,10.86,3.0),(3.62,.42,2.98,7.97,.437,3.0),(.42,.44,2.98,.437,1.68,3.0),(.44,.42,2.98,1.68,.437,3.0)]:bar('curtain_led',k,(0,0,-1),cove)
for q,nm,f_ in(('L','Living_Dining',living),('K','Kitchen',kitchen),('1','Bedroom_1',bed1),('2','Bedroom_2',bed2),('E','Bath_Ensuite',bath_e),('G','Bath_Guest',bath_g),('S','Bath_Bedroom_2',bath_s),('','Doors_Windows',lambda:(doors(),windows(),switches(),walls_detail(),coves()))):
    if q in ROOMS:
        was=set(C.objects);f_();g=bpy.data.collections.new(nm);C.children.link(g)
        for o in [o for o in C.objects if o not in was]:g.objects.link(o);C.objects.unlink(o)
        print('ROOM',nm,len(g.objects),round(_t.time()-_T0),'s',flush=True)
grooves()
g=bpy.data.collections.new('Ceiling');C.children.link(g)
for o in [o for o in C.objects if re.match('ceiling|slab_top|bath_ceiling',o.name)]:g.objects.link(o);C.objects.unlink(o)
g=bpy.data.collections.new('Walls_Floors');C.children.link(g)
for o in [o for o in C.objects if o.type=='MESH']:g.objects.link(o);C.objects.unlink(o)
import json;json.dump(LOG,open(os.path.abspath(arg.get('log','fit.json')),'w'))
