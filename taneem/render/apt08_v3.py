# شقة 08 - تنيم فيو: بناء المشهد الواقعي ورندره
# blender -b --python apt08_v3.py -- v=<a|b|k|n|d|m|c|e|g|all> w=1920 s=128 o=out.png [dev=GPU|CPU] [blend=file.blend nor=1]
# LIB = مسار مكتبة الأصول (Poly Haven + BlenderKit)، ومن غيره بيستخدم فولدر ph المؤقت
import time as _t;_T0=_t.time()
import bpy,sys,os,math,random,re
from mathutils import Vector,Euler
arg=dict(a.split('=',1) for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]) if '=' in a);W=int(arg.get('w',640));SPP=int(arg.get('s',48));OUT=arg.get('o','r.png')
random.seed(4);HERE=os.path.dirname(os.path.abspath(__file__))+'/';LIB=arg.get('lib','')
R=(HERE if LIB else os.path.abspath('.')+'/');K='/home/user/khronosgroup/gltf-sample-assets/Models/'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;C=s.collection
def img(p,data=False):
    i=bpy.data.images.load(p,check_existing=True)
    if data:i.colorspace_settings.name='Non-Color'
    return i
_ix={}
def lib_tex(tex,k):
    import glob
    p=glob.glob(f'{LIB}/Materials_PolyHaven/*/{tex}/textures/{tex}_'+{'Diffuse':'diff','nor_gl':'nor_gl','Rough':'rough','Displacement':'disp'}[k]+'_2k.*');assert p,(tex,k);return p[0]
def lib_model(n):
    import glob
    p=glob.glob(f'{LIB}/Models/*/{n}/{n}_2k.blend');assert p,n;return p[0]
def pbr(name,tex,size,tint=None,rough=(0,1),nstr=1,rot=0,hsv=None,**kw):
    """خامة مصورة بإحداثيات العالم: size = مقاس البلاطة بالمتر"""
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];L=t.links.new
    co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/size,)*3;mp.inputs['Rotation'].default_value=(0,0,rot);L(co.outputs['UV' if kw.get('uv') else 'Object'],mp.inputs[0])
    def T(k,d):
        n=t.nodes.new('ShaderNodeTexImage');n.image=img(lib_tex(tex,k) if LIB else R+f'ph/t/{tex}/{k}.jpg',d)
        if not kw.get('uv'):n.projection='BOX';n.projection_blend=.1
        L(mp.outputs[0],n.inputs[0]);return n.outputs[0]
    c=T('Diffuse',False)
    if hsv:
        h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Hue'].default_value,h.inputs['Saturation'].default_value,h.inputs['Value'].default_value=hsv;L(c,h.inputs['Color']);c=h.outputs[0]
    if tint:
        x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[0].default_value=tint[3];L(c,x.inputs[6]);x.inputs[7].default_value=(*tint[:3],1);c=x.outputs[2]
    L(c,b.inputs['Base Color'])
    r=t.nodes.new('ShaderNodeMapRange');r.inputs[3].default_value,r.inputs[4].default_value=rough;L(T('Rough',True),r.inputs[0]);L(r.outputs[0],b.inputs['Roughness'])
    if kw.get('uv'):
        n=t.nodes.new('ShaderNodeNormalMap');n.inputs[0].default_value=nstr;L(T('nor_gl',True),n.inputs[1]);L(n.outputs[0],b.inputs['Normal'])
    else:
        n=t.nodes.new('ShaderNodeBump');n.inputs['Strength'].default_value=min(nstr,1);n.inputs['Distance'].default_value=kw.get('bump',.003);L(T('Displacement',True),n.inputs['Height']);L(n.outputs[0],b.inputs['Normal'])
    return m
def flat(name,col,rough=.5,metal=0,**k):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
    return m
def emit(name,col,e):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=e;return m
def mesh(name,v,f,mat,smooth=False,uv=None):
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.materials.append(mat);o=bpy.data.objects.new(name,m);C.objects.link(o)
    if uv:
        l=m.uv_layers.new()
        for p in m.polygons:
            for i in p.loop_indices:l.data[i].uv=uv[m.loops[i].vertex_index]
    if smooth:m.shade_smooth()
    return o
def box(name,a,b,mat,bev=0):
    v=[(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])];o=mesh(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat)
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3
    return o
def load(path,loc,rot=0,scale=1,only=None,drop=None):
    if path.endswith('.blend'):
        with bpy.data.libraries.load(path) as (A,B):B.objects=[x for x in A.objects if not re.search('_LOD[1-9]',x)]
        n=[o for o in B.objects if o and o.type in('MESH','EMPTY','CURVES')]
        if drop:
            for o in [o for o in n if drop(o)]:n.remove(o);bpy.data.objects.remove(o)
        for o in n:C.objects.link(o)
        for o in n:
            if o.parent and o.parent not in n:m_=o.matrix_world.copy();o.parent=None;o.matrix_world=m_
    else:
        old=set(s.objects);bpy.ops.import_scene.gltf(filepath=path);n=[o for o in s.objects if o not in old]
    for o in n:
        if o.type=='LIGHT':o.hide_render=True
    if only:
        for o in n:
            if o.type=='MESH' and not only(o):o.hide_render=True
    bpy.context.view_layer.update();M=[o for o in n if o.type=='MESH' and not o.hide_render];P=[o.matrix_world@Vector(c) for o in M for c in o.bound_box]
    a=Vector(map(min,zip(*P)));b=Vector(map(max,zip(*P)));e=bpy.data.objects.new('e',None);C.objects.link(e);h=bpy.data.objects.new('h',None);C.objects.link(h)
    for o in n:
        if o.parent is None:o.parent=h
    h.parent=e;h.location=-Vector(((a.x+b.x)/2,(a.y+b.y)/2,a.z));e.location=loc;e.rotation_euler=(0,0,math.radians(rot));e.scale=(scale,)*3;return M
PH=lambda n:lib_model(n) if LIB else R+f'ph/m/{n}/{n}.gltf'
def BK(n):
    import glob
    return glob.glob(f'{LIB}/BlenderKit/{n}/*.blend')[0]

import bmesh
def pb(name,k,mat,bev=0):x,y,z,X,Y,Z=k;return box(name,(min(x,X),-max(y,Y),z),(max(x,X),-min(y,Y),Z),mat,bev)
gl=bpy.data.materials.new('glass');gl.use_nodes=True;t=gl.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeMixShader');tr=t.nodes.new('ShaderNodeBsdfTransparent');gs=t.nodes.new('ShaderNodeBsdfGlossy');gs.inputs['Roughness'].default_value=0;fr=t.nodes.new('ShaderNodeFresnel')
for a,b in((fr.outputs[0],mx.inputs[0]),(tr.outputs[0],mx.inputs[1]),(gs.outputs[0],mx.inputs[2]),(mx.outputs[0],o.inputs[0])):t.links.new(a,b)
def light(kind,loc,e,col,rot=(0,0,0),**k):
    d=bpy.data.lights.new('l',kind);d.energy=e;d.color=col
    for a,b in k.items():setattr(d,a,b)
    o=bpy.data.objects.new('l',d);o.location=loc;o.rotation_euler=rot;C.objects.link(o);return o
cush=[]
def cushion(loc,size,rot=(0,0,0),press=2.2,mat=None,shrink=-.06):
    sx,sy,sz=size;g=.021;import bmesh
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v_ in bm.verts:v_.co=Vector((v_.co.x*sx,v_.co.y*sy,v_.co.z*sz))
    for ax,q in((0,sx),(1,sy),(2,sz)):
        c=max(1,int(q/g));es=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co)[ax])>1e-4 and abs(abs((e.verts[0].co-e.verts[1].co)[ax])-q)<1e-3]
        bmesh.ops.subdivide_edges(bm,edges=es,cuts=c-1,use_grid_fill=True)
    rr=random.Random(hash(loc)%997)
    for v_ in bm.verts:v_.co+=Vector((rr.gauss(0,.0012),rr.gauss(0,.0012),rr.gauss(0,.0012)))
    m=bpy.data.meshes.new('cushion');bm.to_mesh(m);bm.free();o=bpy.data.objects.new('cushion',m);C.objects.link(o);m.materials.append(mat or fab);o.location=loc;o.rotation_euler=rot
    c=o.modifiers.new('cloth','CLOTH');q=c.settings;q.quality=5;q.mass=.35;q.tension_stiffness=q.compression_stiffness=14;q.shear_stiffness=6;q.bending_stiffness=.35;q.use_pressure=True;q.uniform_pressure_force=press;q.shrink_min=shrink;q.effector_weights.gravity=.0;q.air_damping=4;c.point_cache.frame_start=1;c.point_cache.frame_end=60;cush.append(o);return o
def lathe(prof,x,y,mat,k=96):
    v=[(x+r_*math.cos(i/k*2*math.pi),y+r_*math.sin(i/k*2*math.pi),z) for r_,z in prof for i in range(k)];f=[(a*k+i,a*k+(i+1)%k,(a+1)*k+(i+1)%k,(a+1)*k+i) for a in range(len(prof)-1) for i in range(k)];f+=[tuple(range(k))[::-1],tuple(range((len(prof)-1)*k,len(prof)*k))]
    o=mesh('lathe',v,f,mat);o.data.shade_smooth();o.data.set_sharp_from_angle(angle=.7);return o
