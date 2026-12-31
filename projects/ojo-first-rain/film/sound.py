"""Whole soundtrack of the OJO film from the shot clock. sound.py out.wav   (samples: sound/files, CC0; drums, drone, plucks: made here)"""
import numpy as np,subprocess,os,sys
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__)); SF=H+'/../../../sound/files/'; SR=48000; DUR=23.0+22/24; SH=22/24; N=int(DUR*SR); R=np.random.RandomState(7)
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
MS,MB=1.5,-1.0; HIT=7.0; STORM=8.42; END=16.625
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
B['amb']+=np.roll(loop(f(smp('o_rain/380153',3),160,11000),DUR),0)*env([(0,-70),(7.75,-70),(8.1,-34),(8.42,-17),(9.0,-12),(9.6,-10.5),(11.3,-11),(14.2,-13),(16.6,-21),(18.5,-33),(21,-44),(23,-60)])
B['amb']+=loop(f(smp('o_rain/200272',8),220,9000),DUR)[::-1]*env([(0,-70),(8.1,-70),(8.6,-15),(12,-14),(14.3,-17),(16.6,-24),(19,-42),(23,-60)])
B['amb']+=loop(f(smp('o_birds/453852',20,30),300,9000),DUR)*env([(0,-70),(15.6,-70),(17.0,-32),(17.4,-60),(18.6,-45),(20,-23),(22.5,-21),(23.9,-40)])
# ---- the drop: near silence, then the hit
t=T(3.4); sub=np.sin(2*np.pi*np.cumsum(34+52*np.exp(-t/.10))/SR)*np.exp(-t*1.55); put('fx',np.tanh(1.8*sub),HIT-.01,-9)
x=f(smp('o_boom/255111'),None,2600); put('fx',x,HIT-onset(x),-14)
x=smp('o_splash/398039'); y=x[int(max(0,onset(x)-.02)*SR):]; n_=len(y); slow=np.stack([np.interp(np.arange(0,n_,.42),np.arange(n_),y[:,k]) for k in(0,1)],1); put('fx',f(slow,90),HIT,-7); put('fx',f(y,900),HIT,-15)
x=smp('o_soil/569745'); put('fx',f(x[int(onset(x)*SR):],250,7000)*np.exp(-T(len(x)/SR)[:len(x)-int(onset(x)*SR)]*1.6)[:,None],HIT+.05,-17)
# ---- storm: thunder follows the lightning in film.py
for tt,p,g,d,pan in((8.74,'o_thunder/840628',-6,3.2,.35),(9.97,'o_rumble/347562',-11,3.0,-.4),(10.63,'o_thunder/253953',-4.5,3.6,-.15),(11.57,'o_thunder/505113',-13,3.0,-.3),(13.37,'o_thunder/505113',-10,3.0,.3),(15.2,'o_rumble/319565',-19,6.5,-.2)):
    x=smp(p); o=onset(x,.5) if 'thunder' in p else 0; x=x[int(max(0,o-.03)*SR):][:int(d*SR)]; w=np.ones(len(x)); k=int(min(1.4,d*.5)*SR); w[-k:]=np.linspace(1,0,k)**1.5; put('fx',f(x,30,9500)*w[:,None],tt,g,pan)
