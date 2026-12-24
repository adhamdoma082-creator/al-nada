# ينزّل موديلات BlenderKit المجانية المذكورة في library_models.json:  python get_models.py <فولدر الحفظ>
import json,os,sys,uuid,urllib.request,concurrent.futures as F
H=os.path.dirname(os.path.abspath(__file__));D=sys.argv[1];U={'User-Agent':'Mozilla/5.0'};S=str(uuid.uuid4())
def op(u):return urllib.request.urlopen(urllib.request.Request(u,headers=U),timeout=120)
def one(kv):
    n,a=kv;p=f'{D}/{n}';o=f'{p}/{n}.blend'
    if os.path.exists(o):return n,'ok',os.path.getsize(o)>>20
    try:
        os.makedirs(p,exist_ok=True);r=json.loads(op(a['url']+'?scene_uuid='+S).read())
        with op(r['filePath']) as i,open(o+'.part','wb') as f:
            while b:=i.read(1<<20):f.write(b)
        os.replace(o+'.part',o);json.dump(a,open(f'{p}/asset.json','w'),indent=1);return n,'ok',os.path.getsize(o)>>20
    except Exception as e:return n,'FAIL',str(e)[:120]
with F.ThreadPoolExecutor(6) as p:
    for x in p.map(one,json.load(open(H+'/library_models.json')).items()):print(*x,flush=True)