def dk(M,col=(.028,.025,.023),r=.55,name='clayblack'):
    m=bpy.data.materials.get(name) or flat(name,col,r)
    for o in M:
        for sl in o.material_slots:
            b=next((n for n in sl.material.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            for q in ('Base Color',):
                for l in list(b.inputs[q].links):sl.material.node_tree.links.remove(l)
            b.inputs['Base Color'].default_value=(*col,1)
def pil(name,col,loc,rot,sc=.78):
    m=pbr(name,'rough_linen',.3,tint=(*col,.93),rough=(.75,1),nstr=.8,uv=1)
    for o in load(PH('throw_pillows_01'),loc,rot,sc):o.data.materials.clear();o.data.materials.append(m)
def picture(file,a,b,wallaxis):
    m=bpy.data.materials.new(file);m.use_nodes=True;t=m.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=img(HERE+file);t.links.new(i.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']);t.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85
    (x,y,z),(X_,Y_,Z_)=a,b;d=.03
    if wallaxis=='y':
        mesh('art',[(X_,-y-d,z),(x,-y-d,z),(x,-y-d,Z_),(X_,-y-d,Z_)],[(0,1,2,3)],m,uv=[(0,0),(1,0),(1,1),(0,1)])
        for k in((x-.02,y,z-.02,X_+.02,y+.04,z),(x-.02,y,Z_,X_+.02,y+.04,Z_+.02),(x-.02,y,z,x,y+.04,Z_),(X_,y,z,X_+.02,y+.04,Z_)):pb('pf',k,black,.002)
    else:
        mesh('art',[(x-d,-y,z),(x-d,-Y_,z),(x-d,-Y_,Z_),(x-d,-y,Z_)],[(0,1,2,3)],m,uv=[(0,0),(1,0),(1,1),(0,1)])
        for k in((x-.04,y-.02,z-.02,x,Y_+.02,z),(x-.04,y-.02,Z_,x,Y_+.02,Z_+.02),(x-.04,y-.02,z,x,y,Z_),(x-.04,Y_,z,x,Y_+.02,Z_)):pb('pf',k,black,.002)
lin=bpy.data.materials.new('shade');lin.use_nodes=True;t=lin.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');a=t.nodes.new('ShaderNodeBsdfTranslucent');a.inputs[0].default_value=(.85,.74,.6,1);b=t.nodes.new('ShaderNodeBsdfDiffuse');b.inputs[0].default_value=(.82,.76,.66,1);m=t.nodes.new('ShaderNodeMixShader');m.inputs[0].default_value=.55;t.links.new(a.outputs[0],m.inputs[1]);t.links.new(b.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],o.inputs[0])

VIEW=arg.get('v','a');ROOMS={'a':'L','b':'LK','k':'LK','n':'1','d':'1','m':'2','c':'2','e':'E','g':'G','s':'LK','h':'1','all':'LK12EGS'}[VIEW]
T=3.2;H=2.95;D=2.40;WARM=(1,.80,.60)
def symglass(m):
    # انعكاس متساوي من وشّي الزجاج
    t=m.node_tree;f=next(n for n in t.nodes if n.type=='FRESNEL');g=t.nodes.new('ShaderNodeNewGeometry');q=t.nodes.new('ShaderNodeMapRange');q.inputs[3].default_value=1.45;q.inputs[4].default_value=1/1.45;t.links.new(g.outputs['Backfacing'],q.inputs[0]);t.links.new(q.outputs[0],f.inputs[0])
# ===== الخامات =====
wall=pbr('Jotun_1928_75','white_plaster_rough_01',2.4,tint=(.835,.808,.745,.93),rough=(.7,1),nstr=.2,bump=.0008)
ceil=flat('ceiling_white',(.84,.83,.80),.92);black=flat('black_metal',(.018,.017,.016),.38,.85);dark=flat('gap',(.02,.018,.016),.9);steel=flat('steel',(.55,.54,.52),.28,1)
white=flat('ceramic',(.86,.86,.84),.07,0,Coat_Weight=.4);plastic=flat('ac_white',(.80,.80,.78),.32);blackglass=flat('black_glass',(.006,.006,.007),.05)
walnut=pbr('walnut','walnut_veneer',1.1,rough=(.3,.7),nstr=.3,hsv=(.5,1.0,.62),bump=.0004,rot=math.pi/2)
wv=pbr('walnut_door','walnut_veneer',1.3,rough=(.32,.7),nstr=.3,hsv=(.5,1.0,.62),bump=.0004)
cab=flat('cabinet_taupe',(.45,.385,.31),.45)
def porc(name,uv=True,size=1.2):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];L=t.links.new;c=t.nodes.new('ShaderNodeTexCoord');i=t.nodes.new('ShaderNodeTexImage');i.image=img(HERE+'porcelain.jpg')
    if uv:L(c.outputs['UV'],i.inputs[0])
    else:
        mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/size,1/size,2/size);L(c.outputs['Object'],mp.inputs[0]);L(mp.outputs[0],i.inputs[0]);i.projection='BOX';i.projection_blend=.05
    L(i.outputs[0],b.inputs['Base Color']);r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.4;r.inputs[2].default_value=.9;r.inputs[3].default_value=.40;r.inputs[4].default_value=.24;L(i.outputs[0],r.inputs[0]);L(r.outputs[0],b.inputs['Roughness'])
    p=t.nodes.new('ShaderNodeBump');p.inputs['Distance'].default_value=.0004 if uv else .00012;p.inputs['Strength'].default_value=.35 if uv else .15;L(i.outputs[0],p.inputs['Height']);L(p.outputs[0],b.inputs['Normal']);return m
por=porc('porcelain_60x120');slab=porc('porcelain_slab',False);grout=flat('grout',(.50,.46,.40),.95)
_lum={}
def lum(tex):
    # متوسط وتباين صورة القماش عشان اللون المطلوب يطلع مظبوط مهما كانت الصورة
    if tex not in _lum:
        import numpy as np
        i=bpy.data.images.load(lib_tex(tex,'Diffuse') if LIB else R+f'ph/t/{tex}/Diffuse.jpg');i.scale(256,256);a=np.array(i.pixels[:]).reshape(-1,4)[:,:3];bpy.data.images.remove(i)
        a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)@np.array([.3,.59,.11]);d=max(3*a.std(),.12*a.mean());_lum[tex]=(float(a.mean()-d),float(a.mean()+d))
    return _lum[tex]
def fabric(name,col,size=.35,mix_=.9,b_=1,sheen=.25,var=.16,tex=None,bump=.0018):
    """كتان: اللون ثابت وصورة النسيج بتغمّق وتفتّح حواليه، فالخيط يبان من غير ما اللون يبهت"""
    tex=tex if LIB and tex else 'rough_linen';lo,hi=lum(tex);m=pbr(name,tex,size,rough=(.7,1),nstr=b_,bump=bump,hsv=(.5,0,1));t=m.node_tree;L=t.links.new;q=t.nodes['Principled BSDF'];src=q.inputs['Base Color'].links[0].from_socket
    g=t.nodes.new('ShaderNodeMapRange');g.inputs[1].default_value=lo;g.inputs[2].default_value=hi;g.inputs[3].default_value=1-var*1.6;g.inputs[4].default_value=1+var*1.6;L(src,g.inputs[0])
    v=t.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=col;L(g.outputs[0],v.inputs['Scale']);L(v.outputs[0],q.inputs['Base Color'])
    q.inputs['Sheen Weight'].default_value=sheen;q.inputs['Sheen Roughness'].default_value=.5;q.inputs['Sheen Tint'].default_value=(*[min(1,.35+c) for c in col],1);return m
def velvet(name,col,m=None):
    """قطيفة: وبر مفروش في اتجاهات مختلفة (بقع فاتحة وغامقة) + لمعة أطراف"""
    if m is None:m=flat(name,col)
    t=m.node_tree;L=t.links.new;q=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    for l in list(q.inputs['Base Color'].links):t.links.remove(l)
    c=t.nodes.new('ShaderNodeTexCoord');a=t.nodes.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=7;a.inputs['Detail'].default_value=9;a.inputs['Roughness'].default_value=.7;a.inputs['Distortion'].default_value=.45;L(c.outputs['Object'],a.inputs['Vector'])
    g=t.nodes.new('ShaderNodeMapRange');g.inputs[1].default_value=.32;g.inputs[2].default_value=.68;g.inputs[3].default_value=.80;g.inputs[4].default_value=1.17;L(a.outputs[0],g.inputs[0])
    v=t.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=col;L(g.outputs[0],v.inputs['Scale']);L(v.outputs[0],q.inputs['Base Color'])
    h=t.nodes.new('ShaderNodeMapRange');h.inputs[1].default_value=.3;h.inputs[2].default_value=.7;h.inputs[3].default_value=.15;h.inputs[4].default_value=.75;L(a.outputs[0],h.inputs[0]);L(h.outputs[0],q.inputs['Sheen Weight'])
    q.inputs['Roughness'].default_value=.75;q.inputs['Sheen Roughness'].default_value=.33;q.inputs['Sheen Tint'].default_value=(1,.88,.72,1);return m
