"""Lagos 2 sound, timed from shots.py. Recordings (Freesound CC0) + engine, helicopter, horns, switches and score made here. Usage: sound.py out.wav"""
import numpy as np, subprocess, sys, os
import shots as X
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools')); import sound_designer as D
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; N=int(X.TOTAL/X.FPS*SR)+SR//2; F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sound/files/'); T0={s['name']:s['f0']/X.FPS for s in X.S}; T0['end']=X.TOTAL/X.FPS
R=np.random.RandomState(3); t=np.arange(N)/SR; BUS={k:np.zeros((N,2)) for k in('engine','fx','siren','score','amb')}
def L(f,a=0,b=None,rate=1.):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',F+f+'.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float); x=x[int(a*SR):int(b*SR) if b else None]
    if rate!=1: x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    return x/(np.abs(x).max()+1e-9)
def flt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x,axis=0)
    return x
def put(bus,x,at,db=0,pan=0,fi=.004,fo=.03):
    x=x.copy(); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); i=int(at*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i); 
    if n<=0: return
    p=np.broadcast_to(pan if np.isscalar(pan) else np.interp(np.linspace(0,1,n),np.linspace(0,1,len(pan)),pan),n); g=10**(db/20); BUS[bus][i:i+n,0]+=x[:n]*g*np.cos((p+1)*np.pi/4)*1.2; BUS[bus][i:i+n,1]+=x[:n]*g*np.sin((p+1)*np.pi/4)*1.2
