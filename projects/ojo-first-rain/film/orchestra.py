"""Plays notes with the VSCO 2 Community Edition orchestra (recorded instruments, CC0).
git clone --depth 1 --filter=blob:none --sparse https://github.com/sgossner/VSCO-2-CE ; set VSCO=<folder>"""
import os,re,glob,numpy as np,soundfile as sf
from functools import lru_cache
from scipy.signal import resample_poly
V=os.environ.get('VSCO','/home/claude/vsco')+'/'; SR=48000; PC={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
DIR={'vln':('Strings/Violin Section/susVib',24),'vlnT':('Strings/Violin Section/Trem',24),'vlnS':('Strings/Violin Section/Spic',24),'vla':('Strings/Viola Section/susvib',24),'vlaS':('Strings/Viola Section/spic',24),'vc':('Strings/Cello Section/susvib',24),'vcS':('Strings/Cello Section/spic',24),'vcT':('Strings/Cello Section/trem',24),'cb':('Strings/Solo Contrabass/SusVib',24),'cbS':('Strings/Solo Contrabass/Spic',24),'hn':('Brass/F Horn/sus',24),'tbn':('Brass/Tenor Trombone/sus',24),'tuba':('Brass/Tuba/sus',24),'harp':('Strings/Harp',12)}
PAN={'vln':-.38,'vlnT':-.38,'vlnS':-.40,'vla':.12,'vlaS':.15,'vc':.30,'vcS':.32,'vcT':.30,'cb':.38,'cbS':.36,'hn':-.22,'tbn':.22,'tuba':.12,'harp':-.30}
@lru_cache(None)
def index(i):
    d,o=DIR[i]; L={}
    for p in glob.glob(V+d+'/*.wav'):
        m=re.search(r'_([A-G])(#?)(\d)_(?:v(\d)|(\w+)\.)',os.path.basename(p))
        if m: L.setdefault(PC[m[1]]+(m[2]=='#')+12*int(m[3])+o,{}).setdefault(int(m[4] or 1),[]).append(p)
    return L
@lru_cache(400)
def load(p):
    x,sr=sf.read(p,always_2d=True); x=x[:,:2] if x.shape[1]>1 else np.repeat(x,2,1); x=resample_poly(x,160,147,axis=0) if sr==44100 else x; return x
@lru_cache(3000)
def tuned(p,semi,short):
    x=load(p); r=2**(semi/12); n=int(len(x)/r); q=np.arange(n)*r; x=np.stack([np.interp(q,np.arange(len(x)),x[:,k]) for k in(0,1)],1); e=abs(x).max(1); k=int(np.argmax(e>(.25 if short else .06)*e.max())); x=x[max(0,k-int(.006*SR)):]; body=x[:int((.4 if short else 3)*SR)]; return x/(np.sqrt(np.sort((body**2).mean(1))[-len(body)//2:].mean())+1e-9)*.1
RR={}
def note(i,m,dur,vel=.7,att=.0,rel=.35,shape=None):
    """one note, stereo, level set by vel. shape: list of (fraction, gain) for swells"""
    L=index(i); k=min(L,key=lambda q:abs(q-m)); vs=sorted(L[k]); v=vs[min(len(vs)-1,int(vel*len(vs)))]; c=(i,k,v); RR[c]=RR.get(c,-1)+1; p=L[k][v][RR[c]%len(L[k][v])]; short=i.endswith('S') or i=='harp'
    x=tuned(p,m-k,short); n=min(len(x),int((dur+rel)*SR)); x=x[:n].copy(); a=int(att*SR); 
    if a: x[:a]*=np.sin(np.linspace(0,np.pi/2,min(a,n)))[:,None]**2
    r=min(int(rel*SR),n); x[-r:]*=np.cos(np.linspace(0,np.pi/2,r))[:,None]**2
    if shape: s=np.array(shape,float); x*=np.interp(np.arange(n)/SR,s[:,0]*dur,s[:,1])[:,None]
    pn=PAN[i]; mid=x.mean(1,keepdims=True); x=.55*x+.45*mid; return x*vel*np.array([min(1,1-pn),min(1,1+pn)])
def hit(path,semi=0,start=.3):
    x=load(V+path); 
    if semi: r=2**(semi/12); q=np.arange(int(len(x)/r))*r; x=np.stack([np.interp(q,np.arange(len(x)),x[:,k]) for k in(0,1)],1)
    e=abs(x).max(1); k=int(np.argmax(e>start*e.max())); return x[max(0,k-int(.004*SR)):]/e.max()