fab=fabric('boucle_ivory',(.62,.56,.47),.30,tex='wool_boucle',bump=.004);sand=fabric('velvet_sand',(.40,.31,.22),.5,tex='velour_velvet',sheen=.35);olive=fabric('knit_olive',(.088,.088,.052),.35,tex='knitted_fleece',bump=.004);rust=fabric('velvet_rust',(.22,.07,.03),.5,tex='velour_velvet',sheen=.22);olivev=fabric('velvet_olive',(.065,.066,.036),.5,tex='velour_velvet',sheen=.22)
sheet=fabric('cotton_white',(.74,.71,.66),.35,tex='waffle_pique_cotton',sheen=.3,var=.08,bump=.0015);poplin=fabric('poplin_white',(.76,.74,.70),.5,tex='stretch_poplin',sheen=.3,var=.07,bump=.0006);taupe=fabric('linen_taupe',(.30,.245,.19),.35,tex='rough_linen');char=fabric('linen_charcoal',(.06,.055,.05))
drape=fabric('curtain_beige',(.66,.585,.475),.45,.965,.8);terry=pbr('terry','curly_teddy_natural',.16,tint=(.76,.72,.65,.7),rough=(.9,1),bump=.0015)
led=lambda n,e,c=(1,.70,.42):emit(n,c,e)
cove=led('curtain_led',22);bedled=led('bed_led',75);dressled=led('dressing_led',16,(1,.76,.52));diff=emit('track_diffuser',(1,.86,.70),18)
# ===== بلاط 60×120 بفواصل حقيقية =====
def tiles(name,o,u,v,W_,H_,tw=1.2,th=.6,gap=.002,seed=1):
    o,u,v=Vector(o),Vector(u),Vector(v);n=u.cross(v)*(1 if abs(u.cross(v).z)>.5 else -1);r=random.Random(seed);V=[];F=[];U=[]
    j=0
    while j*th<H_-1e-4:
        i=0
        while i*tw<W_-1e-4:
            a0,a1=i*tw+gap/2,min((i+1)*tw-gap/2,W_);b0,b1=j*th+gap/2,min((j+1)*th-gap/2,H_)
            if a1>a0 and b1>b0:
                fx,fy=r.random()<.5,r.random()<.5;k=len(V);lift=r.uniform(0,.00025)
                for a,b in((a0,b0),(a1,b0),(a1,b1),(a0,b1)):
                    V.append(o+u*a+v*b+n*(.0012+lift));s_=(a-i*tw)/tw;t_=(b-j*th)/th;U.append((1-s_ if fx else s_,1-t_ if fy else t_))
                F.append((k,k+1,k+2,k+3))
            i+=1
        j+=1
    mesh(name,V,F,por,uv=U);mesh(name+'_grout',[o,o+u*W_,o+u*W_+v*H_,o+v*H_],[(0,1,2,3)],grout)
tiles('floor',(0,-11.1,0),(0,1,0),(-1,0,0),0,0) if 0 else None
tiles('floor',(8.2,-11.1,0),(0,1,0),(-1,0,0),11.1,8.2,seed=5)
pb('floor_slab',(0,0,-.1,8.2,11.1,-.004),grout)
# ===== الجدران: لون واحد للشقة كلها =====
for k in [(.2,10.88,0,5.4,11.1,T),(3.4,.2,0,3.6,3.99,T),(.2,3.8,0,2.4,3.99,T),(3.3,3.8,0,3.4,3.99,T),(2.4,3.8,D,3.3,3.99,T),(3.6,3.19,0,3.76,3.39,T),(4.55,3.19,0,5.14,3.39,T),(5.85,3.19,0,8,3.39,T),(3.76,3.19,D,4.55,3.39,T),(5.14,3.19,D,5.85,3.39,T),(7.99,.2,0,8.2,3.39,T),(7.19,3.39,0,7.4,8.6,T),(4.8,3.39,0,5,4.99,T),(5,4.8,0,7.19,4.99,T),(5.19,7.09,0,7.19,7.29,T),(5.19,7.29,0,5.4,11.1,T),(5.4,8.39,0,7.19,8.6,T),(2.1,3.99,0,2.3,5.4,T),(.2,5.39,0,3.40,5.59,T),(3.40,4.8,0,3.6,5.59,T)]:pb('wall',k,wall)
# الشبابيك
def window(ax,a,b,z0,z1):
    """ax='x': حائط غربي، ax='y': حائط شمالي"""
    f=(lambda s,d,z,S,E,Z:pb('win_frame',(d,s,z,E,S,Z),black,.003)) if ax=='x' else (lambda s,d,z,S,E,Z:pb('win_frame',(s,d,z,S,E,Z),black,.003))
    w=.045;m=(a+b)/2
    for s0,s1 in((a,a+w),(b-w,b))+(((m-.03,m+.03),) if b-a>1 else ()):f(s0,.05,z0,s1,.11,z1)
    f(a,.05,z0,b,.11,z0+w);f(a,.05,z1-w,b,.11,z1)
    c=[(a,z0),(b,z0),(b,z1),(a,z1)];mesh('win_glass',[(.08,-s_,z) if ax=='x' else (s_,-.08,z) for s_,z in c],[(0,1,2,3)],gl)
    if z0>.1:(pb('sill',(.1,a,z0-.025,.23,b,z0),slab,.003) if ax=='x' else 0)
    light('AREA',(-.03,-m,(z0+z1)/2) if ax=='x' else (m,.03,(z0+z1)/2),1,(1,1,1),(0,math.radians(-90),0) if ax=='x' else (math.radians(-90),0,0),shape='RECTANGLE',**(dict(size=z1-z0,size_y=b-a) if ax=='x' else dict(size=b-a,size_y=z1-z0))).data.cycles.is_portal=True
lw=[(6.35,7.55),(9.3,10.5)]
for k in [(0,1.0,0,.2,6.35,T),(0,7.55,0,.2,9.3,T),(0,10.5,0,.2,11.1,T),(1.0,0,0,4.8,.2,T),(6.8,0,0,8.2,.2,T),(0,0,2.9,.2,1.0,T),(.2,0,2.9,1.0,.2,T),(4.8,0,2.9,6.8,.2,T)]+[(0,a,0,.2,b,1.2) for a,b in lw]+[(0,a,2.4,.2,b,T) for a,b in lw]:pb('ext_wall',k,wall)
for a,b in lw:window('x',a,b,1.2,2.4)
window('y',4.8,6.8,.0,2.9);window('x',.08,1.0,.0,2.9);window('y',.08,1.0,.0,2.9)
# السقف: مستوي، والليد بروفايل عند الستائر فقط
pb('slab_top',(0,0,T,8.2,11.1,T+.1),ceil)
for k in [(.44,5.45,H,8.2,11.1,T),(2.2,3.9,H,8.2,5.45,T),(3.5,.44,H,8.2,3.9,T),(.44,.44,H,3.5,3.9,T),(.2,1.62,H,.44,3.9,T),(1.62,.2,H,3.5,.44,T)]:pb('ceiling',k,ceil)
for k in [(5.0,3.39,2.6,7.19,4.8,2.66),(.2,3.99,2.6,2.1,5.39,2.66),(5.4,7.29,2.6,7.19,8.39,2.66)]:pb('bath_ceiling',k,ceil)
for k in [(.42,5.62,2.98,.437,10.86,3.0),(3.62,.42,2.98,7.97,.437,3.0),(.42,.44,2.98,.437,1.68,3.0),(.44,.42,2.98,1.68,.437,3.0)]:pb('curtain_led',k,cove)
# ===== أبواب مخفية بلون الجوز =====
def door(ax,s0,s1,d0,d1,sides=(0,1),hs=1):
    g=.004;P_=lambda s,d,z,S,E,Z,m,b=0:pb('hidden_door',(s,d,z,S,E,Z) if ax=='y' else (d,s,z,E,S,Z),m,b)
    P_(s0,d0+.02,0,s1,d1-.02,D,dark)
    for i,(a,b,o_) in enumerate(((d0+.0005,d0+.021,-1),(d1-.021,d1-.0005,1))):
        if i in sides:
            P_(s0+g,a,.006,s1-g,b,D-g,wv,.0008);h=s0+.06 if hs>0 else s1-.06;f=d0 if o_<0 else d1
            P_(h-.011,f,1.0,h+.011,f+o_*.045,1.022,black,.003);P_(h-.011,f+o_*.035,1.0,h+hs*.12,f+o_*.05,1.022,black,.004)
door('y',3.76,4.55,3.19,3.39,hs=1);door('y',5.14,5.85,3.19,3.39);door('y',2.4,3.3,3.8,3.99)
def fakedoor(x,y0,y1,o_):
    pb('hidden_door_gap',(x,y0-.004,0,x+o_*.0008,y1+.004,D),dark);pb('hidden_door',(x,y0,.006,x+o_*.0025,y1,D-.004),wv);pb('handle',(x,y0+.05,1.0,x+o_*.045,y0+.072,1.022),black,.003);pb('handle',(x+o_*.035,y0+.05,1.0,x+o_*.05,y0+.18,1.022),black,.004)
fakedoor(5.19,7.55,8.31,-1);fakedoor(5.19,9.31,10.21,-1);fakedoor(2.3,4.3,5.0,1);fakedoor(5.4,7.55,8.31,1)
# ===== تراك لايت مغناطيسي موحد =====
def track(x0,y0,x1,y1,spots,lin_=(),e=None):
    e=e or float(arg.get('spot',55));dx,dy=x1-x0,y1-y0;ln=math.hypot(dx,dy);ux,uy=dx/ln,dy/ln
    B_=lambda n,a,b,w,z0,z1,m:pb(n,(x0+ux*a-w*abs(uy),y0+uy*a-w*abs(ux),z0,x0+ux*b+w*abs(uy),y0+uy*b+w*abs(ux),z1),m)
    B_('track_slot',0,ln,.016,H-.0012,H+.002,dark)
    for a,b in lin_:B_('track_linear',a*ln,b*ln,.013,H-.002,H-.0011,diff)
    for a in spots:
        a=min(max(a*ln,.08),ln-.08);x,y=x0+ux*a,y0+uy*a;B_('track_module',a-.06,a+.06,.0135,H-.002,H-.0011,black)
        for q in(-.03,.03):lathe([(.0095,H-.0028),(.0096,H-.0021)],x+ux*q,-(y+uy*q),emit('spot_face',(1,.85,.68),55),24)
        light('SPOT',(x,-y,H-.02),e,WARM,spot_size=math.radians(82),spot_blend=.85,shadow_soft_size=.02)
def downlight(x,y,z=2.6,e=48):
    lathe([(.045,z-.004),(.047,z-.001)],x,-y,black,40);lathe([(.034,z-.0052),(.0342,z-.0045)],x,-y,emit('spot_face',(1,.85,.68),40),32);light('SPOT',(x,-y,z-.02),e,WARM,spot_size=math.radians(115),spot_blend=.9,shadow_soft_size=.035)
