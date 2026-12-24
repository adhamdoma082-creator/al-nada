# شقة 08 - تنيم فيو: بناء المشهد الواقعي ورندره
# كل الأثاث والأجهزة والخامات من مكتبات (Poly Haven + BlenderKit): python get_models.py <LIB>/BlenderKit الأول
# blender -b --python apt08_v4.py -- v=<a|b|k|n|d|m|c|e|g|all> w=1920 s=128 o=out.png [dev=GPU|CPU] [blend=file.blend nor=1]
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

VIEW=arg.get('v','a');ROOMS={'all':'LK12EGS','a':'L','b':'LK','k':'LK','n':'1','d':'1','m':'2','c':'2','e':'E','g':'G','s':'LK','h':'1','all':'LK12EGS'}[VIEW]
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
    L(i.outputs[0],b.inputs['Base Color']);r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.4;r.inputs[2].default_value=.9;r.inputs[3].default_value=.30;r.inputs[4].default_value=.15;L(i.outputs[0],r.inputs[0]);L(r.outputs[0],b.inputs['Roughness'])
    p=t.nodes.new('ShaderNodeBump');p.inputs['Distance'].default_value=.0004 if uv else .00012;p.inputs['Strength'].default_value=.35 if uv else 0;L(i.outputs[0],p.inputs['Height']);L(p.outputs[0],b.inputs['Normal']);return m
por=porc('porcelain_60x120');slab=porc('porcelain_slab',False);grout=flat('grout',(.36,.31,.25),.95)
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
def tiles(name,o,u,v,W_,H_,tw=1.2,th=.6,gap=.003,seed=1):
    o,u,v=Vector(o),Vector(u),Vector(v);n=u.cross(v)*(1 if abs(u.cross(v).z)>.5 else -1);r=random.Random(seed);V=[];F=[];U=[]
    j=0
    while j*th<H_-1e-4:
        i=0
        while i*tw<W_-1e-4:
            a0,a1=i*tw+gap/2,min((i+1)*tw-gap/2,W_);b0,b1=j*th+gap/2,min((j+1)*th-gap/2,H_)
            if a1>a0 and b1>b0:
                fx,fy=r.random()<.5,r.random()<.5;k=len(V);lift=r.uniform(0,.00025)
                for a,b in((a0,b0),(a1,b0),(a1,b1),(a0,b1)):
                    V.append(o+u*a+v*b+n*(.002+lift));s_=(a-i*tw)/tw;t_=(b-j*th)/th;U.append((1-s_ if fx else s_,1-t_ if fy else t_))
                F.append((k,k+1,k+2,k+3))
            i+=1
        j+=1
    mesh(name,V,F,por,uv=U);mesh(name+'_grout',[o,o+u*W_,o+u*W_+v*H_,o+v*H_],[(0,1,2,3)],grout)
