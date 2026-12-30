# يفحص كارت الشاشة ويفعّله في Blender:  blender -b --python check_gpu.py            (فحص فقط)
#                                         blender -b --python check_gpu.py -- save    (يحفظ الإعداد)
import bpy, sys
p = bpy.context.preferences.addons["cycles"].preferences; best = None
print("Blender", bpy.app.version_string)
for t in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
    try: p.compute_device_type = t; p.get_devices()
    except TypeError: continue
    g = [d for d in p.devices if d.type == t]; print(t, [d.name for d in g] or "-")
    if g and not best: best = t
if not best: print("RESULT: NO_GPU"); p.compute_device_type = "NONE"
else:
    p.compute_device_type = best; p.get_devices()
    for d in p.devices: d.use = d.type == best
    print("RESULT:", best, [d.name for d in p.devices if d.use])
    if "save" in sys.argv: bpy.ops.wm.save_userpref(); print("SAVED")