# ===== مكيف سبليت =====
def ac(x,y,face,z=2.42):
    """face: '+y' يعني الحائط عند y والوحدة طالعة لأسفل المخطط"""
    w=.46;s=1 if face[0]=='+' else -1
    P_=(lambda a,d,z0,A,E,Z,m,b=0:pb('ac_unit',(x+a,y+s*d,z0,x+A,y+s*E,Z),m,b)) if face[1]=='y' else (lambda a,d,z0,A,E,Z,m,b=0:pb('ac_unit',(x+s*d,y+a,z0,x+s*E,y+A,Z),m,b))
    P_(-w,.0,z,w,.20,z+.30,plastic,.028);P_(-w+.03,.05,z-.002,w-.03,.17,z+.004,dark);P_(-w+.03,.12,z-.012,w-.03,.185,z-.004,plastic,.002);P_(-w+.001,.1995,z+.055,w-.001,.2008,z+.058,dark);P_(w-.17,.2,z+.10,w-.11,.2009,z+.125,emit('ac_led',(.75,.9,1),1.2))
# ===== ستائر بيج سادة (S-Fold) =====
def curtain(ax,s0,s1,d,seed=1,mat=None,zt=3.07):
    rnd=random.Random(seed);folds=max(3,round((s1-s0)/.085));ph=[rnd.uniform(0,6.28) for _ in range(8)];am=[rnd.uniform(.8,1.2) for _ in range(folds+2)];nu,nv=folds*20,56;v=[];f=[]
    for j in range(nv+1):
        k=j/nv;z=.008+k*(zt-.008)
        for i in range(nu+1):
            u=i/nu;a=u*folds*2*math.pi+.35*math.sin(u*6+ph[0]);w=am[int(u*folds)]*(1-(u*folds%1))+am[int(u*folds)+1]*(u*folds%1);low=(1-k)**1.5
            q=math.sin(a+low*.45*math.sin(u*8+ph[1]));o_=d+.036*w*(1+.22*low)*(q-.12*math.sin(3*a))+low*.012*math.sin(u*13+ph[2]+k*2)
            s_=s0+u*(s1-s0)+.012*math.sin(2*a+ph[5])+low*.014*math.sin(u*7+ph[3])
            v.append((s_,-o_,z) if ax=='y' else (o_,-s_,z))
    for j in range(nv):
        for i in range(nu):a=j*(nu+1)+i;f.append((a,a+1,a+nu+2,a+nu+1))
    mesh('curtain',v,f,mat or drape,True).modifiers.new('t','SOLIDIFY').thickness=.0012
sheer=bpy.data.materials.new('sheer');sheer.use_nodes=True;t=sheer.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');a=t.nodes.new('ShaderNodeBsdfTranslucent');a.inputs[0].default_value=(.88,.85,.79,1);b=t.nodes.new('ShaderNodeBsdfDiffuse');b.inputs[0].default_value=(.86,.83,.77,1);c=t.nodes.new('ShaderNodeBsdfTransparent');m1=t.nodes.new('ShaderNodeMixShader');m2=t.nodes.new('ShaderNodeMixShader');m2.inputs[0].default_value=.55
for p,q in((a.outputs[0],m1.inputs[1]),(b.outputs[0],m1.inputs[2]),(c.outputs[0],m2.inputs[1]),(m1.outputs[0],m2.inputs[2]),(m2.outputs[0],o.inputs[0])):t.links.new(p,q)
# ===== مساعدات =====
def pipe(pts,r_,mat,bez=False):
    c=bpy.data.curves.new('pipe','CURVE');c.dimensions='3D';c.bevel_depth=r_;c.bevel_resolution=5;c.use_fill_caps=True;c.resolution_u=10;sp=c.splines.new('NURBS' if bez else 'POLY');sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts):p.co=(q[0],-q[1],q[2],1)
    if bez:sp.use_endpoint_u=True;sp.order_u=3
    c.materials.append(mat);o=bpy.data.objects.new('pipe',c);C.objects.link(o);return o
def soft(k,r_,mat=None):
    o=pb('upholstery',k,mat or fab);q=o.modifiers.new('b','BEVEL');q.width=r_;q.segments=6;o.data.shade_smooth();return o
def rugf(cx,cy,w,h,mat,L_=.011):
    n=60;v=[(cx+(i/n-.5)*w,-(cy+(j/n-.5)*h),.011) for j in range(n+1) for i in range(n+1)];f=[(j*(n+1)+i+n+1,j*(n+1)+i+n+2,j*(n+1)+i+1,j*(n+1)+i) for j in range(n) for i in range(n)]
    o=mesh('rug',v,f,mat,True);o.modifiers.new('hair','PARTICLE_SYSTEM');p=o.particle_systems[0].settings;p.type='HAIR';p.count=int(float(arg.get('hair',7000))*w*h);p.hair_length=L_;p.hair_step=3;p.child_type='INTERPOLATED';p.rendered_child_count=9;p.child_length=1;p.roughness_1=.005;p.roughness_2=.01;p.root_radius=.7;p.tip_radius=.25;p.radius_scale=.0011;p.brownian_factor=.007
rugm=pbr('rug_wool','curly_teddy_natural',.6,tint=(.60,.55,.46,.8),rough=(.85,1),bump=.004)
def plant(x,y,sc=.85,rot=200,pot=1.45,which='_d'):
    lathe([(.13,0),(.15,.02),(.185,.30),(.19,.36),(.18,.365),(.165,.34),(.16,.33)],x,-y,flat('pot',(.07,.062,.055),.7),64);lathe([(.001,.325),(.165,.326)],x,-y,flat('soil',(.03,.02,.013),1),32)
    load(PH('pachira_aquatica_01'),(x,-y,.31),rot,sc,only=lambda o:which in o.name[-7:])
def P3(n,x,y,z,rot=0,sc=1):return load(PH(n),(x,-y,z),rot,sc)
def lamp(x,y,z,h=.36,e=3.2):
    lathe([(.055,z),(.057,z+.01),(.012,z+.018),(.010,z+h*.62)],x,-y,black,48);k=64;mesh('shade',[(x+q*math.cos(i/k*6.28319),-y+q*math.sin(i/k*6.28319),zz) for q,zz in((.085,z+h*.55),(.07,z+h)) for i in range(k)],[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],lin,True);light('POINT',(x,-y,z+h*.77),e,(1,.66,.40),shadow_soft_size=.025)
colliders=[];duv=[]
def collide(o):
    q=o.modifiers.new('col','COLLISION');o.collision.thickness_outer=.012;o.collision.cloth_friction=30;colliders.append(o)
# ===== السرير: لحاف بمحاكاة قماش، وليد مخفي خلف الظهر =====
_cu={}
def pillow(name,x,y,z,wd,h,mat,rot=-90,dp=.24,flip=1,tilt=0):
    if name not in _cu:
        with bpy.data.libraries.load(BK('living_sofa_beige_velvet')) as (A,B):B.objects=[q for q in A.objects if q==name]
        o=B.objects[0];M_=o.matrix_basis.to_3x3().to_4x4();me=o.data.copy();me.transform(M_);P=[v.co for v in me.vertices];a=Vector(map(min,zip(*P)));b=Vector(map(max,zip(*P)))
        for v in me.vertices:v.co-=Vector(((a.x+b.x)/2,(a.y+b.y)/2,a.z))
        _cu[name]=(me,b-a)
    me,d=_cu[name];me=me.copy();me.materials.clear();me.materials.append(mat);o=bpy.data.objects.new('pillow',me);C.objects.link(o);o.location=(x,-y,z);o.rotation_euler=(math.radians(tilt),0,math.radians(rot));o.scale=(flip*wd/d.x,dp/d.y,h/d.z);return o
def bed(hx,cy,w,l=2.02,wide=2.5):
    y0,y1=cy-w/2,cy+w/2
    # ظهر السرير: ألواح منجدة مفصولة عن الحائط
    n=4;W0=cy-wide/2
    pb('headboard_back',(hx-.075,W0+.04,.16,hx-.06,W0+wide-.04,1.13),dark)
    for i in range(n):soft((hx-.14,W0+wide/n*i+.002,.12,hx-.075,W0+wide/n*(i+1)-.002,1.17),.022,sand)
    pb('bed_led',(hx-.058,W0+.08,1.09,hx-.050,W0+wide-.08,1.105),bedled);pb('bed_led',(hx-.058,W0+.075,.2,hx-.050,W0+.09,1.09),bedled);pb('bed_led',(hx-.058,W0+wide-.09,.2,hx-.050,W0+wide-.075,1.09),bedled)
    X1=hx-.145;X0=X1-l;soft((X0-.02,y0-.03,.10,X1,y1+.03,.31),.02,sand);mt=soft((X0,y0,.31,X1,y1,.55),.05,sheet)
    for x in(X0+.12,X1-.15):
        for y in(y0+.12,y1-.12):pb('bed_leg',(x-.025,y-.025,0,x+.025,y+.025,.11),black)
    cx_=soft((X0-.0,y0-.0,.05,X1,y1+.0,.555),.05,sheet);cx_.hide_render=True;collide(cx_)
    a0,a1=X0-.30,X1-.50;b0,b1=y0-.34,y1+.34;s_=.026;nx,ny=int((a1-a0)/s_),int((b1-b0)/s_);rr=random.Random(3)
    v=[(a0+(a1-a0)*i/nx,-(b0+(b1-b0)*j/ny),.60+rr.gauss(0,.004)+.012*math.sin(i*.21+j*.09)*math.sin(j*.17)) for j in range(ny+1) for i in range(nx+1)];f=[(j*(nx+1)+i+nx+1,j*(nx+1)+i+nx+2,j*(nx+1)+i+1,j*(nx+1)+i) for j in range(ny) for i in range(nx)]
    o=mesh('duvet',v,f,sheet,True);q=o.modifiers.new('cloth','CLOTH').settings;q.quality=7;q.mass=.35;q.tension_stiffness=q.compression_stiffness=16;q.shear_stiffness=6;q.bending_stiffness=.9;q.air_damping=2.5;q.shrink_min=-.05;m=o.modifiers['cloth'];m.collision_settings.distance_min=.012;m.collision_settings.use_self_collision=False;m.point_cache.frame_end=60;duv.append((o,X0,X1))
    if LIB:
        for sy in(-1,1):pillow('cushion.013',X1-.13,cy+sy*w*.245,.548,min(.72,w*.47),.47,poplin,-90+sy*2,.25,sy);pillow('cushion.013',X1-.31,cy+sy*w*.225,.55,min(.60,w*.42),.42,taupe,-90-sy*5,.23,-sy)
        pillow('cushion.011',X1-.50,cy+.05,.555,.56,.29,olivev,-86,.22)
    for sy,mt_,dx,h,wd in() if LIB else ((-1,sheet,.13,.46,.68),(1,sheet,.13,.46,.68),(-1,taupe,.29,.42,.58),(1,taupe,.29,.42,.58)):
        cushion((X1-dx,-(cy+sy*w*.245),.55+h*.49),(.15,wd,h),(0,math.radians(17+dx*22),random.uniform(-.05,.05)),press=.9,mat=mt_,shrink=-.05)
    if not LIB:cushion((X1-.44,-cy,.55+.155),(.12,.50,.30),(0,math.radians(30),.04),press=.9,mat=olive,shrink=-.05)
