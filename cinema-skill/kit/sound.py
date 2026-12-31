"""Everything you hear, timed from the same shot list as the picture. Real recordings (Freesound, CC0) + engine and score made here."""
import numpy as np, subprocess, sys, os
import shots as X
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
w,q,f,r_,d,s_,b,j,l,e,z=[T0[k] for k in('weave','wheel','front','ram','drone','drift','run','jump','land','edge','end')]
# ---- hero engine: firing pulses at the right pitch plus a real exhaust recording bent to the same revs
rv=env((0,.50),(.78,.98),(.80,.70),(w-.01,.80),(w,.62),(w+.75,.95),(w+.78,.66),(q,.85),(q+.6,1.0),(q+.63,.72),(f,.78),(f+.9,1.0),(f+.93,.70),(r_,.86),(r_+.55,.95),(r_+.62,.78),(d,.80),(d+.9,1.0),(d+.93,.72),(s_,.98),(s_+.25,.55),(s_+.7,.92),(s_+1.0,.84),(s_+1.5,1.0),(b,.72),(b+1.0,.97),(b+1.03,.80),(j,.94),(j+.27,1.0),(j+.55,.62),(l-.1,.50),(l,.60),(l+.44,.72),(l+.47,.55),(e,.9),(e+.6,.95),(z,.75))
lv=env((0,.30),(.72,1),(.9,.8),(1.5,.28),(w,.9),(q,1.),(f,.85),(r_,.85),(d-.01,.85),(d,.42),(s_-.01,.42),(s_,.30),(s_+1.5,1.05),(b-.01,.6),(b,1.),(j,.95),(j+.28,.8),(j+.7,.18),(l-.2,.16),(l,.5),(l+.8,1.),(e-.01,.6),(e,.22),(z,.05))
dop=env((0,1.06),(.74,1.06),(.90,.90),(w-.001,.88),(w,1),(s_+1.45,1.05),(s_+1.65,.92),(b-.001,.92),(b,1),(l+.75,1.05),(l+.95,.9),(e-.001,.9),(e,.92),(z,.88))
hz=62+215*rv*dop; ph=2*np.pi*np.cumsum(hz)/SR; jit=np.interp(t,np.arange(0,t[-1]+.01,.006),R.randn(int((t[-1]+.01)/.006)+1)); eng=0
for k,a in((.5,.55),(1,1.),(1.5,.45),(2,.75),(2.5,.25),(3,.5),(4,.36),(5,.22),(6,.18),(8,.10),(10,.07)): eng=eng+a*np.sin(ph*k+.7*k+.10*jit*k**.5)
eng=np.tanh(eng*(.9+.5*rv)*(1+.10*jit)); eng=flt(eng,45,5200)
x=np.concatenate([L('d_ferrari/113188',3.0,9.0),L('d_ferrari/113188',10.0,18.0)]*4); pos=np.cumsum(.75+.85*rv*dop)*1.0; real=np.interp(pos%(len(x)-2),np.arange(len(x)),x); real=flt(real,70); m=np.sqrt(fftconvolve(real**2,np.ones(9600)/9600,'same'))+.04; real/=m*3.2
eng=(eng*.40+real*.95)*lv; pn=env((0,.1),(.72,.2),(.95,-.1),(w,0),(s_,-.5),(s_+1.45,-.1),(s_+1.7,.7),(b-.001,.8),(b,0),(l,0),(l+.9,.3),(e,.1))
BUS['engine'][:,0]+=eng*np.cos((pn+1)*np.pi/4); BUS['engine'][:,1]+=eng*np.sin((pn+1)*np.pi/4)
for g in (w+.76,q+.61,f+.91,d+.91,b+1.01): put('engine',flt(R.randn(int(.12*SR))*np.exp(-np.arange(int(.12*SR))/900),90,2600)*.6,g,-9) # exhaust crack on each gear change
# ---- interceptors
def cops(a,bb,db,pan=0,rate=1.,src='c_siren/70936',off=1.0,hi=6500): put('siren',flt(L(src,off,off+(bb-a)*rate+.2,rate)[:int((bb-a)*SR)],300,hi),a,db,pan,.05,.08)
cops(0,1.2,-19,.1,1.03); cops(1.2,w,-10,[.3,-.5],.93,off=4); cops(w,q,-20,-.2,off=6); cops(q,f,-15,-.4,off=8); cops(f,r_,-13,[-.3,.4],off=9.2); cops(r_,d,-10,[-.5,-.2],off=12); cops(d,s_,-17,.1,1.,'c_siren_pass/165166',14.0); cops(s_,b,-16,[-.7,-.3],off=16); cops(b,j,-18,0,off=19); cops(j,j+1.2,-22,-.1,.97,off=21,hi=2200); cops(e,z+.3,-13,[-.4,.1],.96,'c_siren/70939',5.)
# ---- passes, water, metal
P=lambda f,a,b_,at,db,pan,rate=1.: put('fx',L(f,a,b_,rate),at,db,pan)
P('d_wind/517738',2.6,4.6,.80-1.05,-3,[-.2,.7],1.); P('d_passby/462862',1.6,3.8,1.28-.75,-6,[.1,-.8],1.15); P('d_passby/637718',1.6,3.6,1.60-.6,-9,[.6,-.4],1.2)
P('d_passby/462862',1.4,3.6,w+.76-.62,-6,[.1,.9],1.3); P('d_horn/371833',.0,1.2,w+.62,-15,[.1,.9],.95); P('d_passby/462862',1.4,3.4,f+.62-.5,-6,[.8,-.2],1.35); P('c_truckhorn/451697',.2,1.5,f+1.0,-19,[.3,.9],.94); P('d_horn/83465',.0,1.,d+.75,-20,.4,1.05)
for a,bb,db in ((0,s_,-15),(s_,j+.25,-15),(l+.47,z,-19)): n=int((bb-a)*SR); u=np.tile(L('d_wetroad/399822',4,30),2)[:n]; put('fx',flt(u,500)*.5+flt(R.randn(n)*.25,1200,7000),a,db,0,.02,.05)
P('d_splash/316744',.0,1.4,.72,-9,.4,1.1); P('d_splash/442773',.0,1.4,w+1.25,-15,.4,1.2); P('d_splash/469608',.0,1.2,q+.35,-13,.3,1.1)
h=r_+.52; P('c_crash/592388',.0,1.6,h-.03,-1,[.1,-.2]); P('d_impact/381582',.0,.8,h,-3,0,.8); P('d_scrape/328526',.5,1.2,h+.05,-13,[.1,-.4],1.5)
P('d_sub/81147',.0,1.6,h,-5,0)
P('c_skid/71740',2.75,5.3,s_+.10,-8,[-.6,.6]); P('c_skid/271337',.0,1.2,s_+1.2,-12,[-.5,.0],1.05); P('d_wind/517738',2.6,4.6,s_+1.57-1.05,-4,[-.5,.9],1.05)
g=b+.80; P('d_wood/66772',.0,1.4,g-.02,-1,0,1.05); P('d_wood/520720',.0,1.6,g,-5,.2,1.2); P('d_impact/381589',.0,.7,g,-6,-.2,1.1); P('d_sub/81148',.0,1.4,g,-9,0)
for k in range(int((j-b)/.5)+1): # bridge alarm bell
    n=int(.45*SR); u=np.arange(n)/SR; put('fx',(np.sin(2*np.pi*1180*u)+.6*np.sin(2*np.pi*2790*u)+.3*np.sin(2*np.pi*4100*u))*np.exp(-u*7)*.5,b+k*.5+.05,-21,.35*(-1)**k)
