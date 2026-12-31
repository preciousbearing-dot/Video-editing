"""Sound for the opening shot, made from the same car paths and the same wind that move the picture. python3 open_sound.py out.wav"""
import numpy as np,subprocess,sys,math; import open_shot as X
from scipy.signal import butter,sosfilt
SR=48000; T=X.TOTAL/24; N=int(T*SR); o=np.zeros((N+SR*4,2)); Rn=np.random.RandomState(4); t=np.arange(N)/SR; s=X.S[0]
def L(f,a=0,b=None): x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../../sound/files/'+f+'.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float); x=x[int(a*SR):int(b*SR) if b else None]; return x/(abs(x).max()+1e-9)
def F(x,lo=None,hi=None):
    if lo: x=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(2,hi,'low',fs=SR,output='sos'),x)
    return x
def put(x,at,db,pan=0,fi=.01,fo=.06):
    x=x.copy(); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); i=max(0,int(at*SR)); n=min(len(x),len(o)-i); g=10**(db/20); p=np.interp(np.arange(n),np.linspace(0,n,len(pan)),pan) if hasattr(pan,'__len__') else pan; o[i:i+n,0]+=x[:n]*g*np.cos((p+1)*math.pi/4); o[i:i+n,1]+=x[:n]*g*np.sin((p+1)*math.pi/4)
k=np.linspace(0,T,400); C=s['cars']; cam=[s['cam'](u) for u in k]
def geo(n):
    """distance, doppler and left-right position of a car as the camera hears it"""
    d=[];p=[]
    for u,c in zip(k,cam): q=C[n]['p'](u); v=(q[0]-c['p'][0],q[1]-c['p'][1]); f=(c['q'][0]-c['p'][0],c['q'][1]-c['p'][1]); d.append(math.hypot(*v)+.5); p.append(max(-.9,min(.9,(v[0]*f[1]-v[1]*f[0])/(math.hypot(*v)*math.hypot(*f)+1e-6))))
    d=np.array(d); return np.interp(t,k,d),np.interp(t,k,1-np.gradient(d,k)/343),np.array(p)
away=np.clip(1-np.interp(t,k,[X.fly(u) for u in k])*1.35,0,1)     # the street stays behind when the camera leaves
# --- the calm: warm night, insects, small generator behind, fire, far voices
bed=np.tile(L('c_city/761486',2,40),1)[:N]; put(F(bed,120,3500),0,-23); 
cr=np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*27*t)>.2)*(np.sin(2*np.pi*1.9*t+1)>0)*.5+np.sin(2*np.pi*5150*t)*(np.sin(2*np.pi*33*t)>.3)*(np.sin(2*np.pi*1.3*t)>.1)*.4; put(F(cr,3000,8000)*away,0,-43,.4)
ph=np.cumsum(47+1.2*np.sin(2*np.pi*.7*t))/SR; gen=((ph%1)<.18)*1.-.18; put(F(gen+Rn.randn(N)*.15,60,900)*away,0,-31,-.55)
fire=F(Rn.randn(N),1800,9000)*.10
for _ in range(150): i=Rn.randint(0,N-900); fire[i:i+700]+=Rn.randn(700)*np.exp(-np.arange(700)/90)*Rn.rand()*.9
put(F(fire,900,9000)*away,0,-24,-.45)
q=np.cumsum(21+4*np.clip((t-3.9)*2,0,1)*np.exp(-np.maximum(0,t-3.9)))/SR; kk=np.exp(-(q%1)*9)*np.sin(2*np.pi*95*(q%1)/21*3); put(F(kk+Rn.randn(N)*np.exp(-(q%1)*12)*.35,70,2600)*away,0,-25,.45)     # keke idling
# --- the cars
raw=np.concatenate([L('d_ferrari/113188',3,9),L('d_ferrari/113188',10,18)]*2); d,dop,p=geo('hero'); acc=1+.10*np.clip((t-X.PASS)*1.6,0,1); pos=np.cumsum((1.20*acc)*dop); e=np.interp(pos%(len(raw)-2),np.arange(len(raw)),raw); far=np.clip(1-d/170,0,1); g=np.clip(7/d,0,1.25)
lowpassed=F(e,60,900); near=np.clip(22/d,0,1); put((lowpassed*(1-near)+F(e,70,9000)*near)*g*np.clip(t/1.2,0,1),0,2,p)
put(F(np.tile(L('d_wetroad/399822',4,30),1)[:N],250,9000)*np.clip(8/d,0,1.3),0,-5,p)
i=int(np.argmin(d)); tp=i/SR; put(L('d_whoosh/877977')[:int(1.6*SR)],tp-.62,-5,p[-1]*0+.3); sb=np.sin(2*np.pi*np.cumsum(np.linspace(78,30,int(.9*SR)))/SR)*np.exp(-np.arange(int(.9*SR))/SR*4.2); put(sb,tp-.05,-7)
for n,db,off,f in (('cop1',-9,3.,'c_siren/70936'),('cop2',-12,9.,'c_siren/70939')):
    d2,do2,p2=geo(n); si=L(f,off,off+12); ps=np.cumsum(do2); x=np.interp(ps%(len(si)-2),np.arange(len(si)),si); nr=np.clip(25/d2,0,1); put((F(x,300,1300)*(1-nr)*1.2+F(x,300,6500)*nr)*np.clip(12/d2,.05,1)*np.clip(t/2,0,1),0,db,p2); put(F(np.tile(L('d_wetroad/399822',12,34),1)[:N],250,8000)*np.clip(8/d2,0,1.2),0,-9,p2)
    e2=np.interp((np.cumsum(.86*do2)+SR*2)%(len(raw)-2),np.arange(len(raw)),raw); put(F(e2,60,3500)*np.clip(7/d2,0,1),0,-7,p2)