def env(*k): return np.interp(t,[a for a,_ in k],[b for _,b in k])
w,sq,hu,fr,ra,dr,la,rm,fo,ca,go,z=[T0[k] for k in('weave','squeeze','hunt','front','ramps','driver','lagoon','ram','found','caught','gone','end')]
OFF=go+1.46; DK=go+X.DARK; BK=go+X.BACK      # power dies, lamps start back, beam back
rv=env((0,.55),(.62,.98),(.66,.74),(w-.01,.82),(w,.62),(w+.62,.95),(w+.65,.68),(w+1.4,.97),(sq,.62),(sq+.6,.90),(sq+.9,.97),(hu,.72),(hu+.9,.97),(hu+.93,.72),(fr-.01,.93),(fr,.70),(fr+.75,.98),(fr+.78,.72),(ra,.80),(ra+1.0,.98),(ra+1.03,.74),(dr,.74),(dr+.68,.98),(dr+.71,.74),(dr+1.6,1.),(dr+1.63,.80),(la,.84),(la+1.4,.98),(rm,.80),(rm+.6,.93),(rm+.68,.74),(fo,.80),(fo+1.3,.98),(fo+1.33,.74),(ca,.90),(ca+.3,.66),(ca+1.2,.45),(go,.42),(go+.95,.14),(go+1.28,.12),(go+1.32,0))
lv=env((0,.35),(.60,1.05),(.8,.7),(1.5,.25),(w-.01,.25),(w,.95),(sq-.01,.95),(sq,.4),(sq+.75,1.),(hu-.01,.9),(hu,.34),(fr-.01,.34),(fr,.9),(ra-.01,.9),(ra,.42),(dr-.01,.42),(dr,1.05),(la-.01,1.05),(la,.5),(la+.7,.7),(rm-.01,.55),(rm,.9),(fo-.01,.9),(fo,.26),(fo+1.6,.4),(ca-.01,.4),(ca,.8),(ca+1.2,.5),(go,.36),(go+1.1,.22),(go+1.28,.2),(go+1.32,0),(z,0))
dop=env((0,1.06),(.58,1.06),(.74,.90),(w-.001,.88),(w,1),(sq,1.03),(sq+.8,1.04),(sq+.95,.94),(hu-.01,.92),(hu,1),(la,1.04),(la+.7,1.),(la+1.45,.95),(rm,1),(z,1))
hz=62+215*rv*dop; ph=2*np.pi*np.cumsum(hz)/SR; jit=np.interp(t,np.arange(0,t[-1]+.01,.006),R.randn(int((t[-1]+.01)/.006)+1)); eng=0
for k,a in((.5,.55),(1,1.),(1.5,.45),(2,.75),(2.5,.25),(3,.5),(4,.36),(5,.22),(6,.18),(8,.10),(10,.07)): eng=eng+a*np.sin(ph*k+.7*k+.10*jit*k**.5)
eng=np.tanh(eng*(.9+.5*rv)*(1+.10*jit)); eng=flt(eng,45,5200)
x=np.concatenate([L('d_ferrari/113188',3.0,9.0),L('d_ferrari/113188',10.0,18.0)]*4); pos=np.cumsum(.75+.85*rv*dop)*1.0; real=np.interp(pos%(len(x)-2),np.arange(len(x)),x); real=flt(real,70); m=np.sqrt(fftconvolve(real**2,np.ones(9600)/9600,'same'))+.04; real/=m*3.2
eng=(eng*.40+real*.95)*lv
pn=env((0,.1),(.55,.2),(.8,-.2),(w,0),(sq,0),(hu,.1),(fr,0),(ra,-.4),(ra+1.8,.3),(dr,0),(la,-.5),(la+1.4,.4),(rm,.1),(fo,.1),(ca,0),(z,0))
BUS['engine'][:,0]+=eng*np.cos((pn+1)*np.pi/4); BUS['engine'][:,1]+=eng*np.sin((pn+1)*np.pi/4)
for g in (w+.63,fr+.76,ra+1.01,dr+.69,dr+1.61,fo+1.31): put('engine',flt(R.randn(int(.12*SR))*np.exp(-np.arange(int(.12*SR))/900),90,2600)*.6,g,-9)
def cops(a,bb,db,pan=0,rate=1.,src='c_siren/70936',off=1.0,hi=6500): put('siren',flt(L(src,off,off+(bb-a)*rate+.2,rate)[:int((bb-a)*SR)],300,hi),a,db,pan,.05,.08)
cops(0,1.0,-17,.1,1.03); cops(1.0,w,-9,[.3,-.5],.93,off=4); cops(w,sq,-19,-.2,off=6); cops(sq,hu,-16,0,off=8); cops(hu,fr,-20,.3,off=9,hi=3000); cops(fr,ra,-13,[-.3,.4],off=11); cops(ra,dr,-12,[.6,-.2],1.,'c_siren_pass/165166',14.); cops(dr,la,-18,-.2,off=13,hi=2400); cops(la,rm,-15,[-.7,.1],off=15); cops(rm,fo,-10,-.4,off=17); cops(fo,ca,-20,.1,off=19,hi=2800); cops(ca,go,-13,[.5,.3],off=3); cops(go,OFF-.12,-13,[-.3,.2],.97,'c_siren/70939',5.)
x=L('c_siren/70939',6.5,8.,1.); n=int(.42*SR); pos=np.cumsum(np.linspace(1,.12,n)); put('siren',flt(np.interp(pos,np.arange(len(x)),x),200,4500)*np.linspace(1,.0,n),OFF-.14,-13,.1)   # siren dies with the power
P=lambda f,a,b_,at,db,pan,rate=1.: put('fx',L(f,a,b_,rate),at,db,pan)
def heli(a,bb,db,near,pan=0,hi=None): x=D.helicopter(bb-a,near); put('fx',flt(x,35,hi) if hi else x,a,db,pan,.03,.06)
heli(w,sq,-15,((0,.4),(1,.6))); heli(hu,fr,-5,((0,.8),(.5,1),(1,.9)),[-.3,.3]); heli(fr,ra,-13,((0,.6),(1,.6))); heli(la,rm,-5,((0,.5),(.55,1),(1,.7)),[-.3,.4]); heli(fo,ca,-4,((0,.8),(1,1)),[-.2,.1]); heli(ca,go,-2,((0,.9),(.3,1),(1,1)),.1); heli(go,OFF,-7,((0,.8),(.9,.7),(1,.45)),-.2); heli(BK+.05,z,-12,((0,.3),(.4,.6),(1,.55)),-.2,1800)
# passes, horns, water
P('d_wind/517738',2.6,4.6,.64-1.05,-3,[-.2,.7]); P('d_passby/462862',1.6,3.8,1.05-.75,-6,[.1,-.8],1.15); P('d_passby/637718',1.6,3.6,1.33-.6,-8,[.6,-.4],1.2); P('d_splash/316744',0,1.4,.58,-9,.4,1.1)
for a,pan in ((w+.70,[.2,.9]),(w+1.05,[.4,1.]),(w+1.38,[-.2,-.9]),(fr+.60,[.7,-.1]),(dr+1.25,[.2,.9]),(dr+1.92,[.3,1.])): P('d_passby/462862',1.4,3.4,a-.6,-7,pan,1.3)
hn=D.danfo_horn(); put('fx',hn,w+.45,-13,[.1,.8]); put('fx',hn,sq+.55,-10,-.5); put('fx',D.danfo_horn(.6,((0,.5),)),sq+.72,-12,.6); put('fx',hn,hu+.7,-24,.3); put('fx',hn,fr+.35,-14,[.7,.1]); P('c_truckhorn/451697',.2,1.5,fr+.9,-19,[.3,.9],.94)
for a,bb,db in ((0,hu,-15),(fr,ra,-15),(dr,la,-13),(rm,fo,-15),(ca,go,-17)): n=int((bb-a)*SR); u=np.tile(L('d_wetroad/399822',4,30),2)[:n]; put('fx',flt(u,500)*.5+flt(R.randn(n)*.25,1200,7000),a,db,0,.02,.05)
h=sq+.50/X.R3; P('d_scrape/328526',.5,1.2,h,-9,-.5,1.5); P('d_impact/381589',0,.6,h,-7,-.4,1.2); P('d_scrape/328529',.3,1.0,h+.05,-10,.5,1.7); P('d_wind/517738',2.6,4.6,sq+.86-1.05,-3,[0,.8],1.05)
P('d_whoosh/877977',0,1.6,ra+.35,-9,[-.5,.5])
for k in range(int((la-dr)/.0815)): put('fx',flt(R.randn(int(.03*SR))*np.hanning(int(.03*SR)),150,900),dr+k*.0815,-20 if k%2 else -23,.8*(-1)**k,.002,.004)   # parapet blocks beating past the open window
for k in range(3): P('d_wind/517738',3.0,4.2,dr+k*.80-.2,-16,[-.6,.6],1.2)
h=rm+.47; P('c_crash/592388',0,1.4,h-.03,-2,[-.3,.1]); P('d_impact/381582',0,.8,h,-4,0,.8); h=rm+.655; P('c_crash/237375',0,1.2,h-.02,-3,.4,.95); P('d_scrape/328528',.3,1.1,h+.02,-7,[.5,.2],1.4); P('d_sub/81147',0,1.6,h,-5,0); P('c_glass/156579',0,1.,h+.03,-14,.3)
h=ca+.20; P('d_sub/81144',0,1.8,h,-3,0); put('fx',D.impact(1.0,.6,.5),h-.01,-7); P('d_whoosh/877977',0,1.4,h-.62,-9,0)
P('c_skid/71740',2.75,4.6,go+.02,-9,[-.3,.1]); put('fx',D.tyre_screech(.95),go+.08,-14,-.3); P('c_skid/271337',0,1.,go+.25,-15,.3,1.05)
# every lamp section has its own switch: a heavy contactor clunk, nearer = louder
def clunk(near): 
    n=int(.35*SR); u=np.arange(n)/SR; return np.tanh((np.sin(2*np.pi*(62*u+1.6*(1-np.exp(-u*60))))*np.exp(-u*15)*1.5+flt(R.randn(n),300,1400+4200*near)*np.exp(-u*70)*1.3+.35*np.sin(2*np.pi*410*u)*np.exp(-u*28)))