def bake():
    if not(cush or duv):return
    for f in range(1,56):s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    for o in cush+[d[0] for d in duv]:
        m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=m;m.shade_smooth();print('SIM',o.name,[round(x,2) for x in o.dimensions])
        q=o.modifiers.new('s','SUBSURF');q.levels=0;q.render_levels=1
    for o,X0,X1 in duv:
        # كسرات القماش: ثنيات حادة متعرجة بمقاسات مختلفة فوق نتيجة محاكاة القماش
        from mathutils import noise as N
        o.modifiers.clear();o.modifiers.new('s','SUBSURF').levels=2;m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=m
        def rg(p):return (1-min(1,abs(N.noise(p))*2.6))**2
        nr=[v.normal.copy() for v in m.vertices];kk=float(arg.get('wrk',1))
        for v,q in zip(m.vertices,nr):
            c_=v.co;wp=Vector((N.noise(c_*1.7),N.noise(c_*1.7+Vector((9,3,1))),0));u=Vector((c_.x*1.5+c_.y*.7,c_.y*3.1-c_.x*1.2,c_.z*1.6))+wp*1.3
            v.co=c_+q*kk*(.35+.65*min(1,max(0,q.z*1.6)))*(.017*rg(u)*(.35+.65*max(0,N.noise(c_*1.3+Vector((4,4,0)))+.4))+.0045*rg(u*2.7+wp)+.004*N.noise(c_*6))
        m.shade_smooth()
        # شال زيتي مطوي على طرف السرير يتبع نفس تموجات اللحاف
        me=o.data;fs=[p for p in me.polygons if X0+.12<p.center.x+.03*math.sin(p.center.y*2.3)<X0+.62];vs=sorted({i for p in fs for i in p.vertices});ix={k:i for i,k in enumerate(vs)}
        th=mesh('throw',[me.vertices[k].co+me.vertices[k].normal*(.030+.006*N.noise(me.vertices[k].co*7)) for k in vs],[[ix[k] for k in p.vertices] for p in fs],olive,True);q=th.modifiers.new('t','SOLIDIFY');q.thickness=.008;q.offset=1;th.modifiers.new('s','SUBSURF').render_levels=1
        q=o.modifiers.new('t','SOLIDIFY');q.thickness=.022;q.offset=1
    for o in colliders:bpy.data.objects.remove(o)
# ===== دريسنج بإضاءة داخلية =====
gsm=bpy.data.materials.new('smoked_glass');gsm.use_nodes=True;t=gsm.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeMixShader');tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.74,.68,.61,1);gs=t.nodes.new('ShaderNodeBsdfGlossy');gs.inputs['Roughness'].default_value=.01;fr=t.nodes.new('ShaderNodeFresnel')
for a,b in((fr.outputs[0],mx.inputs[0]),(tr.outputs[0],mx.inputs[1]),(gs.outputs[0],mx.inputs[2]),(mx.outputs[0],o.inputs[0])):t.links.new(a,b)
def dressing(M,W_,seed=1,Z=2.7,dp=.58):
    r_=random.Random(seed);B_=lambda n,a,d,z,A,E,ZZ,m,b=0:(lambda p,q:pb(n,(p[0],p[1],z,q[0],q[1],ZZ),m,b))(M(a,d),M(A,E))
    pals=[fab,sand,olive,taupe,char,sheet,rust,sand,sheet]
    B_('dress_back',0,0,.08,W_,.012,Z,walnut);B_('dress_plinth',0,.03,0,W_,dp-.04,.08,black);B_('dress_top',0,0,Z,W_,dp,H,wall);n=max(2,round(W_/.65));bw=W_/n
    for i in range(n+1):a=min(max(i*bw-.009,0),W_-.018);B_('dress_side',a,0,.08,a+.018,dp-.03,Z,walnut)
    B_('dress_floor',0,0,.08,W_,dp-.03,.10,walnut);B_('dress_roof',0,0,Z-.02,W_,dp-.03,Z,walnut)
    for i in range(n):
        a=i*bw+.012;A=(i+1)*bw-.012
        for q in(a,A-.008):B_('dress_led',q,dp-.055,.12,q+.008,dp-.045,Z-.03,dressled)
        def shelf(z):B_('dress_shelf',a,.012,z,A,dp-.06,z+.018,walnut,.001);B_('dress_led',a+.02,.03,z-.004,A-.02,.038,z,dressled)
        def fold(z,k):
            for c in range(2):
                p=a+.05+c*(A-a-.06)/2;zz=z
                for _ in range(k):
                    h=r_.uniform(.028,.04);o=B_('folded',p+r_.uniform(0,.008),.12+r_.uniform(0,.01),zz,p+.235,.42,zz+h,r_.choice(pals));q=o.modifiers.new('b','BEVEL');q.width=.013;q.segments=4;o.data.shade_smooth();zz+=h+.0005
        if i%2==0:
            shelf(2.18);rod=2.06;p,q=M(a,.29),M(A,.29);pipe([(*p,rod),(*q,rod)],.011,black);u=a+.05
            while u<A-.05:
                garment(M,u,.29,rod-.03,r_.uniform(.80,1.12),r_.choice(pals),r_);u+=r_.uniform(.045,.062)
            for k in range(2):B_('drawer',a,.05,.10+k*.24,A,dp-.05,.10+k*.24+.232,walnut,.002);
            c=(a+A)/2;p=M(c,.27);lathe([(.13,2.20),(.135,2.21),(.135,2.37),(.13,2.38)],p[0],-p[1],sand,48)
        else:
            for z,k in((.46,3),(.82,4),(1.18,3),(1.54,4),(1.90,2)):shelf(z);fold(z+.018,k)
            fold(.10,4);p=M((a+A)/2,.28);shelf(2.24);P3('wicker_basket_01',p[0],p[1],2.258,0,.62) if 0 else None
    # أبواب زجاج مدخن بإطار أسود نحيف
    for i in range(n):
        a=i*bw+.002;A=(i+1)*bw-.002;d0,d1=dp-.022,dp
        for k in((a,.09,a+.018,Z),(A-.018,.09,A,Z),(a,.09,A,.108),(a,Z-.018,A,Z)):B_('dress_door',k[0],d0,k[1],k[2],d1,k[3],black,.002)
        p,q=M(a,dp-.011),M(A,dp-.011);mesh('dress_glass',[(p[0],-p[1],.1),(q[0],-q[1],.1),(q[0],-q[1],Z-.01),(p[0],-p[1],Z-.01)],[(0,1,2,3)],gsm)
def garment(M,u,d,z,h,mat,r_):
    n,k=26,36;v=[];p1,p2,p3=[r_.uniform(0,6.28) for _ in range(3)];w1=r_.uniform(.20,.235)
    for j in range(n+1):
        t_=j/n;y=t_*h;w=.045+(w1-.045)*min(1,(y/.11))**.75 if y<.11 else w1*(1+.05*(t_)-.10*math.sin(t_*3)*.5);th=.012+.012*min(1,y/.2)
        for i in range(k):
            a=i/k*2*math.pi;c,q=math.cos(a),math.sin(a);rp=1+t_*.55*math.sin(5*c+p1+t_*2)+.3*t_*math.sin(9*c+p2)
            m=M(u+th*q*rp+.006*t_*math.sin(4*c+p3),d+w*c);v.append((m[0],-m[1],z-y-.02*(1-abs(c))*0))
    f=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(n) for i in range(k)]+[tuple(range(k))]
    mesh('garment',v,f,mat,True);p=M(u,d);pipe([(*p,z-.005),(*p,z+.035)],.002,steel)