d3,_,_=geo('cop1'); t3=int(np.argmin(d3[:int((X.OFF+.2)*SR)]))/SR
# --- the blast: pressure thump, air torn open, then the gust hits the microphone and everything loose rattles
def blast(at,g,pan):
    n=int(.5*SR); u=np.arange(n)/SR; th=np.sin(2*np.pi*np.cumsum(34+62*np.exp(-u*16))/SR)*np.exp(-u*7.5); wh=F(Rn.randn(n),60,520)*np.exp(-u*11)*np.minimum(1,u/.012); put(np.tanh(th*2.6)+.55*wh,at-.03,-2+g,pan*.4,.004,.1)
    n=int(1.0*SR); u=np.arange(n)/SR; x=Rn.randn(n); e=np.exp(-((u-.42)/np.where(u<.42,.17,.24))**2); hi=F(x,1300,8500)*np.exp(-np.maximum(0,u-.36)*8); md=F(x,350,1900); put((hi*.55+md*1.05)*e,at-.42,-2+g,np.linspace(-.5,.8,20)*1.)
    n=int(2.3*SR); u=np.arange(n)/SR; e=np.minimum(1,u/.10)*np.exp(-np.maximum(0,u-.18)*1.25); am=.62+.38*np.sin(2*np.pi*np.cumsum(8.5+3*np.sin(2*np.pi*.9*u))/SR); gst=F(Rn.randn(n),110,1500)*e*am; gst2=F(Rn.randn(n),110,1500)*e*am[::-1]; put(gst,at+.06,5+g,-.55,.02,.4); put(gst2,at+.09,5+g,.55,.02,.4)
    bf=F(Rn.randn(n),18,95); bf=np.tanh(bf/bf.std()*1.5)*e**1.4*(am>.45); put(bf,at+.10,-2+g,0,.03,.4)                 # wind thumping on a bare microphone
    for i in range(26): m=int(R_(.03,.09)*SR); v=np.arange(m)/SR; f=R_(900,4200); put((np.sin(2*np.pi*f*v)+.6*np.sin(2*np.pi*f*1.51*v))*np.exp(-v*R_(50,110)),at+.12+abs(Rn.randn())*.42,-25+g+R_(-5,3),R_(-.8,.4),.001,.01)     # skewers, bulbs, loose zinc
R_=Rn.uniform; blast(tp,0,.3); blast(t3,-3.5,.3)
# --- water off the kerb, then the air arriving
put(F(L('d_splash/469608'),200,9000),tp-.42,-7,.35); put(F(L('d_splash/316744'),200,9000),t3-.35,-9,.35); put(L('d_whoosh/877977')[:int(1.6*SR)],t3-.62,-5,.3); put(sb*.8,t3-.05,-8)
air=np.interp(t,k,[X.fly(u)*min(1,X.P(u)[2]/5) for u in k]); put(F(Rn.randn(N),120,900)*air*(.7+.3*np.sin(2*np.pi*.8*t)),0,-24); put(F(L('d_wind/565140',20,20+T+.5)[:N],90,1200)*air,0,-10)     # drone: rushing air, no propeller toy noise

w=np.interp(t,k,[math.hypot(*(lambda v:(v[0]+.7,v[1]-.25))(X.W.at(X.CX,X.CY,1.1,u)[:2]))*(1-X.fly(u)) for u in k]); gu=L('d_wind/565140',6,6+T+.5)[:N]; put((F(gu,90,1400)*.9+F(Rn.randn(N),200,1100)*.16)*np.clip(w/8,0,1.2),0,-5)
rus=np.zeros(N); rate=np.interp(t,k,np.clip((np.array([math.hypot(*X.W.at(9,24,.3,u)[:2])*(1-X.fly(u)) for u in k])-2)/6,0,1))
for _ in range(900):     # nylon and paper crackling in the gust
    i=Rn.randint(0,N-2600)
    if Rn.rand()<rate[i]: n=Rn.randint(300,2500); rus[i:i+n]+=Rn.randn(n)*np.exp(-np.arange(n)/(n/4))*Rn.rand()
put(F(rus,1700,11000),0,-22,-.2)
o=o[:N]; ev=np.sqrt(np.convolve((o**2).mean(1),np.ones(9600)/9600,'same'))+1e-6; o*=((ev/ev.max())**-.26)[:,None]     # quiet street stays audible on a phone, the pass still hits hard
o/=abs(o).max(); o=np.tanh(o*1.9); o*=.84/abs(o).max(); o[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None]; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',sys.argv[1]],input=o.astype(np.float32).tobytes(),check=True)
if __name__=='__main__': print('pass heard at',round(tp,2),'loudness each half second',[round(20*np.log10(np.sqrt((o[int(a*SR):int((a+.5)*SR)]**2).mean())+1e-6)) for a in np.arange(0,T-.5,.5)])