for k in range(9):
    d_=(1-k/8)**1.7; v=X.wave(X.C+750*d_); 
    for at,sg in ((go+1.22*(1-v),1),(DK+1.22*(1-v),-1)): put('fx',clunk(k/8),at,-15+11*k/8,sg*(-.6+1.2*(k%2))*(1-k/8),.001,.05)
P('d_sub/81145',0,.7,OFF-.05,-10,0)
# the dark: water under the bridge, a little wind, one heartbeat
n=int((z-OFF)*SR); wv=flt(R.randn(n),180,1500)*np.interp(np.arange(n)/SR,[0,.5,1.1,1.7,2.4,3.1,3.9,4.7,5.8],[.2,.9,.35,1.,.3,.85,.35,.8,.3]); put('amb',wv,OFF,-20,[-.4,.4],.3,.4); put('amb',flt(np.tile(L('d_wind/565140',5,30),2)[:n],80,900),OFF,-15,0,.2,.3); put('score',flt(L('c_heartbeat/877805',0,.8),30,300)*1.3,OFF+.42,-8)
n=int((z-DK)*SR); u=np.arange(n)/SR; hum=sum(a*np.sin(2*np.pi*f*u+f) for f,a in ((100,1.),(200,.6),(300,.35),(600,.14),(1200,.05)))*np.minimum(1,u/1.2)**2; hum*=1-.8*np.exp(-((u-(z-DK-.22))/.06)**2); put('fx',hum*.4,DK,-17,0,.02,.05)
put('fx',(R.rand(int(.16*SR))>.985)*R.randn(int(.16*SR))*1.,z-.30,-10,.2)   # the last lamp flickers: loops to the first frame
put('amb',np.tile(L('c_city/761486',2,40),1)[:int(OFF*SR)],0,-27)
B=60/144; S16=B/4; note=lambda m:440*2**((m-69)/12); duck=np.ones(N)
def tone(m,dur,cut,det=.006,a=1.):
    n=int(dur*SR); u=np.arange(n)/SR; y=0
    for k in (-1,0,1): p=(note(m)*(1+det*k)*u+.33*k)%1; y=y+(2*p-1)
    c=cut*np.exp(-u*9)+120; al=1-np.exp(-2*np.pi*c/SR); o=np.empty(n); q1=q2=0.
    for i in range(n): q1+=al[i]*(y[i]-q1); q2+=al[i]*(q1-q2); o[i]=q2
    return np.tanh(o*1.4)*np.minimum(1,u*400)*np.exp(-u*3.2/dur)*a
