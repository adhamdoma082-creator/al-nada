# ينزّل الأثاث المجاني من furniture_free.json:  python get_furniture.py <فولدر الحفظ> [أكواد]
import json, os, sys, urllib.parse, urllib.request, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; WANT = sys.argv[2:]; SCENE = str(uuid.uuid4())
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
os.makedirs(OUT, exist_ok=True); bad = 0
for a in json.load(open(os.path.join(HERE, "furniture_free.json"), encoding="utf-8")):
    if WANT and a["code"] not in WANT: continue
    ext = "glb" if "path" in a else "blend"; dst = os.path.join(OUT, f"{a['code']}.{ext}")
    if os.path.exists(dst): print(a["code"], "موجود"); continue
    try:
        if ext == "glb": url = "https://amazon-berkeley-objects.s3.amazonaws.com/3dmodels/original/" + a["path"]
        else:
            r = json.loads(get("https://www.blenderkit.com/api/v1/search/?query=" + urllib.parse.quote("asset_base_id:" + a["id"])))["results"][0]
            f = {x["fileType"]: x["downloadUrl"] for x in r["files"] if x.get("downloadUrl")}
            url = json.loads(get((f.get("resolution_2K") or f["blend"]) + "?scene_uuid=" + SCENE))["filePath"]
        b = get(url); open(dst + ".part", "wb").write(b); os.replace(dst + ".part", dst); print(a["code"], a["name"], len(b) >> 20, "MB")
    except Exception as e: bad += 1; print(a["code"], "FAILED", e)
sys.exit(bool(bad))
