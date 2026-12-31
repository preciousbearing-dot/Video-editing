"""Makes voice takes with Gemini from projects/*/voice.json. Runs inside GitHub Actions, where the key is a secret."""
import os,sys,json,glob,base64,time,urllib.request,urllib.error
KEY=os.environ.get('GEMINI_API_KEY','').strip(); URL='https://generativelanguage.googleapis.com/v1beta/interactions'; MODELS=['gemini-3.8-flash-tts','gemini-3.8-flash-lite-tts']
def audio(r):
    for s in r.get('steps',[]):
        for c in s.get('content',[]) or []:
            if c.get('data'): return base64.b64decode(c['data'])
def ask(model,voice,style,text):
    b={"model":model,"input":[{"type":"user_input","content":[{"type":"text","text":text,"annotations":[{"type":"speech_metadata","style":style}]}]}],"response_format":{"type":"audio"},"generation_config":{"speech_config":[{"voice":voice}]}}
    q=urllib.request.Request(URL,json.dumps(b).encode(),{'Content-Type':'application/json','x-goog-api-key':KEY})
    return audio(json.load(urllib.request.urlopen(q,timeout=180)))
def main():
    if not KEY: print('No key yet: add the repository secret GEMINI_API_KEY, then run this again.'); return 0
    bad=0
    for f in glob.glob('projects/*/voice.json'):
        c=json.load(open(f)); d=os.path.join(os.path.dirname(f),'voice'); os.makedirs(d,exist_ok=True)
        takes=c.get('takes') or [{'id':'','text':c['text']}]
        for v,k in [(v,k) for v in c['voices'] for k in takes]:
            o=f"{d}/round{c['round']}-{v.lower()}{'-'+k['id'] if k['id'] else ''}.wav"
            if os.path.exists(o): continue
            for m in c.get('models',MODELS):
                try: a=ask(m,v,k.get('style',c['style']),k['text'])
                except urllib.error.HTTPError as e: print(v,m,'HTTP',e.code,e.read().decode(errors='replace')[:300].replace(KEY,'***')); time.sleep(20 if e.code==429 else 2); continue
                except Exception as e: print(v,m,type(e).__name__); continue
                if a: open(o,'wb').write(a); print('saved',o,len(a)); break
            else: bad+=1
            time.sleep(8)
    return 1 if bad else 0
if __name__=='__main__': sys.exit(main())
