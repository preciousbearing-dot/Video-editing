"""Downloads the few Rocketbox people and movements this film uses (Microsoft Rocketbox, MIT licence). Not stored in the repo. Run once per machine."""
import os,sys,urllib.request,urllib.parse,concurrent.futures as F
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','people'); U='https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/REV/'
REV='0943055db6ec570bcef9f2c8b41c9e5467c808f9'

FILES=[l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'people_files.txt')) if l.strip()]
def get(p):
    n=os.path.join(D,p.split('/')[-1] if 'Animations' in p else p.split('/')[3]+'__'+p.split('/')[-1]); 
    if os.path.exists(n): return 0
    for k in range(4):
        try: b=urllib.request.urlopen(U.replace('REV',REV)+urllib.parse.quote(p),timeout=90).read(); open(n+'.part','wb').write(b); os.rename(n+'.part',n); return len(b)
        except Exception as e: err=e
    raise err
if __name__=='__main__':
    os.makedirs(D,exist_ok=True)
    with F.ThreadPoolExecutor(8) as x: print('people: MB',round(sum(x.map(get,FILES))/1e6,1),'files',len(FILES))
