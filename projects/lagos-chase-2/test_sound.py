"""Plain, music-free sound for the physics test. Engine follows the simulated speed; hits and scrapes come from the collision log."""
import numpy as np,subprocess,sys,math; import test_shots as X
from scipy.signal import butter,sosfilt
SR=48000; N=int(X.TOTAL/24*SR); o=np.zeros((N+SR*3,2)); Rn=np.random.RandomState(1)
def L(f,a=0,b=None): x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../../sound/files/'+f+'.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float); x=x[int(a*SR):int(b*SR) if b else None]; return x/(abs(x).max()+1e-9)
def F(x,lo=None,hi=None):
    if lo: x=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(2,hi,'low',fs=SR,output='sos'),x)
    return x
def put(x,t,db,pan=0,fi=.01,fo=.06):
    x=x.copy(); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); i=max(0,int(t*SR)); n=min(len(x),len(o)-i); g=10**(db/20); o[i:i+n,0]+=x[:n]*g*math.cos((pan+1)*math.pi/4); o[i:i+n,1]+=x[:n]*g*math.sin((pan+1)*math.pi/4)
raw=np.concatenate([L('d_ferrari/113188',3,9),L('d_ferrari/113188',10,18)]*3); wet=np.tile(L('d_wetroad/399822',4,30),2)
for s in X.S:
    n=int(s['n']/24*SR); t=np.arange(n)/SR; T0=s['f0']/24; k=np.arange(0,n+2400,1200); h=s['cars']['hero']['sim']
    q=[h(i/SR) for i in k]; v=np.interp(t,k/SR,[math.hypot(a[7],a[8]) for a in q]); lon=np.interp(t,k/SR,[a[10] for a in q]); c=[s['cam'](i/SR)['p'] for i in k]; pp=[s['cars']['hero']['p'](i/SR) for i in k]; d=np.array([math.dist(a,b) for a,b in zip(c,pp)]); dop=np.interp(t,k/SR,1-np.gradient(d,1200/SR)/343); dist=np.interp(t,k/SR,d)
    gear=np.where(v<30,1.,np.where(v<34.5,.80,.70)); rev=.55+.022*v*gear+.16*np.clip(lon,-.5,.5); pos=np.cumsum(rev*dop); e=np.interp(pos%(len(raw)-2),np.arange(len(raw)),raw); load=np.clip(.55+1.1*lon,.25,1.1)
    put(F(e*load*np.clip(9/dist,0.05,1.3),70,7000),T0,-5); put(wet[:n]*np.clip(12/dist,.2,1),T0,-17)
    if 'cop1' in s['cars']:
        g=s['cars']['cop1']['sim']; dc=np.interp(t,k/SR,[math.dist(a,s['cars']['cop1']['p'](i/SR)) for a,i in zip(c,k)]); si=L('c_siren/70936',2+T0,2+T0+n/SR+.5)[:n]; put(F(si*np.clip(11/dc,.1,1),300,6500),T0,-13,.3)
T0=X.S[2]['f0']/24
for m in X.M3:
    if m['a']<0: continue
    t=T0+m['a']; w=m['tag'][1]=='wall'; p=.5 if w else -.1
    if m['peak']>.5: put(L('c_crash/592388' if not w else 'c_crash/237375',0,1.3),t-.02,-9+4*min(1.5,m['peak']/1.6),p,.002,.3); put(L('d_impact/381582',0,.8),t,-7,p,.002,.2)
    if m['b']-m['a']>.12: x=np.tile(L('d_scrape/328526',.3,1.3),4)[:int((m['b']-m['a']+.15)*SR)]; put(x,t,-10 if w else -15,p,.02,.12)
for j in range(9): put(F(Rn.randn(int(.05*SR))*np.exp(-np.arange(int(.05*SR))/260),1500,9000),T0+.95+j*.13+Rn.rand()*.06,-22,-.2,.001,.01)
o=o[:N]; o=np.tanh(o*1.3); o*=.8/abs(o).max(); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',sys.argv[1]],input=o.astype(np.float32).tobytes(),check=True); print('ok',N/SR)