# ---- the jump: the world goes quiet
lau=j+.31; P('d_impact/381583',.0,.7,lau-.02,-7,0,.8); n=int((l-lau)*SR); u=np.linspace(0,1,n); wind=flt(R.randn(n),250,1500)*(.25+.75*np.sin(np.pi*u)**2); put('fx',wind*.55,lau,-11,[-.3,.4],.25,.2)
for a in (lau+.35,lau+1.18,lau+2.0): put('score',flt(L('c_heartbeat/877805',0,.8),30,300)*1.3,a,-2)
put('fx',flt(R.randn(int(.75*SR)),200,2600)*np.hanning(int(.75*SR))**2,j+2.80-.37,-3,[-.2,.6]) # passes over the lens
P('d_whoosh/877977',.0,1.6,j+2.35,-7,[0,.4])
h=l+.475; P('c_crash/237375',.0,1.2,h-.02,-2,0,.95); P('d_impact/381584',.0,.8,h,-1,0,.62); P('d_scrape/328529',.3,1.0,h+.03,-11,[0,.3],1.7); P('d_sub/81144',.0,2.0,h,-1,0); P('d_wind/517738',2.6,4.6,l+.90-1.05,-6,[0,.7],1.05)
P('c_skid/71740',3.2,5.2,e-.02,-7,[-.4,-.1]); P('c_skid/76805',2.9,4.0,e+.45,-3,[.7,.4],.95)
put('amb',np.tile(L('c_city/761486',2,40),1)[:N],0,-27); put('amb',flt(L('d_wind/565140',5,30),80,900),j,-24)
# ---- score at 144 BPM, cut to the picture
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
root=[29,29,29,29,32,32,27,27]; pat=[0,0,12,0,0,12,0,10,0,0,12,0,15,12,10,0]; C={}
def seq(a,bb,full):
    for i in range(int(round(a/S16)),int(round(bb/S16))):
        at=i*S16; bar=int(at//(4*B)); m=root[bar%8]+pat[i%16]; o=.55+.45*min(1,(at-a)/2) if not full else 1.; key=(m,i%4==0,round(o,1))
        if key not in C: C[key]=tone(m,S16*1.5,(1500 if i%4 else 2400)*o)
        put('score',C[key],at,-9)
        if i%4==0: put('score',kick(),at,-3); k0=int(at*SR); n=int(.22*SR); duck[k0:k0+n]=np.minimum(duck[k0:k0+n],np.linspace(.35,1,len(duck[k0:k0+n])))
        if i%8==4 and at>w-.01: put('score',snare(),at,-9,.05)
        if at>w-.01: put('score',hat(),at,-19 if i%2 else -24,.3*(-1)**i)
seq(0,j,False); seq(h if False else round((l+.475)/S16)*S16,e+B*2,True)
for a,db in ((0,-5),(l+.475,-2),(e+1.4,-3)): put('score',flt(L('c_trailerhit/697057',0,2.4),35),a,db)
u=np.arange(int(1.4*SR))/SR; put('score',flt(R.randn(len(u)),600,9000)*(u/1.4)**3*.8,j+.31-1.4,-9) # riser into the leap
u=np.arange(int((l+.475-lau)*SR))/SR; pad=sum(np.sin(2*np.pi*note(m)*u*(1+.002*np.sin(u*3+m))+m) for m in (41,48,53,56,60))*.16*np.minimum(1,u/1.2)*(1+.5*u/u[-1]); put('score',pad,lau,-8,0,.1,.02)
u=np.arange(int(.9*SR))/SR; put('score',flt(R.randn(len(u)),900,12000)*(u/.9)**4*.9,l+.475-.9,-6,0,.01,.004)
# ---- space, balance, master
ir=np.exp(-np.arange(int(1.1*SR))/(.22*SR))[:,None]*flt(R.randn(int(1.1*SR),2),250,5500); ir/=np.sqrt((ir**2).sum(0))
wet=lambda x,g: x+np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)*g
BUS['score']*=1; mixb=wet(BUS['engine'],.16)*.50*np.minimum(1,.55+.45*duck)[:,None]+wet(BUS['fx'],.22)*.95+wet(BUS['siren'],.35)*.85+BUS['score']*.62+BUS['amb']
mixb=flt(mixb,28); fd=np.interp(t,[0,z-.35,z,z+.4],[1,1,.0,0]); mixb*=fd[:,None]; mixb=mixb[:int(z*SR)]
def master(x):
    e_=np.abs(x).max(1); n=int(.004*SR); from scipy.ndimage import maximum_filter1d,uniform_filter1d; x=np.tanh(x*.95); e_=maximum_filter1d(np.abs(x).max(1),n*2); g=np.minimum(1,.84/np.maximum(e_,1e-6)); g=uniform_filter1d(g,n*2); return x*g[:,None]
out=sys.argv[1]; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','volume=-3dB','-c:a','pcm_s24le','/tmp/pre.wav'],input=mixb.astype(np.float32).tobytes(),check=True)
import re; m=subprocess.run(['ffmpeg','-i','/tmp/pre.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1]); y=master(mixb*10**((-3-12.6-I)/20))
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',out],input=y.astype(np.float32).tobytes(),check=True); print('ok',I,{k:round(20*np.log10(np.sqrt((v**2).mean())+1e-9),1) for k,v in BUS.items()})