# ===== الصالة والسفرة =====
def living():
    tiles('tv_panel',(1.42,-10.878,0),(1,0,0),(0,0,1),2.4,2.9,seed=9) # نفس البورسلين خلف التلفزيون فقط
    pb('tv',(1.82,10.80,1.08,3.42,10.84,1.99),black,.004);pb('tv_screen',(1.828,10.797,1.088,3.412,10.801,1.982),blackglass)
    for i in range(4):a=.95+i*.8375;pb('tv_unit_front',(a+.0015,10.42,.30,a+.836,10.44,.62),walnut,.0015)
    pb('tv_unit',(.95,10.44,.285,4.3,10.87,.635),walnut,.002)
    if LIB:
        for o in load(BK('living_sofa_beige_velvet'),(2.72,-8.72,0),0,1,drop=lambda o:re.match('cushion.0(09|11|12)|throw.003',o.name)):
            m_={'cushion.013':olivev,'cushion.010':rust}.get(o.name[:11])
            if m_:o.data.materials.clear();o.data.materials.append(m_)
    for o in () if LIB else load(HERE+'sofa/GlamVelvetSofa.gltf',(2.75,-8.78,0),0,1.12):
        for sl in o.material_slots:
            if not re.search('leg|foot|feet',sl.material.name.lower()):velvet('',(.50,.37,.235),sl.material)
    for o in () if LIB else load(PH('throw_pillows_01'),(3.25,-8.62,.47),-6,.72):o.data.materials.clear();o.data.materials.append(rust)
    rugf(2.7,9.55,3.2,1.75,rugm)
    tx,ty=2.62,-9.80;lathe([(.23,.012),(.24,.03),(.24,.30),(.23,.31)],tx,ty,walnut);lathe([(.42,.31),(.445,.315),(.45,.33),(.45,.355),(.445,.365),(.43,.37)],tx,ty,slab)
    P3('wooden_bowl_01',2.44,9.86,.37,30,.75);dk(P3('ceramic_vase_01',2.78,9.72,.37,0,.6))
    dk(P3('ceramic_vase_02',1.22,10.64,.635,0,.85),(.42,.36,.28),name='clay_sand');P3('carved_wooden_plate',3.62,10.64,.635,0,1.1);P3('potted_plant_04',3.98,10.64,.635,0,.9)
    if LIB:load(BK('lounge_chair_william'),(.92,-9.55,0),float(arg.get('wr',22)),1)
    else:armchair(.90,9.55,112)
    plant(.62,10.42,.80);plant(4.82,10.52,.62,80,which='_c')
    for a,b,q in((5.98,6.42,1),(7.47,7.92,2),(8.94,9.39,3),(10.40,10.80,4)):curtain('x',a,b,.315,q)
    lx,ly=.62,-8.72;lathe([(.14,0),(.14,.018),(.01,.024),(.009,1.52)],lx,ly,black);k=72
    mesh('shade',[(lx+q*math.cos(i/k*6.28319),ly+q*math.sin(i/k*6.28319),z) for q,z in((.18,1.33),(.15,1.63)) for i in range(k)],[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],lin,True);light('POINT',(lx,ly,1.47),8,(1,.64,.38),shadow_soft_size=.04)
    lathe([(.47,.722),(.50,.732),(.505,.745),(.50,.758),(.49,.762)],2.55,-6.85,walnut);lathe([(.24,0),(.24,.016),(.06,.05),(.04,.1),(.04,.68),(.12,.722)],2.55,-6.85,black)
    dk(P3('ceramic_vase_03',2.55,6.85,.762,20,.8),(.42,.36,.28),name='clay_sand')
    for dx,dy,r_ in((0,.62,0),(.64,0,90),(-.64,0,270),(0,-.62,180)) if LIB else ():
        for o in load(BK('dining_chair_upholstered'),(2.55+dx,-6.85-dy,0),r_+float(arg.get('cr',180)),1):
            for sl in o.material_slots:
                m=sl.material
                if 'Cushion' in m.name or m.name.startswith('Leg'):
                    for q in m.node_tree.nodes:
                        if q.type=='BSDF_PRINCIPLED':
                            for l in list(q.inputs['Base Color'].links):m.node_tree.links.remove(l)
                            q.inputs['Base Color'].default_value=(.115,.115,.05,1) if 'Cushion' in m.name else (.02,.018,.016,1)
    for dx,dy,r_ in((0,.66,180),(.68,0,90),(-.68,0,270),(0,-.66,0)) if not LIB else ():
        for o in load(K+'SheenChair/glTF/SheenChair.gltf',(2.55+dx,-6.85+dy,0),r_,1):
            for sl in o.material_slots:
                m=sl.material
                if 'fabric' in m.name.lower() and not m.get('ol'):
                    m['ol']=1;t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
                    for l in list(b.inputs['Base Color'].links):t.links.remove(l)
                    b.inputs['Base Color'].default_value=(.10,.095,.035,1);b.inputs['Sheen Weight'].default_value=.25;b.inputs['Sheen Tint'].default_value=(.45,.45,.25,1)
    picture('art1.png',(2.12,5.59,1.0),(3.0,5.59,2.13),'y');picture('art2.png',(5.19,8.50,1.05),(5.19,9.14,1.87),'x')
    ac(1.15,5.59,'+y');track(1.75,6.0,1.75,10.3,(.08,.30,.70,.92),((.42,.58),));track(3.65,6.0,3.65,10.3,(.08,.30,.70,.92),((.42,.58),));track(4.2,3.65,4.2,5.3,(.2,.8))
def armchair(x,y,ro):
    for o in load(PH('modern_arm_chair_01'),(x,-y,.0),ro,.88):
        for sl in o.material_slots:
            m=sl.material
            if 'pillow' in m.name.lower():
                t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');l=b.inputs['Base Color'].links
                if l:src=l[0].from_socket;x_=t.nodes.new('ShaderNodeMix');x_.data_type='RGBA';x_.blend_type='ADD';x_.inputs[0].default_value=1;t.links.new(src,x_.inputs[6]);x_.inputs[7].default_value=(.22,.075,.022,1);t.links.new(x_.outputs[2],b.inputs['Base Color'])
# ===== المطبخ: الفرن في ظهر حمام الضيوف، والحوض والغسالة مكان الفرن القديم =====
def ring(x,y,z,prof,ax,mat):
    o=lathe(prof,0,0,mat,72);o.rotation_euler=(0,math.radians(-90),0) if ax=='-x' else (math.radians(90),0,0);o.location=(x,-y,z)
    if ax=='-y':o.rotation_euler=(math.radians(-90),0,0)
    return o
def kitchen():
    fx=6.56
    # تلاجة ستيل
    pb('fridge',(fx,5.0,.03,7.19,5.60,1.93),dark);pb('fridge_door',(fx-.03,5.003,.05,fx+.02,5.597,.70),steel,.004);pb('fridge_door',(fx-.03,5.003,.706,fx+.02,5.597,1.925),steel,.004)
    for z0,z1 in((.38,.66),(.76,1.2)):pb('fridge_handle',(fx-.075,5.53,z0,fx-.058,5.547,z1),black,.004);[pb('fridge_handle',(fx-.06,5.533,z,fx-.028,5.544,z+.012),black) for z in(z0+.03,z1-.04)]
    pb('cab_over_fridge',(fx-.02,5.003,1.935,7.19,5.597,H-.002),cab,.002)
    # غسالة أمامية
    wx=6.60;pb('washer',(wx,5.615,.015,7.18,6.205,.862),plastic,.01);pb('washer_panel',(wx-.002,5.63,.745,wx+.01,6.19,.848),flat('washer_panel',(.62,.62,.60),.3),.002)
    ring(wx,5.91,.42,[(.205,-.004),(.208,.012),(.19,.028),(.165,.026),(.155,.012),(.150,.004)],'-x',steel);ring(wx,5.91,.42,[(.152,.0),(.150,.012),(.10,.03),(.001,.036)],'-x',blackglass);ring(wx,5.80,.797,[(.026,0),(.026,.018),(.022,.022),(.001,.0222)],'-x',steel)
    pb('washer_screen',(wx-.003,5.93,.772,wx,6.12,.822),blackglass)
    # خزائن سفلية
    pb('kick',(6.66,5.6,0,7.19,7.09,.09),black);pb('kick',(5.42,6.62,0,6.7,7.09,.09),black)
    pb('base',(6.605,6.215,.09,7.19,7.09,.87),cab,.002);pb('base',(5.36,6.56,.09,6.605,7.09,.87),cab,.002)
    pb('cab_front',(6.588,6.217,.095,6.606,6.538,.862),cab,.002);pb('cab_front',(5.362,6.54,.095,5.592,6.561,.862),cab,.002);pb('cab_front',(6.212,6.54,.095,6.585,6.561,.862),cab,.002)
    # الفرن
    pb('oven',(5.597,6.538,.245,6.207,6.6,.862),black,.003);pb('oven_glass',(5.603,6.533,.25,6.201,6.54,.735),blackglass,.002);pb('oven_panel',(5.603,6.533,.742,6.201,6.54,.857),steel,.002);pb('oven_clock',(5.83,6.531,.775,5.975,6.534,.825),blackglass)
    for x in(5.70,6.10):ring(x,6.533,.80,[(.022,0),(.022,.02),(.018,.024),(.001,.0242)],'-y',black)
    pipe([(5.66,6.49,.69),(6.144,6.49,.69)],.008,steel);[pipe([(x,6.49,.69),(x,6.535,.69)],.005,steel) for x in(5.70,6.10)]
    pb('oven_drawer',(5.597,6.54,.095,6.207,6.56,.24),cab,.002)
    # سطح بورسلين مع فتحة حوض حقيقية
    z0,z1=.87,.892;sx0,sx1,sy0,sy1=6.70,7.07,6.24,6.70
    for k in((6.575,5.603,sx0,7.09),(sx1,5.603,7.19,7.09),(sx0,5.603,sx1,sy0),(sx0,sy1,sx1,7.09),(5.34,6.525,6.575,7.09)):pb('counter',(k[0],k[1],z0,k[2],k[3],z1),slab)
    pb('counter_side',(5.34,6.525,0,5.358,7.09,z0),slab)
    for k in((sx0,sy0,.70,sx1,sy0+.004,z1-.003),(sx0,sy1-.004,.70,sx1,sy1,z1-.003),(sx0,sy0,.70,sx0+.004,sy1,z1-.003),(sx1-.004,sy0,.70,sx1,sy1,z1-.003),(sx0,sy0,.696,sx1,sy1,.70)):pb('sink',k,steel)
    lathe([(.04,.7005),(.042,.7025),(.001,.7027)],(sx0+sx1)/2,-(sy0+sy1)/2,black,32);pipe([(7.12,6.47,.89),(7.12,6.47,1.17),(7.12,6.47,1.24),(7.05,6.47,1.27),(6.93,6.47,1.26),(6.92,6.47,1.17)],.011,black,True);lathe([(.024,.892),(.024,.93),(.02,.935)],7.12,-6.47,black,32)
    pb('hob',(5.61,6.58,z1,6.195,7.03,z1+.005),blackglass,.002)
    for x,y,q in((5.76,6.70,.075),(6.05,6.70,.09),(5.76,6.92,.09),(6.05,6.92,.075)):lathe([(q,z1+.0052),(q+.0015,z1+.0053)],x,-y,flat('hob_ring',(.25,.25,.25),.4),64)
    pb('splash',(5.36,7.082,z1,7.19,7.09,1.52),slab);pb('splash',(7.182,5.60,z1,7.19,7.09,1.52),slab)
    # خزائن علوية حتى السقف وشفاط مدمج
    for i,(a,b) in enumerate(((5.36,5.60),(5.60,6.21),(6.21,6.84))):pb('upper',(a+.0015,6.74,1.62 if i==1 else 1.52,b-.0015,7.08,H-.002),cab,.002)
    for a,b in((5.60,6.17),(6.17,6.738)):pb('upper',(6.84,a+.0015,1.52,7.18,b-.0015,H-.002),cab,.002)
    pb('hood',(5.605,6.70,1.555,6.205,7.08,1.618),black,.003);pb('hood_filter',(5.66,6.76,1.553,6.15,7.02,1.556),steel)
    P3('wooden_cutting_board',5.47,7.0,z1,0,.8) if 0 else None;P3('potted_plant_04',6.45,6.93,z1,0,.8);dk(P3('ceramic_vase_04',6.98,6.93,z1,0,.75),(.42,.36,.28),name='clay_sand');P3('wooden_bowl_02',6.95,5.80,z1,0,1.3)
    track(5.62,5.75,6.5,5.75,(.12,.88),((.3,.7),))
