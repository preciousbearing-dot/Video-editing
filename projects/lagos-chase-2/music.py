"""Our own track, made only from maths: 148 BPM, D minor, 31 bars, cut to the film. No samples, no borrowed melody. python3 music.py out.wav [from_bar to_bar]"""
import numpy as np, sys, subprocess, math
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; BPM=148.; ST=60/BPM/4; BAR=16*ST; NB=31; N=int((NB*BAR+3)*SR); Rn=np.random.RandomState(8)
def F(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(o,min(hi,SR*.45),'low',fs=SR,output='sos'),x)
    return x
def bp(x,f,q=6): return sosfilt(butter(1,[f*(1-.5/q),f*(1+.5/q)],'band',fs=SR,output='sos'),x)
T=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
class Tr:
    """one track with its own stereo buffer"""
    def __init__(s): s.b=np.zeros((N,2))
    def put(s,x,step,g=1.,pan=0.):
        i=int(step*ST*SR); 
        if i<0 or i>=N: return
        n=min(len(x),N-i); a=(pan+1)*math.pi/4; s.b[i:i+n,0]+=x[:n]*g*math.cos(a)*1.41; s.b[i:i+n,1]+=x[:n]*g*math.sin(a)*1.41
# ---------------- instruments
def kick():
    t=T(.34); f=48+150*np.exp(-t*38)+420*np.exp(-t*260); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8.5); return np.tanh(x*2.4)*.9+F(Rn.randn(len(t)),2500)*np.exp(-t*420)*.25
def clap():
    t=T(.24); e=sum(np.exp(-np.maximum(0,t-d)*190)*(t>=d) for d in(0,.011,.023))+1.1*np.exp(-np.maximum(0,t-.031)*24)*(t>=.031); return bp(Rn.randn(len(t)),1500,1.3)*e*1.7+F(Rn.randn(len(t)),4500)*e*.16
def rim(p=1.): t=T(.09); return (np.sin(2*np.pi*1720*p*t)*np.exp(-t*85)+np.sin(2*np.pi*640*p*t)*np.exp(-t*60)*.7+bp(Rn.randn(len(t)),2600,2)*np.exp(-t*120))*.8
def shaker(a): t=T(.075); e=np.minimum(t/.012,1)*np.exp(-np.maximum(0,t-.012)*(62 if a<.8 else 38)); return F(Rn.randn(len(t)),5200,13500)*e*a
def hat(): t=T(.20); x=sum(np.sign(np.sin(2*np.pi*f*t)) for f in(3170,4210,5430,6790,8120)); return F(x,7200)*np.exp(-t*17)*.16
def log(m,d=.42,sl=0.):
    """log drum: a hollow wooden thump that sings the bass line"""
    t=T(d); f=hz(m)*(1+.9*np.exp(-t*46)+.05*np.exp(-t*9))*2**(sl/12*np.clip(t/d,0,1)); p=2*np.pi*np.cumsum(f)/SR; x=np.sin(p+1.7*np.exp(-t*13)*np.sin(p*2.01)); e=np.exp(-t*4.6)*np.minimum(1,(d-t)*60); return np.tanh((x+.30*np.sin(p*.5))*e*2.5)*.72+bp(Rn.randn(len(t)),900,2)*np.exp(-t*150)*.6
def talk(f0,f1,d=.26,hit=1.):
    """talking drum: squeezed while it rings, so the pitch bends like speech"""
    t=T(d+.08); u=np.clip(t/d,0,1); f=f0+(f1-f0)*(u*u*(3-2*u)); p=2*np.pi*np.cumsum(f)/SR; x=np.sin(p)+.45*np.sin(p*1.59)*np.exp(-t*22)+.22*np.sin(p*2.14)*np.exp(-t*30); return (x*np.exp(-t*8.5)+bp(Rn.randn(len(t)),1100,1.5)*np.exp(-t*170)*1.1)*hit*.8
def conga(f,o=1.): t=T(.22); ff=f*(1+.16*np.exp(-t*60)); return (np.sin(2*np.pi*np.cumsum(ff)/SR)*np.exp(-t*(13 if o else 34))+bp(Rn.randn(len(t)),1900,1.4)*np.exp(-t*130)*.8)*.7
def saw(f): 
    p=np.cumsum(f)/SR; return 2*(p%1)-1
