"""Whole soundtrack of the OJO film from the shot clock. sound.py out.wav   (samples: sound/files, CC0; drums, drone, plucks: made here)"""
import numpy as np,subprocess,os,sys
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__)); SF=H+'/../../../sound/files/'; SR=48000; DUR=23.0; N=int(DUR*SR); R=np.random.RandomState(7)
used=[]
def smp(p,a=0,d=None):
    used.append(p); x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a)]+(['-t',str(d)] if d else [])+['-i',SF+p+'.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float); return x/(abs(x).max()+1e-9)
f=lambda x,lo=None,hi=None,o=2:(lambda y:sosfilt(butter(o,hi,'low',fs=SR,output='sos'),y,axis=0) if hi else y)(sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x,axis=0) if lo else x)
db=lambda v:10**(v/20); T=lambda d:np.arange(int(d*SR))/SR
def env(pts): p=np.array(pts,float); return db(np.interp(np.arange(N)/SR,p[:,0],p[:,1]))[:,None]
B={k:np.zeros((N,2)) for k in('amb','fx','drum','music','voice')}
def put(b,x,t,g=0,pan=0.):
    if x.ndim==1: x=np.stack([x,x],1)
    x=x*db(g)*np.array([min(1,1-pan),min(1,1+pan)]); i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i); B[b][i:i+n]+=x[:n] if n>0 else 0
def onset(x,th=.35): return int(np.argmax(abs(x).max(1)>th*abs(x).max()))/SR
def loop(x,d,xf=1.):
    n=int(d*SR); k=int(xf*SR); o=x[:n].copy()
    while len(o)<n: w=np.linspace(0,1,k)[:,None]; o=np.concatenate([o[:-k],o[-k:]*np.sqrt(1-w)+x[:k]*np.sqrt(w),x[k:]])[:max(n,0)] if len(o)+len(x)-k>=n else np.concatenate([o[:-k],o[-k:]*np.sqrt(1-w)+x[:k]*np.sqrt(w),x[k:]])
    return o[:n]
def rv(x,sec=1.8,lo=180,hi=5000,seed=1):
    q=np.random.RandomState(seed); t=T(sec); ir=q.randn(len(t),2)*np.exp(-t/(sec/5))[:,None]; ir=f(ir,lo,hi); ir/=np.sqrt((ir**2).sum(0)); return np.stack([fftconvolve(x[:,k],ir[:,k])[:len(x)] for k in(0,1)],1)
HIT=7.0; STORM=8.42; END=16.625
# ---- instruments made here
def drum(p0,p1,d=.9,bend=.10,tone=1.,slap=.35):
    """talking drum: the cords squeeze the skin, so the note glides from p0 to p1"""
    t=T(d); hz=p1+(p0-p1)*np.exp(-t/bend); ph=2*np.pi*np.cumsum(hz*(1+.35*np.exp(-t/.012)))/SR; x=sum(a*np.sin(ph*k)*np.exp(-t*q) for k,a,q in((1,1,5.2),(1.593,.42*tone,9),(2.136,.24*tone,13),(2.65,.13*tone,18))); return x*(1-np.exp(-t/.0015))+slap*f(R.randn(len(t)),700,5200)*np.exp(-t/.010)
def dundun(hz=58,d=1.5): t=T(d); ph=2*np.pi*np.cumsum(hz*(1+.9*np.exp(-t/.030)))/SR; return np.tanh(1.7*np.sin(ph)*np.exp(-t*3.1))+.35*f(R.randn(len(t)),150,1400)*np.exp(-t/.022)
def pluck(hz,d=3.2,seed=1):
    n=int(SR/hz); q=np.random.RandomState(seed); b=f(q.randn(n),None,3400); o=np.zeros(int(d*SR)); buf=b.copy(); 
    for i in range(0,len(o)-n,n): o[i:i+n]=buf; buf=.5*(buf+np.roll(buf,1))*.9965
    return o/abs(o).max()*np.exp(-T(d)*.6)[:len(o)]
def pad(fr,d,a=1.2,seed=0):
    t=T(d); x=np.zeros((len(t),2)); q=np.random.RandomState(seed)
    for h in fr:
        for k in range(6): dt=h*(1+q.uniform(-.0035,.0035)); s=sum(np.sin(2*np.pi*dt*m*t+q.uniform(0,6.28))/m**1.7 for m in range(1,6)); p=q.uniform(.2,.8); x+=s[:,None]*[p,1-p]
    return x/abs(x).max()*np.minimum(1,np.minimum(t/a,(d-t)/a))[:,None]