# حوائط بملمس الكتان زي صورة الموقع، بنفس درجة جوتن 1928
if LIB:wall=fabric('wall_linen_1928',(.70,.655,.575),.40,sheen=.05,var=.20,bump=.0016)
tiles('floor',(0,-11.1,0),(0,1,0),(-1,0,0),0,0) if 0 else None
tiles('floor',(8.2,-11.1,0),(0,1,0),(-1,0,0),11.1,8.2,seed=5)
pb('floor_slab',(0,0,-.1,8.2,11.1,-.004),grout)
# ===== الجدران: لون واحد للشقة كلها =====
for k in [(.2,10.88,0,5.4,11.1,T),(3.4,.2,0,3.6,3.99,T),(.2,3.8,0,2.35,3.99,T),(3.35,3.8,0,3.4,3.99,T),(2.35,3.8,D,3.35,3.99,T),(3.6,3.19,0,3.7,3.39,T),(4.6,3.19,0,5.09,3.39,T),(5.89,3.19,0,8,3.39,T),(3.7,3.19,D,4.6,3.39,T),(5.09,3.19,D,5.89,3.39,T),(7.99,.2,0,8.2,3.39,T),(7.19,3.39,0,7.4,8.6,T),(4.8,3.39,0,5,4.99,T),(5,4.8,0,7.19,4.99,T),(5.19,7.09,0,7.19,7.29,T),(5.19,7.29,0,5.4,11.1,T),(5.4,8.39,0,7.19,8.6,T),(2.1,3.99,0,2.3,5.4,T),(.2,5.39,0,3.40,5.59,T),(3.40,4.8,0,3.6,5.59,T)]:pb('wall',k,wall)
# الشبابيك
lw=[(6.35,7.55),(9.3,10.5)]
for k in [(0,1.0,0,.2,6.35,T),(0,7.55,0,.2,9.3,T),(0,10.5,0,.2,11.1,T),(1.0,0,0,4.8,.2,T),(6.8,0,0,8.2,.2,T),(0,0,2.9,.2,1.0,T),(.2,0,2.9,1.0,.2,T),(4.8,0,2.9,6.8,.2,T)]+[(0,a,0,.2,b,1.2) for a,b in lw]+[(0,a,2.4,.2,b,T) for a,b in lw]:pb('ext_wall',k,wall)
WINS=[('x',a,b,1.2,2.4) for a,b in lw]
[None for a,b in lw]#'x',a,b,1.2,2.4)
WINS+=[('y',4.8,6.8,.0,2.9),('x',.08,1.0,.0,2.9),('y',.08,1.0,.0,2.9)]
# السقف: مستوي، والليد بروفايل عند الستائر فقط
pb('slab_top',(0,0,T,8.2,11.1,T+.1),ceil)
for k in [(.44,5.45,H,8.2,11.1,T),(2.2,3.9,H,8.2,5.45,T),(3.5,.44,H,8.2,3.9,T),(.44,.44,H,3.5,3.9,T),(.2,1.62,H,.44,3.9,T),(1.62,.2,H,3.5,.44,T)]:pb('ceiling',k,ceil)
for k in [(5.0,3.39,2.6,7.19,4.8,2.66),(.2,3.99,2.6,2.1,5.39,2.66),(5.4,7.29,2.6,7.19,8.39,2.66)]:pb('bath_ceiling',k,ceil)
exec(open(HERE+'apt08_rooms.py',encoding='utf8').read())
# الشمس والسماء: الشبابيك على الواجهة الجانبية
def sky(name,hdr,strength,az=None):
    """سماء مصورة بس: الشمس والظل جايين من الصورة نفسها. az: اتجاه الشمس المطلوب بالدرجات"""
    import numpy as np
    w=bpy.data.worlds.new(name);w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];e=t.nodes.new('ShaderNodeTexEnvironment');e.image=img(f'{LIB}/HDRI/{hdr}_4k.hdr');rot=0
    if az is not None:
        i=e.image.copy();i.scale(1024,512);a=np.array(i.pixels[:]).reshape(512,1024,4)[:,:,:3].sum(2);bpy.data.images.remove(i);y,x=np.unravel_index(a.argmax(),a.shape);q=2*math.pi*((x+.5)/1024-.5);azs=math.degrees(math.atan2(math.sin(q),-math.cos(q)));rot=azs-az;print('SUN',name,'elev',round((y+.5)/512*180-90,1),'rot',round(rot,1))
    m=t.nodes.new('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,0,math.radians(rot));c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Generated'],m.inputs[0]);t.links.new(m.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=strength;return w
s.world=sky('Day_sky','kloofendal_43d_clear_puresky',3.5,222);night_w=sky('Night_sky','rogland_clear_night',1.0)
# شمس بنفس اتجاه شمس السما المصورة (الصورة بتقص شدتها) وفي مشهد النهار بس
C=bpy.data.collections.new('Sun_Day');s.collection.children.link(C);SA,SE=math.radians(222),math.radians(43.1);light('SUN',(-6,-8,8),float(arg.get('sun',30)),(1,.90,.77),(-Vector((math.cos(SE)*math.cos(SA),math.cos(SE)*math.sin(SA),math.sin(SE)))).to_track_quat('-Z','Y').to_euler(),angle=math.radians(.53))

VS={'a':((4.95,7.35,1.35),(1.75,10.3),20),'b':((4.75,9.55,1.35),(1.75,6.2),21),'k':((4.45,5.25,1.40),(6.65,6.45),22),'n':((4.62,2.80,1.35),(7.2,1.35),18),'d':((6.05,2.95,1.35),(3.75,1.15),20),'m':((.45,2.98,1.35),(2.75,1.02),17),'c':((2.95,.55,1.35),(1.05,3.4),18),'e':((5.10,3.62,1.40),(6.55,4.50),14),'g':((5.50,7.40,1.35),(6.75,8.12),15),'s':((1.78,10.35,1.0),(2.95,8.75),32),'h':((5.35,2.75,1.0),(7.45,1.45),34)}
FOC={'a':3.0,'b':3.6,'k':2.2,'n':2.9,'d':2.6,'m':2.5,'c':2.8,'e':1.5,'g':1.3,'s':1.25,'h':2.2}
for k,(p,q,ln) in VS.items():
    if VIEW in(k,'all'):
        cc=bpy.data.cameras.new('cam_'+k);co=bpy.data.objects.new('cam_'+k,cc);C.objects.link(co);s.camera=co;co.location=(p[0],-p[1],p[2]);co.rotation_euler=(Vector((q[0],-q[1],p[2]))-co.location).to_track_quat('-Z','Y').to_euler();co.rotation_euler.x=math.radians(90);cc.shift_y=-.09 if k in 'eg' else -.01 if k=='n' else -.05;cc.lens=ln;cc.clip_start=.02;cc.dof.use_dof=True;cc.dof.focus_distance=FOC[k];cc.dof.aperture_fstop=float(arg.get('f',2.8 if k in 'sh' else 2.0));cc.dof.aperture_blades=9
        if k in 'sh':co.rotation_euler.x=math.radians(82);cc.shift_y=0
C=bpy.data.collections['Living_Dining']
for o in orig(r'^CAM 02 '):o.name='cam_l'
r=s.render;r.engine='CYCLES';cy=s.cycles;cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=float(arg.get('th',.018));cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=12;cy.diffuse_bounces=6;cy.transparent_max_bounces=24;cy.sample_clamp_indirect=6;cy.caustics_reflective=False;cy.blur_glossy=.5
if arg.get('dev')=='GPU':
    pf=bpy.context.preferences.addons['cycles'].preferences;pf.compute_device_type='OPTIX';pf.get_devices()
    for d in pf.devices:d.use=d.type=='OPTIX' or (d.type=='CPU' and 'hyb' in arg)
    cy.device='GPU'
    if 'tile' in arg:cy.use_auto_tile=True;cy.tile_size=int(arg['tile'])
if 'vs' in arg:cy.texture_limit_render=arg['vs']
if 't' in arg:r.threads_mode='FIXED';r.threads=int(arg['t'])
r.resolution_x=W;r.resolution_y=int(W*10/16);vs=s.view_settings;vs.view_transform='AgX';vs.look='AgX - Medium High Contrast';vs.exposure=float(arg.get('ev',1.0))+{'k':.95,'d':.25,'e':.2,'g':.2}.get(VIEW,0);vs.use_white_balance=True;vs.white_balance_temperature=float(arg.get('wb',6000));vs.white_balance_tint=8;r.filepath=os.path.abspath(OUT);r.image_settings.file_format='PNG'
if 'blend' in arg:
    # يفتح جاهز للمعاينة: السقف مخفي في الفيو بس، ووضع Material Preview، وتخفيف للعرض من غير ما يأثر على الرندر
    lc=bpy.context.view_layer.layer_collection.children.get('Ceiling')
    if lc:lc.collection.hide_viewport=True
    r.use_simplify=True;r.simplify_subdivision=1;r.simplify_subdivision_render=6;r.simplify_child_particles=.05;cy.texture_limit='1024'
    for sc_ in bpy.data.screens:
        for ar in sc_.areas:
            for sp in ar.spaces:
                if sp.type=='VIEW_3D':sp.shading.type='MATERIAL';sp.clip_start=.05;sp.overlay.show_extras=False;sp.overlay.show_floor=False;sp.region_3d.view_location=(4,-5.5,0);sp.region_3d.view_distance=15;sp.region_3d.view_rotation=Euler((math.radians(35),0,0)).to_quaternion()
    print('SCREENS',len(bpy.data.screens))
    s.name='Taneem_Day';night_w.use_fake_user=True;bpy.ops.outliner.orphans_purge(do_recursive=True);s2=s.copy();s2.name='Taneem_Night';s2.use_fake_user=True;s2.collection.children.unlink(bpy.data.collections['Sun_Day']);s2.world=night_w;s2.view_settings.exposure=1.2;print('SCENES',[q.name for q in bpy.data.scenes]);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg['blend']),compress=True)
if 'nor' not in arg:bpy.ops.render.render(write_still=True)

print('DONE',VIEW,round(_t.time()-_T0,1),'s')