def lead(ns,g=.05):
    """siren-like lead: notes (start,length,midi) joined by slides"""
    L=max(a+l for a,l,_ in ns)+1; n=int(L*ST*SR); m=np.zeros(n); e=np.zeros(n); last=ns[0][2]
    for a,l,k in ns: i,j=int(a*ST*SR),int((a+l)*ST*SR); m[i:]=k; tt=np.arange(j-i)/SR; e[i:j]=np.minimum(1,tt/.008)*np.minimum(1,(j-i-np.arange(j-i))/(.025*SR))*(.72+.28*np.exp(-tt*7))
    w=int(g*SR); m=np.convolve(np.r_[np.full(w,m[0]),m],np.ones(w)/w)[w:w+n]; t=np.arange(n)/SR; f=hz(m+.16*np.sin(2*np.pi*6.1*t)); x=sum(saw(f*d) for d in(.994,1.,1.007))/3+.35*np.sign(np.sin(2*np.pi*np.cumsum(f*.5)/SR)); return np.tanh(F(x,260,4200)*1.7)*e*.5
def stab(ms,d=.16):
    t=T(d+.1); x=sum(saw(np.full(len(t),hz(m)*q)) for m in ms for q in(.996,1.004))/len(ms); e=np.minimum(1,t/.004)*np.exp(-t*15); return F(x,300,900+4200*1)*e*.6
def shout(m,d=.30,v='e'):
    """a small crowd shouting, made from many throats with vowel shapes"""
    t=T(d); o=0
    for k in range(9):
        r=np.random.RandomState(k+int(m)); f=hz(m+r.uniform(-1.6,1.6)-(12 if k%3==0 else 0))*(1+.10*np.exp(-t*14)-.10*(t/d)**2)*(1+.012*np.sin(2*np.pi*r.uniform(5,7)*t+k)); s_=saw(f)+.25*r.randn(len(t)); fm=((560,1900,2600) if v=='e' else (420,820,2500)); q=r.uniform(.94,1.07); x=bp(s_,fm[0]*q,5)+.75*bp(s_,fm[1]*q,8)+.35*bp(s_,fm[2]*q,8); dl=int(r.uniform(0,.018)*SR); o=o+np.r_[np.zeros(dl),x][:len(t)]
    return o*np.minimum(1,t/.014)*np.minimum(1,(d-t)/.07)*.55
def riser(st):
    t=T(st*ST); u=t/t[-1]; return (F(Rn.randn(len(t)),700)*u**2.2*.35+saw(hz(50+24*u))*u**2*.10)
def boom(): t=T(1.8); return np.tanh(np.sin(2*np.pi*np.cumsum(34+60*np.exp(-t*7))/SR)*np.exp(-t*2.1)*1.8)*.9+F(Rn.randn(len(t)),None,700)*np.exp(-t*6)*.25
# ---------------- the parts
K=kick(); C=clap(); H=hat(); tr={k:Tr() for k in('kick','drums','shak','log','talk','lead','stab','voice','fx')}; sw=lambda s:s+(.13 if s%2 else 0)
LOGA=[(0,38),(3,38),(6,41),(10,36),(13,33)]; LOGB=[(0,38),(3,45),(6,43),(8,41),(11,36),(14,38)]; LOGC=[(0,34),(3,34),(6,38),(10,41),(12,40),(14,36)]; LOGD=[(0,31),(3,31),(6,34),(9,36),(11,33),(13,33),(15,36)]
RIFF1=[(0,2,74),(2,1,77),(3,3,76),(6,2,72),(8,2,74),(10,1,69),(11,3,72),(14,2,70)]; RIFF2=[(0,3,81),(3,3,79),(6,2,77),(8,3,76),(11,2,77),(13,3,74)]; WAIL=[(0,6,74),(6,6,81),(12,4,77)]
def beat(b,kick_=1,clap_=1,sh=1,lg=None,cg=1,open_=1,g=1.):
    o=b*16
    if kick_: [tr['kick'].put(K,o+s,.95*g) for s in(0,4,8,12)]
    if clap_: [tr['drums'].put(C,o+s,.50*g*q,.05) for s,q in((3,.8),(6,.75),(12,1.),(10,.45))]; [tr['drums'].put(rim(p),o+sw(s),.30*g,-.35) for s,p in((1,1.),(3,1.12),(7,1.),(9,1.12),(11,1.),(14,1.2),(15,1.))]
    if sh: [tr['shak'].put(shaker(1. if s%4==2 else .62 if s%2==0 else .42),o+sw(s)+Rn.uniform(-.03,.03),.52*g,.38) for s in range(16)]
    if open_: [tr['shak'].put(H,o+s,.50*g,-.25) for s in(2,6,10,14)]
    if cg: [tr['drums'].put(conga(f,q),o+sw(s),.34*g,p) for s,f,q,p in((0,196,0,.5),(2,262,1,.55),(5,196,1,.5),(7,262,0,.55),(8,330,1,-.5),(11,262,1,.55),(13,196,1,.5),(15,330,0,-.5))]
    if lg: [tr['log'].put(log(m,.40 if i<len(lg)-1 else .5,-2 if (b%2 and i==len(lg)-1) else 0),o+s,.80*g) for i,(s,m) in enumerate(lg)]