# ---- ambience
B['amb']+=loop(f(smp('o_drywind/112296'),70,5200),DUR)*env([(0,-15),(2.2,-13),(3.9,-16),(4.35,-60),(23,-60)])
put('amb',f(smp('o_rumble/581124'),None,900),.9,-17)
B['amb']+=np.roll(loop(f(smp('o_rain/380153',3),160,11000),DUR),0)*env([(0,-70),(7.9,-70),(8.42,-13),(9.6,-10.5),(11.3,-11),(14.2,-13),(16.6,-21),(18.5,-33),(21,-44),(23,-60)])
B['amb']+=loop(f(smp('o_rain/200272',8),220,9000),DUR)[::-1]*env([(0,-70),(8.1,-70),(8.6,-15),(12,-14),(14.3,-17),(16.6,-24),(19,-42),(23,-60)])
B['amb']+=loop(f(smp('o_birds/453852',20,30),300,9000),DUR)*env([(0,-70),(15.6,-70),(17.2,-25),(19,-21),(21.6,-21),(23,-40)])
# ---- the drop: near silence, then the hit
t=T(2.55); fall=np.sin(2*np.pi*np.cumsum(1250-330*(t/2.55)**2)/SR)*(t/2.55)**2.2*.5+.25*f(R.randn(len(t)),2500,7000)*(t/2.55)**3; fall[-int(.02*SR):]*=np.linspace(1,0,int(.02*SR)); put('fx',rv(np.stack([fall,fall],1),1.2)*.6+fall[:,None]*.4,HIT-2.58,-25)
rs=smp('d_whoosh/'+sorted(os.listdir(SF+'d_whoosh'))[0][:-4])
t=T(3.4); sub=np.sin(2*np.pi*np.cumsum(34+52*np.exp(-t/.10))/SR)*np.exp(-t*1.55); put('fx',np.tanh(1.8*sub),HIT-.01,-4.5)
x=f(smp('o_boom/255111'),None,2600); put('fx',x,HIT-onset(x),-8)
x=smp('o_splash/398039'); y=x[int(max(0,onset(x)-.02)*SR):]; n_=len(y); slow=np.stack([np.interp(np.arange(0,n_,.42),np.arange(n_),y[:,k]) for k in(0,1)],1); put('fx',f(slow,90),HIT,-7); put('fx',f(y,900),HIT,-15)
x=smp('o_soil/569745'); put('fx',f(x[int(onset(x)*SR):],250,7000)*np.exp(-T(len(x)/SR)[:len(x)-int(onset(x)*SR)]*1.6)[:,None],HIT+.05,-17)
for k,(tt,g) in enumerate([(7.42,-24),(7.66,-27),(7.83,-25),(8.05,-28)]): put('fx',smp('o_drip/'+['273870','273868','166325','166320'][k]),tt,g,[-.5,.4,.1,-.3][k])
# ---- storm: thunder follows the lightning in film.py
for tt,p,g,d,pan in((8.74,'o_thunder/840628',-6,3.2,.35),(9.97,'o_rumble/347562',-11,3.0,-.4),(10.63,'o_thunder/253953',-4.5,3.6,-.15),(13.37,'o_thunder/505113',-10,3.0,.3),(15.2,'o_rumble/319565',-19,6.5,-.2)):
    x=smp(p); o=onset(x,.5) if 'thunder' in p else 0; x=x[int(max(0,o-.03)*SR):][:int(d*SR)]; w=np.ones(len(x)); k=int(min(1.4,d*.5)*SR); w[-k:]=np.linspace(1,0,k)**1.5; put('fx',f(x,30,9500)*w[:,None],tt,g,pan)
for tt in np.arange(9.0,16.3,.21)+R.uniform(-.07,.07,35): put('fx',smp('o_drip/'+R.choice(['273870','166325','166320'])),tt,R.uniform(-34,-26),R.uniform(-.7,.7))
# shoot: soil gives way, then a soft stretch upwards
x=smp('o_soil/569737'); put('fx',f(x,500,6500)[:int(1.4*SR)]*np.exp(-T(1.4)*2.2)[:,None],14.30,-22)
t=T(1.7); st=f(R.randn(len(t)),1400,5200)*(np.sin(np.pi*t/1.7)**2)*(.5+.5*np.sin(2*np.pi*(9+13*t)*t)); put('fx',st,14.45,-31)
# ---- drums, 0.585 s a beat from the storm; build, peak, stop dead on END
bt=.585; g0=lambda t:-13+5.5*np.clip((t-STORM)/(END-STORM),0,1)
dj=[smp('o_djembe/'+k) for k in('460944','460947','460945')]; sh=[smp('o_shekere/'+k) for k in('506383','640')]
for b in range(14):
    t0=STORM+b*bt; lv=g0(t0)
    if b%2==0 or b>=10: put('drum',dundun(55 if b%4 else 49),t0,lv+1)
    if b>=3: put('drum',dundun(66,.8),t0+.75*bt,lv-6)
    if b>=2:
        for q in ((0,.5) if b<7 else (0,.25,.5,.75)): put('drum',f(sh[int(q*4)%2],900),t0+q*bt+R.uniform(-.006,.006),lv-15-(q%.5>0)*4,.35)
    if b>=5: d_=dj[b%3]; put('drum',f(d_,90),t0+(.5 if b%2 else .25)*bt-onset(d_),lv-7,-.35)
