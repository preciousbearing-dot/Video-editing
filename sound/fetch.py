"""Downloads high quality previews of CC0 sounds listed in requests.json. Key comes from the repo secret."""
import json,os,re,urllib.parse,urllib.request as u,pathlib,time
K=os.environ.get("FREESOUND_API_KEY","").strip(); assert K,"FREESOUND_API_KEY secret is missing"
root=pathlib.Path(__file__).parent; cat=root/"catalog.json"; C=json.loads(cat.read_text()) if cat.exists() else {}
def get(url):
    r=u.Request(url,headers={"Authorization":"Token "+K,"User-Agent":"video-editing"})
    try: return u.urlopen(r,timeout=40).read()
    except u.HTTPError as e: raise SystemExit(f"Freesound answered {e.code}")
for name,(q,lo,hi,n) in json.loads((root/"requests.json").read_text()).items():
    if name in C: continue
    p=urllib.parse.urlencode(dict(query=q,filter=f'duration:[{lo} TO {hi}] license:"Creative Commons 0"',sort="score",page_size=n*3,fields="id,name,username,license,duration,previews,avg_rating,num_downloads,tags,url"))
    R=json.loads(get("https://freesound.org/apiv2/search/text/?"+p))["results"]
    R=sorted(R,key=lambda x:-(x["num_downloads"]**.5)*(1+x["avg_rating"]))[:n]; C[name]=[]
    for x in R:
        d=root/"files"/name; d.mkdir(parents=True,exist_ok=True); f=d/f"{x['id']}.mp3"; f.write_bytes(get(x["previews"]["preview-hq-mp3"]))
        C[name].append(dict(file=str(f.relative_to(root)),name=x["name"],by=x["username"],license=x["license"],dur=x["duration"],dl=x["num_downloads"],rating=x["avg_rating"],tags=x["tags"][:12],url=x["url"])); time.sleep(.4)
    print(name,len(R))
cat.write_text(json.dumps(C,indent=1))