def talkfill(b,s0=8): [tr['talk'].put(talk(a,c,d),b*16+s0+s,.62,p) for s,a,c,d,p in((0,170,250,.16,-.2),(1.5,250,190,.14,.2),(3,170,320,.24,-.2),(5,300,210,.16,.2),(6,210,360,.26,0))]
def say(b): [tr['talk'].put(talk(a,c,d),b*16+s,.55,.15) for s,a,c,d in((0,200,205,.14),(2,205,300,.2),(4,280,180,.22),(7,180,240,.14),(9,240,330,.2),(12,300,170,.3))]
def arrange():
    # radio at the suya stand: the same tune, small and far (bars 0-2), then the world opens on bar 3
    for b in(0,1,2): beat(b,lg=LOGA if b%2==0 else LOGB,cg=1); tr['lead'].put(lead(RIFF1),b*16,.42)
    tr['fx'].put(riser(14),2*16+2,.9); tr['fx'].put(boom(),3*16,1.)
    for b in(3,4,5): beat(b,lg=[LOGA,LOGB,LOGC][b-3]); b>3 and tr['stab'].put(stab((62,65,69)),b*16+6,.5)
    tr['voice'].put(shout(62),3*16,.8); talkfill(5)
    # weave (6,7): riff arrives
    for b in(6,7): beat(b,lg=LOGA if b==6 else LOGD); tr['lead'].put(lead(RIFF1 if b==6 else RIFF2),b*16,.50); [tr['voice'].put(shout(62+3*(b-6)),b*16+s,.55,p) for s,p in((4,-.4),(12,.4))]
    # gap (8,9): everything holds its breath as he squeezes through, then slams back
    beat(8,lg=LOGA[:3],open_=0); tr['fx'].put(riser(9),8*16+3,.7); g=(1.22+77.8*0)/ST; hit=8*16+12; tr['fx'].put(boom(),hit,.9); tr['voice'].put(shout(67,.42),hit,.95); beat(9,lg=LOGC); say(9); tr['lead'].put(lead(WAIL),9*16,.30)
    # hunt (10,11): half-empty, drum talks, sub pulses like rotor
    for b in(10,11): beat(b,clap_=b==11,lg=LOGD if b==11 else LOGC,cg=1,open_=0); say(b); [tr['stab'].put(stab((57,62,65)),b*16+s,.36,q) for s,q in((3,-.5),(6,.5),(11,-.5))]
    # front (12,13), ramps (14,15): full power, lead answers crowd
    for b in(12,13,14,15): beat(b,lg=(LOGA,LOGB,LOGC,LOGD)[b-12]); tr['lead'].put(lead(RIFF1 if b%2==0 else RIFF2),b*16,.52); tr['stab'].put(stab((62,65,69)),b*16+6,.42,.4); tr['stab'].put(stab((60,64,67)),b*16+14,.38,-.4); [tr['voice'].put(shout(62 if b<14 else 65,v='e' if b%2 else 'o'),b*16+s,.55,p) for s,p in((4,-.4),(12,.4))]
    talkfill(13); talkfill(15)
    # driver (16,17): heard from inside the car (filtered later)
    for b in(16,17): beat(b,lg=LOGA if b==16 else LOGB); tr['lead'].put(lead(RIFF1),b*16,.45)
    # ram (18,19,20): drums and fists
    for b in(18,19,20): beat(b,lg=LOGD if b!=19 else LOGC); say(b); [tr['log'].put(log(26,.5),b*16+s,.55) for s in(0,8)]; tr['lead'].put(lead(WAIL),b*16,.34)
    [tr['kick'].put(K,20*16+s,.8) for s in(10,13,14,15)]
    # lagoon (21): floats. found (22,23): climbs. caught (24): last bar
    [tr['stab'].put(np.r_[stab((62,65,69),.9)],21*16+s,.55,p) for s,p in((0,-.3),(6,.3),(11,0))]; say(21); beat(21,kick_=0,clap_=0,cg=0,lg=LOGA[:2],open_=0)
    for b in(22,23): beat(b,lg=LOGC if b==22 else LOGD); tr['lead'].put(lead(RIFF2),b*16,.5); [tr['voice'].put(shout(62+s//4+(b-22)*3),b*16+s,.5,(-.4,.4)[(s//4)%2]) for s in(0,4,8,12)]
    tr['fx'].put(riser(16),23*16,1.); tr['fx'].put(boom(),24*16,1.); beat(24,lg=LOGA); tr['voice'].put(shout(69,.5),24*16,1.); talkfill(24,8)
    # gone (25): one bar more, then it is cut dead with the light at 1.46 s. After that only one low note under the keke
    beat(25,lg=LOGA[:4],open_=0)
arrange()
# ---------------- mix
def rev(x,d,w,lo=350,hi=6500): t=T(d); r=[F(Rn.randn(len(t)),lo,hi)*np.exp(-t*6.9/d) for _ in(0,1)]; return np.stack([fftconvolve(x[:,c],r[c])[:N] for c in(0,1)],1)*w/math.sqrt(SR*d)*4.
def echo(x,st,fb,w):
    d=int(st*ST*SR); o=np.zeros_like(x); 
    for k in range(1,5): o[d*k:]+=x[:N-d*k,::-1 if k%2 else 1]*fb**k
    return o*w
kp=np.ones(N); e=1-.72*np.exp(-np.arange(int(.22*SR))/SR*15)      # everything breathes with the kick
for b in range(26):
    for s in(0,4,8,12):
        i=int((b*16+s)*ST*SR)
        if np.abs(tr['kick'].b[i:i+400]).max()>.1: kp[i:i+len(e)]=np.minimum(kp[i:i+len(e)],e)
kp=kp[:,None]; B={k:v.b for k,v in tr.items()}; B['lead']=B['lead']+echo(B['lead'],3,.42,.8); B['stab']=B['stab']+echo(B['stab'],3,.45,.7); wet=rev(B['lead']*.5+B['stab']*.6+B['voice']*.8+B['talk']*.35+B['drums']*.25,1.3,.30)
lg=np.stack([F(B['log'][:,c],38) for c in(0,1)],1); lg=lg*.62+np.stack([F(np.tanh(lg[:,c]*3.2),240,2600) for c in(0,1)],1)*.42      # the knock that a phone speaker can play
x=B['kick']*.66+B['drums']*1.75+B['shak']*1.35+lg*(.35+.65*kp)+B['talk']*1.45+B['lead']*1.55*kp+B['stab']*1.55*kp+B['voice']*1.55+B['fx']*.62+wet*2.0*kp
bar=lambda b:int(b*BAR*SR); f2=lambda y,lo,hi:np.stack([F(y[:,c],lo,hi,3) for c in(0,1)],1)
def swap(y,a,b,z,fade=.03):
    i,j=bar(a),bar(b); n=int(fade*SR); w=np.zeros(N); w[i:j]=1; w=np.convolve(w,np.ones(n)/n,'same')[:,None]; return y*(1-w)+z*w
mono=lambda y:np.repeat(y.mean(1,keepdims=True),2,1); radio=np.tanh(f2(mono(x),480,3300)*2.2)*.13
x=swap(x,-1,3,radio,.02) if 0 else np.r_[radio[:bar(3)],x[bar(3):]]; x=swap(x,16,18,f2(x,None,620)*1.25+f2(x,None,9000)*.07)
cut=bar(25)+int(1.46*SR); x[cut:]=0; x[cut-240:cut]*=np.linspace(1,0,240)[:,None]
t=np.arange(N-bar(28.2))/SR; lo=(np.sin(2*np.pi*hz(26)*t)+.5*np.sin(2*np.pi*hz(38)*t+.3*np.sin(2*np.pi*.4*t))+.16*np.sin(2*np.pi*hz(45)*t))*np.minimum(1,t/1.6)*np.exp(-np.maximum(0,t-3.4)*1.6)*.085; x[bar(28.2):]+=lo[:,None]
def master(x):
    y=np.stack([F(x[:,c],28,17500) for c in(0,1)],1); ev=np.sqrt(np.convolve((y**2).mean(1),np.ones(2400)/2400,'same'))+1e-6; y*=np.minimum(1,(.17/ev)**.45)[:,None]; y=np.tanh(y*1.15); return y*.89/np.abs(y).max()
def make(): return master(x)[:int(NB*BAR*SR)]
if __name__=='__main__':
    y=make(); a,b=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,NB); y=y[bar(a):bar(b)].copy(); n=int(.25*SR)
    if b<NB: y[-n:]*=np.linspace(1,0,n)[:,None]
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-']+(['-b:a','256k'] if sys.argv[1].endswith('mp3') else [])+[sys.argv[1]],input=y.astype(np.float32).tobytes(),check=True)
    z=make(); print('loudness by bar',[round(20*np.log10(np.sqrt((z[bar(i):bar(i+1)]**2).mean())+1e-5)) for i in range(NB)])
    fr=np.abs(np.fft.rfft(z[bar(12):bar(14)].mean(1)))**2; fq=np.fft.rfftfreq(bar(14)-bar(12),1/SR); tot=fr.sum(); print('balance %',{n:round(100*fr[(fq>=l)&(fq<h)].sum()/tot,1) for n,l,h in(('sub',20,60),('bass',60,150),('lowmid',150,500),('mid',500,2000),('high',2000,6000),('air',6000,18000))})