def kick(a=1.): u=np.arange(int(.34*SR))/SR; return np.tanh(1.8*np.sin(2*np.pi*(46*u+ (150/38)*(1-np.exp(-u*38))))*np.exp(-u*8))*a
def hat(): n=int(.05*SR); return flt(R.randn(n)*np.exp(-np.arange(n)/500),7000)*.6
def snare(): n=int(.26*SR); u=np.arange(n)/SR; return flt(R.randn(n)*np.exp(-u*17),900,9000)*.8+np.sin(2*np.pi*185*u)*np.exp(-u*24)*.8
def drum(p=1.,a=1.): u=np.arange(int(.30*SR))/SR; f=150*p; return np.tanh((np.sin(2*np.pi*(f*u+(f*.42/9)*(1-np.exp(-u*9))))*np.exp(-u*11)+flt(R.randn(len(u)),700,3000)*np.exp(-u*90)*.35)*1.6)*a   # talking-drum bend
def bell(): u=np.arange(int(.12*SR))/SR; return (np.sin(2*np.pi*823*u)+.6*np.sin(2*np.pi*1236*u))*np.exp(-u*32)*.5
root=[28,28,28,28,31,31,26,26]; pat=[0,0,12,0,0,10,0,12,0,0,15,0,12,0,10,7]; C={}
clave={0,3,6,10,12}; talk={2:1.,3:1.25,7:.84,10:1.,11:1.5,14:1.12}
for i in range(int(round(go/S16))):
    at=i*S16; bar=int(at//(4*B)); m=root[bar%8]+pat[i%16]; soft=hu<=at<fr or fo<=at<fo+1.4; key=(m,i%4==0,soft)
    if key not in C: C[key]=tone(m,S16*1.5,(1400 if i%4 else 2300)*(.55 if soft else 1.))
    put('score',C[key],at,-9)
    if i%4==0 and not soft: put('score',kick(),at,-3); k0=int(at*SR); n=int(.22*SR); duck[k0:k0+n]=np.minimum(duck[k0:k0+n],np.linspace(.35,1,len(duck[k0:k0+n])))
    if i%8==4 and at>w-.01 and not soft: put('score',snare(),at,-9,.05)
    if i%16 in clave: put('score',bell(),at,-19,.35)
    if i%16 in talk and at>w-.01: put('score',drum(talk[i%16]),at,-9,-.3)
    if at>w-.01: put('score',hat(),at,-20 if i%2 else -25,.3*(-1)**i)
for i in range(int(1.15/(B/2))): put('score',drum(.6+.03*i),go+i*B/2,-8,0)     # drums only, under the dying lamps
for a,db in ((0,-5),(w,-9),(rm+.655,-7),(ca+.20,-4)): put('score',flt(L('c_trailerhit/697057',0,2.4),35),a,db)
put('score',D.riser(1.4),fo+1.45-1.4,-13); put('score',D.riser(1.4),OFF-1.4,-11)
u=np.arange(int((z-BK)*SR))/SR; pad=sum(np.sin(2*np.pi*note(m)*u*(1+.0015*np.sin(u*2+m))+m) for m in (28,40,47,51,59))*.15*np.minimum(1,u/.8); put('score',pad,BK,-9,0,.05,.35); P('d_sub/81148',0,1.8,BK+.10,-5,0)
stop=int(OFF*SR); tail=int(.05*SR)      # nothing from the chase survives the blackout
for k in ('engine','siren'): BUS[k][stop:stop+int(.3*SR)]*=np.linspace(1,0,int(.3*SR))[:,None]; BUS[k][stop+int(.3*SR):]=0
ir=np.exp(-np.arange(int(1.1*SR))/(.22*SR))[:,None]*flt(R.randn(int(1.1*SR),2),250,5500); ir/=np.sqrt((ir**2).sum(0))
wet=lambda x,g: x+np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)*g
mixb=wet(BUS['engine'],.16)*.50*np.minimum(1,.55+.45*duck)[:,None]+wet(BUS['fx'],.22)*.95+wet(BUS['siren'],.35)*.85+BUS['score']*.62+BUS['amb']
mixb=flt(mixb,28); fd=np.interp(t,[0,z-.12,z,z+.4],[1,1,.0,0]); mixb*=fd[:,None]; mixb=mixb[:int(z*SR)]
def master(x):
    e_=np.abs(x).max(1); n=int(.004*SR); from scipy.ndimage import maximum_filter1d,uniform_filter1d; x=np.tanh(x*.95); e_=maximum_filter1d(np.abs(x).max(1),n*2); g=np.minimum(1,.84/np.maximum(e_,1e-6)); g=uniform_filter1d(g,n*2); return x*g[:,None]
out=sys.argv[1]; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','volume=-3dB','-c:a','pcm_s24le','/tmp/pre.wav'],input=mixb.astype(np.float32).tobytes(),check=True)
import re; m=subprocess.run(['ffmpeg','-i','/tmp/pre.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1]); y=master(mixb*10**((-3-12.6-I)/20))
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',out],input=y.astype(np.float32).tobytes(),check=True); print('ok',I,{k:round(20*np.log10(np.sqrt((v**2).mean())+1e-9),1) for k,v in BUS.items()})