for tt in np.arange(9.0,16.3,.21)+R.uniform(-.07,.07,35): put('fx',smp('o_drip/'+R.choice(['273870','166325','166320'])),tt,R.uniform(-34,-26),R.uniform(-.7,.7))
# shoot: soil gives way, then a soft stretch upwards
x=smp('o_soil/569737'); put('fx',f(x,500,6500)[:int(1.4*SR)]*np.exp(-T(1.4)*2.2)[:,None],14.30,-22)
t=T(1.7); st=f(R.randn(len(t)),1400,5200)*(np.sin(np.pi*t/1.7)**2)*(.5+.5*np.sin(2*np.pi*(9+13*t)*t)); put('fx',st,14.45,-31)
# ================= SCORE: D minor drought, storm, then D major. One beat = .585 s from the storm; cuts at beats 0,2,5,7,10,14
import orchestra as O
bt=.585; b_=lambda k:STORM+k*bt; B['str']=np.zeros((N,2)); B['brs']=np.zeros((N,2)); B['prc']=np.zeros((N,2))
def P(i,m,t,d,v=.7,g=0,**k): put('brs' if i in('hn','tbn','tuba') else 'str',O.note(i,m,d,v,**k),t,g)
BD='VSCO 1 Percussion/drums/bass/'; ET='VSCO 1 Percussion/drums/other/ethnic/giant/mallet/EthnicLargeMallet_hit_'; CY='VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_'; GG='VSCO 1 Percussion/varMetal/Gong/'
def H_(p,t,g=0,semi=0,pan=0.,d=None):
    x=O.hit(p,semi); 
    if d: n=int(d*SR); x=x[:n].copy(); k=min(int(.35*SR*min(1,d)),len(x)); x[-k:]*=np.linspace(1,0,k)[:,None]**1.5
    put('prc',x,t,g,pan)