# ===== غرفة النوم الرئيسية =====
def bed1():
    bed(7.985,1.64,1.80,wide=2.72);bake()
    dressing(lambda a,d:(3.605+d,.46+a),1.98,2)
    for y in(.32,2.62):pb('nightstand',(7.50,y,.30,7.87,y+.40,.50),walnut,.003);pb('nightstand_gap',(7.4985,y+.004,.398,7.501,y+.396,.401),dark)
    lamp(7.68,.50,.50);lamp(7.68,2.84,.50);dk(P3('ceramic_vase_01',7.60,2.70,.50,0,.45),(.42,.36,.28),name='clay_sand')
    if not LIB:soft((5.22,1.08,.12,5.60,2.20,.44),.085,taupe);LIB or [pb('bench_leg',(x,y,0,x+.025,y+.025,.14),black) for x in(5.24,5.53) for y in(1.06,2.2)]
    rugf(6.2,1.64,2.7,2.5,rugm);curtain('y',4.28,4.92,.315,5);curtain('y',6.70,7.30,.315,6);curtain('y',4.85,5.75,.245,7,sheer)
    plant(4.62,.72,.72,30,which='_c') if VIEW!='d' else plant(4.62,.72,.72,30,which='_c')
    picture('art1.png',(6.55,3.185,1.05),(7.2,3.185,1.88),'yy') if 0 else None
    ac(7.2,3.19,'-y',2.18);track(4.75,2.35,7.55,2.35,(.06,.34,.66,.94),((.44,.56),),30);track(4.75,.95,7.55,.95,(.06,.34,.66,.94),((.44,.56),),30)
# ===== غرفة النوم الثانية (مكان المجلس) =====
def bed2():
    bed(3.385,1.62,1.40,wide=2.2);bake()
    dressing(lambda a,d:(.215+a,3.795-d),1.95,5)
    for y in(.50,2.40):pb('nightstand',(2.94,y,.30,3.27,y+.36,.48),walnut,.003);pb('nightstand_gap',(2.9385,y+.004,.388,2.941,y+.356,.391),dark)
    lamp(3.10,.68,.48);lamp(3.10,2.58,.48)
    rugf(1.75,1.62,2.3,2.1,rugm);curtain('y',.95,1.55,.315,8);curtain('x',.95,1.55,.315,9)
    plant(.72,.74,.72,120);lathe([(.20,.02),(.225,.05),(.23,.2),(.225,.36),(.20,.395),(.10,.402),(.001,.403)],.78,-2.05,fab,64)
    picture('art2.png',(1.95,.2,1.05),(2.62,.2,1.91),'y');ac(2.28,.2,'+y',2.45);track(1.0,1.62,3.1,1.62,(.05,.35,.65,.95),((.44,.56),),26)
# ===== الحمامات: نفس البورسلين أرضيات وحوائط =====
def loft(secs,mat):
    k=len(secs[0]);v=[p for q in secs for p in q];f=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(secs)-1) for i in range(k)]+[tuple(range(k))[::-1],tuple(range((len(secs)-1)*k,len(secs)*k))];o=mesh('ceramic',v,f,mat);o.data.shade_smooth();o.data.set_sharp_from_angle(angle=.8);return o
def drain(x,y,q=.06):
    pb('drain',(x-q,y-q,.0012,x+q,y+q,.0045),steel,.001);[pb('drain_slot',(x-q+.012,y-q+.012+i*.0155,.0044,x+q-.012,y-q+.019+i*.0155,.0049),dark) for i in range(int((2*q-.024)/.0155)+1)]
def bathroom(xs,d,W_,y0,yw,shower=True,seed=3):
    X=lambda a:xs+d*a;xa,xb=min(xs,X(W_)),max(xs,X(W_));Zc=2.6
    B_=lambda n,a,y,z,A,Y,Z,m,b=0:pb(n,(X(a),y,z,X(A),Y,Z),m,b)
    for n_,o_,u_,w_ in(('S',(xa,-yw+.002,0),(1,0,0),W_),('N',(xb,-y0-.002,0),(-1,0,0),W_),('W',(xa+.002,-y0,0),(0,-1,0),yw-y0),('E',(xb-.002,-yw,0),(0,1,0),yw-y0)):
        # فتحات الأبواب تُترك
        if n_=='N' and shower and d==1:
            tiles('bathwall',(xb,-y0-.002,0),(-1,0,0),(0,0,1),xb-5.85,Zc,seed=seed);tiles('bathwall',(5.14,-y0-.002,0),(-1,0,0),(0,0,1),5.14-xa,Zc,seed=seed);tiles('bathwall',(5.85,-y0-.002,D),(-1,0,0),(0,0,1),.71,Zc-D,seed=seed)
        elif n_=='W' and not shower:tiles('bathwall',(xa+.002,-y0,0),(0,-1,0),(0,0,1),7.55-y0,Zc,seed=seed);tiles('bathwall',(xa+.002,-8.31,0),(0,-1,0),(0,0,1),yw-8.31,Zc,seed=seed);tiles('bathwall',(xa+.002,-7.55,D),(0,-1,0),(0,0,1),.76,Zc-D,seed=seed)
        else:tiles('bathwall',o_,u_,(0,0,1),w_,Zc,seed=seed+ord(n_))
    # المغسلة
    B_('vanity',.05,yw-.44,.52,.67,yw-.004,.80,walnut,.003);B_('vanity_gap',.052,yw-.4412,.659,.668,yw-.439,.662,dark);B_('vanity_top',.04,yw-.45,.80,.68,yw-.004,.82,slab,.002)
    cx,cy=X(.36),-(yw-.235);lathe([(.13,.82),(.15,.825),(.185,.90),(.19,.935),(.187,.94),(.181,.936),(.165,.89),(.12,.85),(.02,.842),(.001,.842)],cx,cy,white);lathe([(.02,.8425),(.021,.846),(.001,.8462)],cx,cy,black,32)
    pipe([(X(.36),yw-.005,1.06),(X(.36),yw-.15,1.06),(X(.36),yw-.17,1.06),(X(.36),yw-.17,1.02)],.010,black);ring(X(.47),yw-.004,1.06,[(.022,0),(.022,.035),(.018,.04),(.001,.0402)],'-y',black)
    o=ring(X(.36),yw-.004,1.55,[(.30,0),(.30,.018),(.295,.02),(.292,.018)],'-y',black);ring(X(.36),yw-.004,1.55,[(.2915,.0),(.2915,.0188),(.001,.0189)],'-y',flat('mirror',(.92,.92,.92),.0,1))
    B_('soap_tray',.55,yw-.16,.82,.66,yw-.05,.826,walnut,.001);lathe([(.028,.826),(.03,.83),(.03,.93),(.012,.945),(.010,.965)],X(.605),-(yw-.105),flat('amber',(.10,.05,.02),.15),40);pipe([(X(.605),yw-.105,.965),(X(.605),yw-.105,.985),(X(.605),yw-.145,.985)],.004,black)
    o=B_('towel',.10,yw-.452,.53,.30,yw-.442,.78,terry) if 0 else None
    # الكرسي المعلق
    tc=.97 if shower else 1.16;L_=.53
    def sec(z,sw,sl,ofs=0):
        r=[];n=72
        for i in range(n):
            a=i/n*2*math.pi;c,q=math.cos(a),math.sin(a);e=2.6;px=.18*sw*math.copysign(abs(c)**(2/e),c);py=q
            py=(math.copysign(abs(q)**(2/(2.0 if q>0 else 5)),q));yy=(.27+py*(.26 if q>0 else .265))*sl
            r.append((X(tc)+px,-(yw-.004)+yy,z))
        return r
    loft([sec(.10,.55,.62),sec(.13,.68,.72),sec(.22,.86,.88),sec(.33,.97,.98),sec(.385,1,1),sec(.395,.99,.995)],white);loft([sec(.398,1.0,1.0),sec(.401,1.02,1.01),sec(.412,1.02,1.01),sec(.416,1.0,1.0)],white);loft([sec(.418,1.0,1.0),sec(.420,1.02,1.01),sec(.434,1.02,1.01),sec(.440,.98,.99)],white)
    B_('flush',tc-.12,yw-.012,.98,tc+.12,yw-.003,1.13,black,.003);B_('flush_btn',tc-.105,yw-.014,.995,tc-.005,yw-.011,1.115,black,.002);B_('flush_btn',tc+.005,yw-.014,.995,tc+.105,yw-.011,1.115,black,.002)
    sx=X(tc+.25 if not shower else tc-.245);pipe([(sx,yw-.005,.62),(sx,yw-.045,.62),(sx,yw-.05,.50),(sx,yw-.06,.30),(sx+.03,yw-.05,.25),(sx+.05,yw-.03,.35),(sx+.05,yw-.005,.42)],.0055,black,True);pipe([(sx,yw-.045,.56),(sx,yw-.045,.70)],.011,black)
    drain(X(tc),y0+.42 if shower else y0+.38)
    if shower:
        g=1.24;mesh('shower_glass',[(X(g),-(yw-.98),.012),(X(g),-(yw-.003),.012),(X(g),-(yw-.003),2.10),(X(g),-(yw-.98),2.10)],[(0,1,2,3)],glb);B_('shower_glass_edge',g-.004,yw-.982,.012,g+.004,yw-.979,2.10,flat('glass_edge',(.35,.50,.45),.1));B_('shower_channel',g-.008,yw-.98,.0,g+.008,yw-.003,.014,black);B_('shower_channel',g-.008,yw-.012,.01,g+.008,yw-.003,2.10,black)
        pipe([(X(g),yw-.93,2.09),(X(g),y0+.004,2.09)],.007,black) if 0 else None
        mx_=(g+W_)/2;pipe([(X(W_)-d*.005,(y0+yw)/2+.1,2.12),(X(mx_),(y0+yw)/2+.1,2.12),(X(mx_),(y0+yw)/2+.1,2.06)],.011,black);lathe([(.115,2.046),(.12,2.048),(.12,2.056),(.115,2.058)],X(mx_),-((y0+yw)/2+.1),black)
        e_=X(W_);Bx=lambda n,y,z,Y,Z,t_,m:pb(n,(e_,y,z,e_-d*t_,Y,Z),m,.003);ym=(y0+yw)/2+.1;Bx('mixer',ym-.05,1.0,ym+.05,1.22,.012,black);[pb('mixer_knob',(e_,ym-.016,z,e_-d*.05,ym+.016,z+.032),black,.004) for z in(1.05,1.14)]
        pipe([(e_-d*.03,ym+.22,1.0),(e_-d*.03,ym+.22,1.75)],.009,black);pipe([(e_-d*.05,ym+.22,1.62),(e_-d*.10,ym+.22,1.70)],.013,black);pipe([(e_-d*.05,ym+.22,1.62),(e_-d*.09,ym+.20,1.1),(e_-d*.07,ym+.14,.85),(e_-d*.012,ym,1.0)],.005,black,True)
        drain(X(mx_),ym,.07);lathe([(.03,0),(.03,.17),(.012,.185),(.012,.20)],X(W_-.08),-(yw-.07),flat('amber',(.10,.05,.02),.15),32)
        for x in(.45,1.0,mx_):downlight(X(x),(y0+yw)/2+.05)
    else:
        for x in(.4,1.3):downlight(X(x),(y0+yw)/2+.05)
    P3('potted_plant_04',X(.14),yw-.12,.82,0,.75)
    # منشفة على علاقة
    ty=y0 if shower else y0;hx=X(.30 if d<0 else 1.02)
    if not shower or 1:
        a=X(1.35 if not shower else 1.0);wy=y0+.004;pipe([(a-.2,wy+.05,1.15),(a+.2,wy+.05,1.15)],.007,black);[pipe([(a+q,wy,1.15),(a+q,wy+.05,1.15)],.006,black) for q in(-.19,.19)];soft((a-.15,wy+.036,.62,a+.15,wy+.066,1.165),.012,terry)
