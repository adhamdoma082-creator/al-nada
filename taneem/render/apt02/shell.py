# هيكل شقة 02 من plan.json: python shell.py <مجلد الإخراج> [عرض الصورة] [عينات] [أسماء لقطات مفصولة بفاصلة]
import bpy, json, math, os, sys
from mathutils import Vector
from shapely.geometry import box
from shapely.ops import unary_union
import trimesh
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plan.json")))
OUT = os.path.abspath(sys.argv[1]); W = int(sys.argv[2]) if len(sys.argv) > 2 else 960; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 64
os.makedirs(OUT, exist_ok=True); H = P["ceiling"]
rooms = unary_union([box(*b) for r in P["rooms"].values() for b in r])
foot = rooms.buffer(P["wall"], join_style=2)
doors = [box(*b) for b in P["doors"].values()]; wins = [(box(*w["box"]), w["sill"], w["head"]) for w in P["windows"].values()]
walls = foot.difference(unary_union([rooms, *doors, *[w[0] for w in wins]]))
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
def mat(n, c, r):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; return m
WALL, FLOOR, FRAME = mat("wall", (.8, .78, .74), .9), mat("floor", (.55, .47, .38), .6), mat("frame", (.02, .02, .02), .5)
def ext(name, g, z0, z1, m):
    for i, p in enumerate(getattr(g, "geoms", [g])):
        if p.area < 1e-5: continue
        t = trimesh.creation.extrude_polygon(p, z1 - z0); me = bpy.data.meshes.new(name)
        # ص بالمخطط لتحت، فبنعكسها ونعكس ترتيب الأوجه
        me.from_pydata([(x, -y, z + z0) for x, y, z in t.vertices], [], [tuple(int(k) for k in f[::-1]) for f in t.faces]); me.materials.append(m)
        o = bpy.data.objects.new(name, me); s.collection.objects.link(o)
ext("walls", walls, 0, H, WALL)
for d in doors: ext("lintel", d, P["door_h"], H, WALL)
for b, a, c in wins:
    ext("sill", b, 0, a, WALL); ext("head", b, c, H, WALL); x0, y0, x1, y1 = b.bounds; t = .04
    v = x1 - x0 < y1 - y0; mid = ((x0 + x1) / 2, (y0 + y1) / 2)
    def bar(l0, l1, z0, z1):
        g = box(mid[0] - .03, l0, mid[0] + .03, l1) if v else box(l0, mid[1] - .03, l1, mid[1] + .03); ext("window_frame", g, z0, z1, FRAME)
    p, q = (y0, y1) if v else (x0, x1)
    bar(p, q, a, a + t); bar(p, q, c - t, c); bar(p, p + t, a + t, c - t); bar(q - t, q, a + t, c - t)
    if q - p > 1: bar((p + q - t) / 2, (p + q + t) / 2, a + t, c - t)
ext("floor", foot, -.2, 0, FLOOR); ext("ceiling", foot, H, H + .2, WALL)
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .87, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 3
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 5; sun.angle = .01; sun.color = (1, .92, .8); so = bpy.data.objects.new("sun", sun); s.collection.objects.link(so)
so.rotation_euler = Vector((-1, .55, -.75)).to_track_quat("-Z", "Y").to_euler()
r = s.render; r.engine = "CYCLES"; s.cycles.samples = SPP; s.cycles.use_denoising = True; s.cycles.max_bounces = 10; r.resolution_x = W; r.resolution_y = W * 10 // 16; s.view_settings.view_transform = "AgX"
def cam(n, at, to, mm):
    c = bpy.data.cameras.new(n); c.lens = mm; c.clip_start = .05; o = bpy.data.objects.new(n, c); s.collection.objects.link(o); o.location = (at[0], -at[1], at[2])
    o.rotation_euler = (Vector((to[0], -to[1], to[2])) - o.location).to_track_quat("-Z", "Y").to_euler(); return o
C = {n: cam(n, c["at"], c["to"], c["mm"]) for n, c in P["cameras"].items()}
def shot(o, ev): s.camera = o; s.view_settings.exposure = ev; r.filepath = f"{OUT}/{o.name}.png"; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/apt02_shell.blend"); bpy.ops.export_scene.gltf(filepath=f"{OUT}/apt02_shell.glb", export_format="GLB")
ONLY = sys.argv[4].split(',') if len(sys.argv) > 4 else [*C, 'overview']
for o in C.values():
    if o.name in ONLY: shot(o, 1.0)
for o in s.objects:
    if o.name.startswith("ceiling"): o.hide_render = True
t = cam("overview", (4.4, 9.8, 20), (4.4, 5.3, 0), 35); t.data.type = "ORTHO"; t.data.ortho_scale = 20
if "overview" in ONLY: shot(t, -1.6)
print("area", round(rooms.area, 1), {k: round(unary_union([box(*b) for b in v]).area, 1) for k, v in P["rooms"].items()})