def tk(t,g=0,k=0): put('prc',f(tka[k%2],35),t,g,(-.25,.25)[k%2])
def ons(x,t=.4): return x[max(0,int(onset(x,t)*SR)-int(.004*SR)):]
tka=[ons(smp('q_taiko/486140')),ons(smp('q_taiko/486141'))]
def ending_at(x,t,g,d,b='fx',pan=0.):   # sample whose peak must arrive exactly at t
    e=np.convolve(np.abs(x).max(1)[::48],np.ones(20)/20,'same'); k=int(e.argmax()*48); a=max(0,k-int(d*SR)); y=x[a:k].copy(); n=min(len(y)//3,int(.5*SR)); y[:n]*=np.linspace(0,1,n)[:,None]**2; m=int(.012*SR); y[-m:]*=np.linspace(1,0,m)[:,None]; put(b,y,t-len(y)/SR,g,pan)
def timp(m,t,g=0,d=1.6): H_('Percussion/Timpani/Timpani%d_Hit_v%d_rr1_Sum.wav'%((1,3) if m<43 else (2,4)),t,g,m-(41.46 if m<43 else 47.44),d=d)
def strike(t,g=0,low=38):   # the big trailer hit: drums, gong, sub, all exactly together
    H_(BD+'bdrum_fff_1.wav',t,g); tk(t,g-1,0); tk(t+.012,g-3,1); H_(ET+'ff_1.wav',t,g-4); timp(low,t,g-5)
    q=T(2.2); put('prc',np.tanh(1.6*np.sin(2*np.pi*np.cumsum(36.7+38*np.exp(-q/.07))/SR)*np.exp(-q*2.0)),t,g-7)
# --- 0-4.2 drought: a held breath
strike(0.02,-9); H_(GG+'gong_hit_mf.wav',0.02,-17,d=5)
for m,i,g in((26,'cb',-3),(38,'vc',-5),(45,'vc',-8)): P(i,m,0,4.0,.55,g,att=.25,rel=.5,shape=[(0,.7),(.45,1),(.55,.75),(1,1.05)])
for m in(69,74): P('vlnT',m,0.05,2.1,.5,-9,att=.7,rel=.25,shape=[(0,.25),(1,1.2)])
P('vla',65,.3,1.85,.6,-8,att=.8,rel=.25,shape=[(0,.3),(1,1.1)]); P('vlnT',77,.6,1.55,.45,-11,att=.6,rel=.2,shape=[(0,.2),(1,1.2)])
for m,i in((58,'vla'),(62,'vla'),(65,'vln'),(69,'vln')): P(i,m,2.2,1.95,.5,-10,att=.35,rel=.35)
for k,m in enumerate((62,69,74,77,81)): P('harp',m,2.24+k*.13,2.5,.6,-8-k)
P('harp',89,3.35,2.,.5,-12)
ending_at(O.load(O.V+CY+'roll2_cresc.wav')/.5,4.2,-19,1.8,'prc')
# --- 4.2-7 the drop: almost nothing, stretched tight
P('vln',86,4.25,2.55,.35,-17,att=.9,rel=.08,shape=[(0,.5),(1,1.3)]); P('vln',81,4.6,2.2,.3,-19,att=.9,rel=.08,shape=[(0,.4),(1,1.3)])
for t_,g in((4.62,-14),(5.42,-13),(6.02,-12),(6.42,-11),(6.68,-11)): H_(BD+'bdrum_muted_mp_1.wav',t_,g,-3,d=.5)
for m,s_ in((74,5.7),(75,5.95),(77,6.15),(80,6.35)): P('vlnT',m,s_,6.86-s_,.6,-15,att=.25,rel=.04,shape=[(0,.2),(1,1.5)])
P('vcT',38,5.5,1.36,.6,-10,att=.7,rel=.04,shape=[(0,.2),(1,1.5)])
ending_at(smp('q_reverse/383903'),6.88,-13,1.9); ending_at(smp('q_riser/806664'),6.88,-19,2.2)
# --- 7.0 impact, then the crown from above: time hangs
strike(HIT,0); H_(GG+'gong_hit_ff.wav',HIT,-9,-3,d=5.5)
x=ons(smp('q_braam/428576'),.6); put('brs',f(x[:int(2.2*SR)],30,5200)*np.exp(-T(2.2)*1.1)[:len(x[:int(2.2*SR)]),None],HIT,-9)
for m,i,g in((26,'tuba',-1),(38,'tbn',-2),(45,'tbn',-3),(50,'hn',-3),(53,'hn',-4),(57,'hn',-4)): P(i,m,HIT,.95,.95,g,rel=.6,shape=[(0,1.2),(.4,.8),(1,.4)])
for m,i in((26,'cb'),(38,'vc'),(50,'vc'),(57,'vla'),(62,'vla'),(69,'vln'),(74,'vln')): P(i,m,HIT,.7,.9,-4,rel=.5,shape=[(0,1.2),(1,.5)])
for m,i in((46,'vc'),(65,'vla'),(74,'vln'),(81,'vln')): P(i,m,7.74,.62,.45,-9,att=.2,rel=.12,shape=[(0,.5),(1,1.3)])
ending_at(O.load(O.V+CY+'roll2_cresc.wav')/.5,STORM,-15,.8,'prc')
# --- 8.42-16.62 the storm
CH=[(0,2,38,(50,57,62,65)),(2,2,34,(50,58,62,65)),(4,1,36,(52,55,60,64)),(5,2,41,(53,57,62,65)),(7,3,34,(53,58,62,69)),(10,2,31,(50,55,58,62)),(12,2,33,(52,57,61,64))]
for n_,(b0,l,root,ch) in enumerate(CH):
    t0=b_(b0); d=l*bt; up=n_/6; g=-4+2.5*up
    strike(t0,-6.5+1.0*up,38 if root in(38,41,34,31) else 45) if b0 in(0,5,10) else timp(45 if root==33 else 43,t0,-9)
    for m,i,q in((root,'tuba',-6),(root+12,'tbn',-5),(root+19 if root!=36 else 55,'tbn',-8)): P(i,m,t0,d*.92,.55+.35*up,g+q,rel=.2,shape=[(0,1.25),(.25,.8),(1,1)])
    P('cb',root if root>28 else root+12,t0,d,.8,g-5,rel=.15)
    for m in ch[:2]: P('hn',m,t0,d*.95,.5+.3*up,g-9,rel=.25)
    for m in (ch[1],ch[2]): P('vla',m,t0,d,.6,g-9,att=.06,rel=.2)
    for s16 in range(l*4):   # driving strings
        t=t0+s16*bt/4+R.uniform(-.005,.005); ac=1. if s16%4==0 else .72 if s16%2==0 else .56; o=(0,12,0,7,0,12,15 if root in(38,31) else 16,12)[s16%8]
        if s16%2==0 or b0>=2: P('vcS',root+12+(o if o<=12 else 12),t,.2,ac,g-2,rel=.06)
        if s16%2==0: P('cbS',root+(0 if root>28 else 12),t,.2,ac,g-5,rel=.06)
        if b0>=2: P('vlaS',ch[(0,2,1,2)[s16%4]],t,.18,ac,g-6,rel=.05)
        if b0>=5: P('vlnS',ch[(3,1,2,1)[s16%4]]+12,t,.18,ac,g-7,rel=.05)
# the theme climbs one step for each line: red earth, warm amber, green leaves
for t,m,l in((5,57,2),(7,62,1.5),(8.5,65,1.5),(10,67,2),(12,69,1.95)): P('hn',m,b_(t),l*bt,.85,-1,rel=.18,shape=[(0,.9),(.6,1),(1,1.1)]); P('hn',m-12,b_(t),l*bt,.7,-6,rel=.18)
for t,m,l in((7,74,1.5),(8.5,77,1.5),(10,79,2),(12,81,1),(13,85,.95)): P('vln',m,b_(t),l*bt,.85,-2.5,att=.03,rel=.16,shape=[(0,.85),(1,1.15)]); P('vln',m-12,b_(t),l*bt,.8,-5,att=.03,rel=.16)
# drums: taiko and bass drums with the talking drum answering inside them
for b in range(14):
    g=-13+7*b/13
    for o,q in(((0,0),(.75,-5)) if b<5 else ((0,0),(.5,-5),(.75,-3)) if b<10 else ((0,0),(.25,-6),(.5,-3),(.75,-3))): tk(b_(b+o),g+q,int(o*4)+b); H_(BD+('bdrum_f_1.wav' if o==0 else 'bdrum_mp_1.wav'),b_(b+o),g+q-2,d=1.)
def drum(p0,p1,d=.9,bend=.10,tone=1.,slap=.35):
    t=T(d); hz=p1+(p0-p1)*np.exp(-t/bend); ph=2*np.pi*np.cumsum(hz*(1+.35*np.exp(-t/.012)))/SR; x=sum(a*np.sin(ph*k)*np.exp(-t*q) for k,a,q in((1,1,5.2),(1.593,.42*tone,9),(2.136,.24*tone,13),(2.65,.13*tone,18))); return x*(1-np.exp(-t/.0015))+slap*f(R.randn(len(t)),700,5200)*np.exp(-t/.010)
lo,mi,hi=110,146.8,196
for b,p,q in((3,hi,mi),(3.5,mi,lo),(6,mi,hi),(6.5,hi,mi),(9,hi,hi),(9.5,hi,mi),(11,mi,hi),(11.5,hi,hi),(12.5,mi,hi),(13,hi,hi),(13.25,hi,hi),(13.5,hi,hi),(13.75,hi,mi)): put('prc',drum(p,q,.6,.08),b_(b),-15+5*b/14,.15)
ending_at(O.load(O.V+CY+'roll2_cresc.wav')/.5,END-.07,-8,3.2,'prc'); ending_at(smp('q_riser/859482'),END-.07,-17,2.4)
H_('Percussion/Timpani/Rolls/Timpani2_Roll_v5_rr1_Sum.wav',b_(12),-13,45-47.44,d=2*bt-.08)
for q in('str','brs','prc'): i0,i1=int((END-.075)*SR),int((END-.002)*SR); B[q][i0:i1]*=np.linspace(1,0,i1-i0)[:,None]**.5   # one breath before the release
# --- 16.62 D major: the rain has passed
timp(38,END,-9); H_(BD+'bdrum_mp_1.wav',END,-9)
# the name is spoken over a held breath; the sky answers at 17.50; then the gold chord opens under the last line
CLAP=17.50
W1=[(0,.80),(CLAP-END,1.95),(CLAP-END+1.8,1.95),(CLAP-END+3.65,2.95)]
VO=(((26,38),(45,),(57,),(66,)),((26,38),(45,54),(57,62),(66,69,74)),((31,43),(50,55),(59,62),(67,71,74)),((26,38),(45,54),(57,62),(66,69,78)))
for n_,((t_,l),(bs,vc_,va_,vn_)) in enumerate(zip(W1,VO)):
    a_=(.12,.02,.35,.35)[n_]; sh=([(0,.8),(1,.6)],[(0,1.35),(.3,.85),(1,.8)],[(0,.7),(.4,1),(1,.9)],[(0,.75),(.35,1),(1,.35)])[n_]; q_=(-5,0,0,0)[n_]; re_=(.12,.7,.7,1.2)[n_]
    for m in bs: P('cb' if m<36 else 'vc',m,END+t_,l,.7,-5+q_,att=a_,rel=re_,shape=sh)
    for m in vc_: P('vc',m,END+t_,l,.65,-7+q_,att=a_,rel=re_,shape=sh)
    for m in va_: P('vla',m,END+t_,l,.65,-8+q_,att=a_,rel=re_,shape=sh)
    for m in vn_: P('vln',m,END+t_,l,.65,-7+q_,att=a_,rel=re_,shape=sh)
# --- the thunderclap that answers the name: crack, body, sub, roll
strike(CLAP,1.5); H_(GG+'gong_hit_ff.wav',CLAP,-10,-2,d=5.5); H_(CY+'ff.wav',CLAP,-12,d=3.5)
x=smp('o_thunder/840628'); x=x[int(max(0,onset(x,.5)-.012)*SR):][:int(4.2*SR)]; w_=np.ones(len(x)); k=int(2.2*SR); w_[-k:]=np.linspace(1,0,k)**1.6; put('fx',f(x,35,12000)*w_[:,None],CLAP,4,.18)
x=smp('o_thunder/253953'); x=x[int(max(0,onset(x,.5)-.02)*SR):][:int(4.5*SR)]; w_=np.ones(len(x)); k=int(3.0*SR); w_[-k:]=np.linspace(1,0,k)**1.5; put('fx',f(x,30,5000)*w_[:,None],CLAP+.05,-3,-.25)
t=T(.12); put('fx',f(R.randn(len(t)),1800,11000)*np.exp(-t/.014),CLAP-.004,1,.3)
# weight a phone speaker can actually play: the body of the clap lives between 120 and 900 Hz
t=T(.9); put('fx',np.tanh(3*f(R.randn(len(t)),120,900))*(np.exp(-t/.09)+.35*np.exp(-t/.34)),CLAP,-1.5,-.1)
# the return stroke: a second, smaller crack with the second flicker of the bolt
x=smp('o_thunder/840628'); x=x[int(max(0,onset(x,.5)-.006)*SR):][:int(1.1*SR)]*np.linspace(1,0,int(1.1*SR))[:,None]**1.5; put('fx',f(x,140,12000),CLAP+.29,-1.5,-.3)
q=T(2.6); put('fx',np.tanh(2.*np.sin(2*np.pi*np.cumsum(30+44*np.exp(-q/.09))/SR)*np.exp(-q*1.5)),CLAP,-9)
x=ons(smp('q_braam/428576'),.6); put('brs',f(x[:int(1.9*SR)],30,4200)*np.exp(-T(1.9)*1.5)[:len(x[:int(1.9*SR)]),None],CLAP,-13)
for m,i_,g in((26,'tuba',-2),(38,'tbn',-3),(45,'tbn',-4),(50,'hn',-3),(57,'hn',-4),(62,'hn',-5)): P(i_,m,CLAP,1.15,.9,g,rel=.8,shape=[(0,1.2),(.4,.8),(1,.35)])
for k,m in enumerate((50,57,62,66,69,74,78,81,86)): P('harp',m,CLAP+.55+k*.075,3.2,.7,-6-k*.35)
for t_,m in((18.95,81),(19.42,79),(19.87,83),(20.42,86),(21.27,81),(21.67,78)): P('harp',m,t_,2.6,.55,-11)
for k,m in enumerate((74,81,86,93)): P('harp',m,21.23+SH+k*.07,2.2,.6,-9-k)
put('prc',drum(104,97,1.3,.05,.8,.22),21.62+SH,-9); put('prc',drum(100,88,1.9,.09,.8,.20),21.95+SH,-8); H_(BD+'bdrum_p_1.wav' if os.path.exists(O.V+BD+'bdrum_p_1.wav') else BD+'bdrum_mp_1.wav',21.95+SH,-12)
# --- camera sounds: air for every fast move
def air(t,d,pk,lo_,hi_,g,p0=-.6,p1=.6):
    q=T(d); u=q/d; en=np.where(u<pk,(u/pk)**2.4,((1-u)/(1-pk))**1.8); n=R.randn(len(q)); y=np.zeros(len(q)); 
    for k in range(6): c=lo_*(hi_/lo_)**(k/5); y+=f(n,c*.75,c*1.33)*np.exp(-((np.log(c/lo_)/np.log(hi_/lo_)-np.interp(u,[0,pk,1],[.1,.9,.3]))/.28)**2)
    y=y/abs(y).max()*en; pn=np.linspace(p0,p1,len(y)); put('fx',np.stack([y*np.clip(1-pn,0,1),y*np.clip(1+pn,0,1)],1),t,g)
air(0,3.0,.42,110,1700,-18,-.4,.4); air(4.9,2.1,.80,140,2400,-24,-.2,.2); air(8.0,3.2,.35,120,2400,-18,.3,-.3); air(11.0,2.0,.28,150,3000,-17,-.5,.4); air(16.1,2.6,.22,100,1800,-20,-.2,.2)
# after the first drop: silence, then one, two, and they come. Same frames as FIRST in film.py
for k,(fr_,g) in enumerate(((184,-7),(190,-8),(194,-9),(196,-9),(198,-10),(200,-10),(201,-11),(203,-11),(204,-11),(205,-12))):
    x=smp('o_drip/'+['410335','166325','273868','166320'][k%4]); put('fx',x,fr_/24-onset(x),g,(-.1,.3,-.4,.2,-.6,.5,.7,-.7,.4,-.3)[k]); put('prc',f(tka[k%2],60,900)[:int(.5*SR)]*np.exp(-T(.5)*7)[:,None],fr_/24,g-8,(-.1,.3,-.4,.2,-.6,.5,.7,-.7,.4,-.3)[k])
    if k<4: P('harp',(74,77,81,86)[k],fr_/24,1.6,.5,-13)
for t_,g in((4.2,-17),(14.29,-18)): put('fx',ons(smp('d_sub/81147'),.3)[:int(1.4*SR)]*np.exp(-T(1.4)*1.8)[:,None],t_,g)
put('fx',smp('q_glass/544402'),7.76,-24); put('fx',smp('q_glass/544402'),21.2+SH,-27)
# concert hall around the orchestra
def hall(x,sec,lo_,hi_,pre,seed): y=rv(x,sec,lo_,hi_,seed); k=int(pre*SR); return np.concatenate([np.zeros((k,2)),y[:-k]])
B['str']=f(B['str'],38)+hall(B['str'],2.9,180,6500,.022,11)*db(-5.5); B['brs']=f(B['brs'],32)+hall(B['brs'],3.0,140,4800,.026,12)*db(-6.5); B['prc']+=hall(B['prc'],2.4,90,4200,.018,13)*db(-11); B['fx']+=hall(B['fx'],2.2,250,7000,.02,14)*db(-15)
B['drum']=B.pop('prc'); B['music']=B.pop('str')*db(MS)+B.pop('brs')*db(MB)
x=smp('o_drip/410335'); put('fx',x,531/24-onset(x),-9); put('fx',rv(np.concatenate([x,np.zeros((SR,2))]),2.0,400,8000,8),531/24-onset(x),-12)
# ---- voice and mix
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',H+'/../voice/OJO-voiceover-final.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float); cut_=int(17.64*SR); v=np.concatenate([v[:cut_],np.zeros((int(SH*SR),2)),v[cut_:]]); put('voice',f(v,55),0,2.9)
hs=f(B['voice'],4600); he=np.convolve(np.abs(hs).max(1),np.ones(240)/240,'same')[:,None]; B['voice']=B['voice']-hs*(1-np.minimum(1,(.045/np.maximum(he,1e-6))**.7))   # soften hissy s and th
e_=np.abs(B['voice']).max(1); k=int(.03*SR); m=np.maximum.reduceat(e_,np.arange(0,N,k)); q=np.zeros(len(m)); s=0
for i,z in enumerate(m): s=max(min(1,z/.12),s-.03/.35); q[i]=s
q=np.where((np.arange(len(q))*k/SR>17.47)&(np.arange(len(q))*k/SR<18.55),0,q); duck=np.interp(np.arange(N),np.arange(len(q))*k-int(.05*SR),q)[:,None]
B['music']=B['music']-.52*duck*f(B['music'],550,4200,1)   # step out of the way of the words
tt=np.arange(N)/SR; key_=1-.62*np.interp(tt,[16.70,16.93,17.44,17.49],[0,1,1.45,0])[:,None]-.36*np.interp(tt,[14.45,14.62,16.0,16.35],[0,1,1,0])[:,None]-.22*np.interp(tt,[11.3,11.42,14.3,14.5],[0,1,1,0])[:,None]   # the name, then the three phrases
for q_ in('music','drum','amb','fx'): B[q_]=B[q_]*key_
stem=dict(B); bed=B['amb']*db(-10*duck)+B['music']*db(-6.5*duck)+B['fx']*db(-9*duck)+B['drum']*db(-11*duck)
hit=np.interp(tt,[CLAP-.012,CLAP-.006,CLAP+.55,CLAP+1.05],[0,1,1,0])[:,None]; dr=float(os.environ.get('DRIVE','.7')); bed=bed*(1-hit)+hit*.78*np.tanh(bed*dr/.78)   # the clap is driven hard, then lets go before he speaks again
bed*=1-.45*np.interp(tt,[18.35,18.72,21.6,22.4],[0,1,1,0])[:,None]*np.interp(tt,[18.35,18.72,19.9,20.6],[1,1,1,0])[:,None]
mix=B['voice']+bed
pk=np.abs(mix).max(1); lk=int(.004*SR); w=np.maximum.reduceat(pk,np.arange(0,N,lk)); g=np.minimum(1,.80/np.maximum(w,1e-6)); 
for i in range(len(g)-2,-1,-1): g[i]=min(g[i],g[i+1]+.25)
for i in range(1,len(g)): g[i]=min(g[i],g[i-1]+.012)
mix*=np.interp(np.arange(N),np.arange(len(g))*lk,g)[:,None]; fo=int(.9*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]**1.4
if __name__=='__main__' or 0:
    subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',sys.argv[1]],input=mix.tobytes(),check=True)
    L=lambda x,a_,b_:20*np.log10(np.sqrt((x[int(a_*SR):int(b_*SR)]**2).mean())+1e-9)
    act=np.repeat(q>.6,k)[:N]; act=np.pad(act,(0,N-len(act))); rest=mix-B['voice']
    for a_,b_ in((8.4,11.3),(11.4,12.6),(12.7,14.5),(14.6,16.4),(16.9,17.45),(18.75,21.9)):
        z=np.zeros(N,bool); z[int(a_*SR):int(b_*SR)]=1; z&=act; print(f'words {a_}-{b_}: voice over background {10*np.log10((B["voice"][z]**2).mean()/(rest[z]**2).mean()):.1f} dB')
    print('sec   mix  voice  rest'); 
    for a_,b_ in((0,2),(2,4.1),(4.4,6.4),(6.98,7.5),(7.5,8.4),(8.5,9.9),(9.9,11.3),(11.4,12.5),(12.5,14.3),(14.3,16.5),(16.62,17),(17,17.45),(17.5,17.9),(18,18.7),(18.8,21.9),(22.5,23.4)): print(f'{a_:5.1f} {L(mix,a_,b_):6.1f} {L(B["voice"],a_,b_):6.1f} {L(mix-B["voice"],a_,b_):6.1f}')
    open(H+'/used_sounds.txt','w').write('\n'.join(sorted(set(used))))