lo,mi,hi=98,131,175   # low, mid, high: the three Yoruba tones
phr=[(1,.5,mi,lo),(1.5,0,lo,lo),(3,.5,hi,mi),(4,0,mi,lo),(4.5,0,lo,lo),(6,.25,mi,hi),(6.75,0,hi,mi),(7.5,0,lo,lo),(8,.5,mi,hi),(9,.0,hi,hi),(9.5,0,hi,mi),(10,.25,mi,lo),(10.75,0,mi,hi),(11.25,0,hi,mi),(11.75,0,mi,mi),(12,0,lo,mi),(12.25,0,mi,hi),(12.5,0,hi,hi),(12.75,0,hi,hi),(13,0,mi,hi),(13.25,0,hi,hi),(13.5,0,hi,hi),(13.75,0,hi,mi)]
for b,o,p,q in phr: tt=STORM+(b+o*0)*bt; put('drum',drum(p,q,.75,.085),tt+R.uniform(-.005,.005),g0(tt)-3,.12)
x=np.concatenate([dundun(46,2.6)]); put('drum',x,END,-1.5); put('drum',drum(mi,lo,1.4,.12),END,-6)
B['drum'][int((END+.02)*SR):int((END+3)*SR)]*=1; B['drum']+=rv(B['drum'],1.6,150,4200,3)*db(-13)
# the drum says the name: two low notes
put('drum',drum(104,97,1.3,.05,.8,.22),21.62,-8); put('drum',drum(100,88,1.9,.09,.8,.20),21.95,-7)
# ---- music: low earth drone, tension under the storm, then a warm open chord with kora-like plucks
D=73.42
B['music'][:int(4.5*SR)]+=pad([D/2,D,D*1.5],4.5,1.3,1)*db(-19)
put('music',pad([D/2,D*.5946*2,D],8.4,1.0,2),STORM-.1,-22)
put('music',pad([D,D*1.5,D*2,D*2.5198,D*3],6.6,1.1,3),END-.15,-17)
for k,(tt,h) in enumerate([(16.66,4),(17.02,6),(17.38,8),(18.02,5.0397),(18.55,6),(19.10,9),(19.75,8),(20.35,6),(21.22,12)]): p=pluck(D*h/1.,3.4,k); put('music',p,tt,-21+(k==0)*3,[-.3,.25][k%2])
B['music']+=rv(B['music'],2.6,250,6000,5)*db(-8)
x=smp('o_drip/410335'); put('fx',x,509/24-onset(x),-9); put('fx',rv(np.concatenate([x,np.zeros((SR,2))]),2.0,400,8000,8),509/24-onset(x),-12)
# ---- voice and mix
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',H+'/../voice/OJO-voiceover-final.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float); put('voice',f(v,55),0,2.2)
e_=np.abs(B['voice']).max(1); k=int(.03*SR); m=np.maximum.reduceat(e_,np.arange(0,N,k)); q=np.zeros(len(m)); s=0
for i,z in enumerate(m): s=max(min(1,z/.12),s-.03/.35); q[i]=s
duck=np.interp(np.arange(N),np.arange(len(q))*k-int(.05*SR),q)[:,None]
stem=dict(B); mix=B['voice']+(B['amb']*db(-10*duck)+B['music']*db(-5*duck)+B['fx']*db(-9*duck)+B['drum']*db(-11*duck))
pk=np.abs(mix).max(1); lk=int(.004*SR); w=np.maximum.reduceat(pk,np.arange(0,N,lk)); g=np.minimum(1,.80/np.maximum(w,1e-6)); 
for i in range(len(g)-2,-1,-1): g[i]=min(g[i],g[i+1]+.25)
for i in range(1,len(g)): g[i]=min(g[i],g[i-1]+.012)
mix*=np.interp(np.arange(N),np.arange(len(g))*lk,g)[:,None]; fo=int(.9*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]**1.4
if __name__=='__main__':
    subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',sys.argv[1]],input=mix.tobytes(),check=True)
    L=lambda x,a_,b_:20*np.log10(np.sqrt((x[int(a_*SR):int(b_*SR)]**2).mean())+1e-9)
    act=np.repeat(q>.6,k)[:N]; act=np.pad(act,(0,N-len(act))); rest=mix-B['voice']
    for a_,b_ in((8.4,11.3),(11.4,12.6),(12.7,14.5),(14.6,16.4),(16.9,17.5),(17.8,21)):
        z=np.zeros(N,bool); z[int(a_*SR):int(b_*SR)]=1; z&=act; print(f'words {a_}-{b_}: voice over background {10*np.log10((B["voice"][z]**2).mean()/(rest[z]**2).mean()):.1f} dB')
    print('sec   mix  voice  rest'); 
    for a_,b_ in((0,2),(2,4.1),(4.4,6.4),(6.98,7.5),(7.5,8.4),(8.5,9.9),(9.9,11.3),(11.4,12.5),(12.5,14.3),(14.3,16.5),(16.62,17),(17,17.45),(17.9,21),(21.1,21.5),(21.6,22.6)): print(f'{a_:5.1f} {L(mix,a_,b_):6.1f} {L(B["voice"],a_,b_):6.1f} {L(mix-B["voice"],a_,b_):6.1f}')
    open(H+'/used_sounds.txt','w').write('\n'.join(sorted(set(used))))