glb=bpy.data.materials.new('clear_glass');glb.use_nodes=True;t=glb.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeMixShader');tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.95,.975,.965,1);gs=t.nodes.new('ShaderNodeBsdfGlossy');gs.inputs['Roughness'].default_value=0;fr=t.nodes.new('ShaderNodeFresnel')
for a,b in((fr.outputs[0],mx.inputs[0]),(tr.outputs[0],mx.inputs[1]),(gs.outputs[0],mx.inputs[2]),(mx.outputs[0],o.inputs[0])):t.links.new(a,b)
_bk=bake
def bake():
    _bk();cush.clear();duv.clear();colliders.clear();s.frame_set(1)
for q,f_ in(('L',living),('K',kitchen),('1',bed1),('2',bed2),('E',lambda:bathroom(5.0,1,2.19,3.39,4.8)),('G',lambda:bathroom(5.4,1,1.79,7.29,8.39,False,7)),('S',lambda:bathroom(2.1,-1,1.9,3.99,5.39,seed=11))):
    if q in ROOMS:
        was=set(C.objects);f_()
        if 'blend' in arg: # كل أوضة في مجموعة لوحدها عشان التعديل اليدوي
            g=bpy.data.collections.new({'L':'Living_Dining','K':'Kitchen','1':'Bedroom_1','2':'Bedroom_2','E':'Bath_Ensuite','G':'Bath_Guest','S':'Bath_Bedroom_2'}[q]);C.children.link(g)
            for o in [o for o in C.objects if o not in was]:g.objects.link(o);C.objects.unlink(o)
# الشمس والسماء: الشبابيك على الواجهة الجانبية
SKY={'n':305,'h':305,'d':305}
SUN={'n':(.72,-.8,-.34),'h':(.72,-.8,-.34),'d':(-.5,-.8,-.36),'s':(1,.33,-.36),'b':(1,.33,-.36)}
sd=Vector(SUN.get(VIEW,(1,-.42,-.30))).normalized();light('SUN',(0,0,3),float(arg.get('sun',9)),(1,.66,.40),sd.to_track_quat('-Z','Y').to_euler(),angle=math.radians(.8))
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];e=t.nodes.new('ShaderNodeTexEnvironment');e.image=img(LIB+'/HDRI/sunset_jhbcentral_4k.hdr' if LIB else R+'ph/h/sunset_jhbcentral.hdr');m=t.nodes.new('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,0,math.radians(float(arg.get('sky',SKY.get(VIEW,150)))));c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Generated'],m.inputs[0]);t.links.new(m.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=float(arg.get('env',4))

for m_ in(gl,gsm,glb):symglass(m_)
VS={'a':((4.95,7.35,1.35),(1.75,10.3),20),'b':((4.75,10.45,1.35),(1.75,6.2),21),'k':((4.45,5.25,1.40),(6.65,6.45),22),'n':((4.62,2.80,1.35),(7.2,1.35),18),'d':((6.05,2.95,1.35),(3.75,1.15),20),'m':((.45,2.98,1.35),(2.75,1.02),17),'c':((2.95,.55,1.35),(1.05,3.4),18),'e':((5.10,3.62,1.40),(6.55,4.50),14),'g':((5.50,7.40,1.35),(6.75,8.12),15),'s':((1.15,10.5,1.0),(2.95,8.75),32),'h':((5.35,2.75,1.0),(7.45,1.45),34)}
FOC={'a':3.0,'b':3.6,'k':2.2,'n':2.9,'d':2.6,'m':2.5,'c':2.8,'e':1.5,'g':1.3,'s':1.25,'h':2.2}
for k,(p,q,ln) in VS.items():
    if VIEW in(k,'all'):
        cc=bpy.data.cameras.new('cam_'+k);co=bpy.data.objects.new('cam_'+k,cc);C.objects.link(co);s.camera=co;co.location=(p[0],-p[1],p[2]);co.rotation_euler=(Vector((q[0],-q[1],p[2]))-co.location).to_track_quat('-Z','Y').to_euler();co.rotation_euler.x=math.radians(90);cc.shift_y=-.09 if k in 'eg' else -.01 if k=='n' else -.05;cc.lens=ln;cc.clip_start=.02;cc.dof.use_dof=True;cc.dof.focus_distance=FOC[k];cc.dof.aperture_fstop=float(arg.get('f',2.8 if k in 'sh' else 2.0));cc.dof.aperture_blades=9
        if k in 'sh':co.rotation_euler.x=math.radians(82);cc.shift_y=0
r=s.render;r.engine='CYCLES';cy=s.cycles;cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=float(arg.get('th',.018));cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=12;cy.diffuse_bounces=6;cy.transparent_max_bounces=24;cy.sample_clamp_indirect=6;cy.caustics_reflective=False;cy.blur_glossy=.5
if arg.get('dev')=='GPU':
    pf=bpy.context.preferences.addons['cycles'].preferences;pf.compute_device_type='OPTIX';pf.get_devices()
    for d in pf.devices:d.use=d.type=='OPTIX' or (d.type=='CPU' and 'hyb' in arg)
    cy.device='GPU'
    if 'tile' in arg:cy.use_auto_tile=True;cy.tile_size=int(arg['tile'])
if 'vs' in arg:cy.texture_limit_render=arg['vs']
if 't' in arg:r.threads_mode='FIXED';r.threads=int(arg['t'])
r.resolution_x=W;r.resolution_y=int(W*10/16);vs=s.view_settings;vs.view_transform='AgX';vs.look='AgX - Medium High Contrast';vs.exposure=float(arg.get('ev',.45))+{'k':.95,'d':.25,'e':.2,'g':.2}.get(VIEW,0);vs.use_white_balance=True;vs.white_balance_temperature=float(arg.get('wb',6000));vs.white_balance_tint=8;r.filepath=os.path.abspath(OUT);r.image_settings.file_format='PNG'
if 'blend' in arg:
    bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg['blend']),compress=True)
if 'nor' not in arg:bpy.ops.render.render(write_still=True)

print('DONE',VIEW,round(_t.time()-_T0,1),'s')
