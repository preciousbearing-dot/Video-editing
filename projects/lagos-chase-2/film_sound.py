"""Effects for the whole film, no music. Every sound is placed by the same data that moves the picture: distances, speeds, contacts, the helicopter's path. python3 film_sound.py out.wav [music.wav]"""
import os,sys,subprocess,math,numpy as np; os.environ['SHOTS']='film2'
import film2 as X
from scipy.signal import butter,sosfilt
from geo import B
SR=48000; N=int(X.TOTAL/24*SR); o=np.zeros((N+SR*5,2)); Rn=np.random.RandomState(6); R_=Rn.uniform
def L(f,a=0,b=None): x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../../sound/files/'+f+'.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float); x=x[int(a*SR):int(b*SR) if b else None]; return x/(abs(x).max()+1e-9)
def F(x,lo=None,hi=None):
    if lo: x=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(2,hi,'low',fs=SR,output='sos'),x)
    return x
def put(x,at,db,pan=0,fi=.012,fo=.05):
    x=np.array(x,float); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); i=max(0,int(at*SR)); n=min(len(x),len(o)-i); g=10**(db/20); p=np.interp(np.arange(n),np.linspace(0,n,len(pan)),pan) if hasattr(pan,'__len__') else pan; o[i:i+n,0]+=x[:n]*g*np.cos((p+1)*math.pi/4); o[i:i+n,1]+=x[:n]*g*np.sin((p+1)*math.pi/4)
nse=lambda d:Rn.randn(int(d*SR)); U=lambda d:np.arange(int(d*SR))/SR
def thump(at,db,pan=0,f=62): u=U(.5); put(np.tanh(np.sin(2*np.pi*np.cumsum(32+f*np.exp(-u*16))/SR)*np.exp(-u*7.5)*2.4),at,db,pan,.003,.1)
def whoosh(at,db,p0=-.6,p1=.7,d=.9): u=U(d); m=d*.45; put((F(nse(d),900,7500)*.6+F(nse(d),250,1700))*np.exp(-((u-m)/np.where(u<m,d*.17,d*.24))**2),at-m,db,np.linspace(p0,p1,16))
eng=np.concatenate([L('d_ferrari/113188',3,9),L('d_ferrari/113188',10,18)]*2); v8=np.tile(L('d_v8/585215',3,13),3); wet=np.tile(L('d_wetroad/399822',4,34),3); si1,si2=np.tile(L('c_siren/70936'),3),np.tile(L('c_siren/70939'),3); gust=np.tile(L('d_wind/565140'),2); scr=L('d_scrape/328526',.3,3.3)
def slap(d,dist,close,seed=0):
    """rotor: 4 blades, 26 beats a second, hollow slap that gets duller with distance"""
    n=int(d*SR); t=np.arange(n)/SR; dd=np.interp(t,np.linspace(0,d,len(dist)),dist); ph=np.cumsum(26.5*(1-np.interp(t,np.linspace(0,d,len(dist)),np.gradient(dist,d/len(dist)))/343))/SR; k=ph%1; e=np.exp(-k*9)*(1+.22*np.sin(2*np.pi*ph/4)); lowp=np.sin(2*np.pi*k*2.1)*np.exp(-k*5); x=F(Rn.randn(n),140,2600)*e*.8+lowp*1.1; tur=np.sin(2*np.pi*np.cumsum(np.full(n,2140.))/SR)*.03+F(Rn.randn(n),1800,5200)*.05; far=np.clip(18/dd,0,1.1); return (F(x,45,500)*(1-far*.7)+F(x,45,3800)*far+tur*far**2)*np.clip(20/dd,.05,1.2)
for s in X.S[1:]:
    d=s['n']/24; T0=s['f0']/24; n=int(d*SR); t=np.arange(n)/SR; k=np.linspace(0,d,160); C=s['cars']; nm=s['name']; ck=s.get('cockpit')
    def ear(u):
        c=s['cam'](u)
        if c.get('p'): return c['p'],c['q']
        p=C['hero']['p'](u); q=C['hero']['p'](u+.05); return p,tuple(a+(b-a)*200 for a,b in zip(p,q))
    E=[ear(u) for u in k]
    def geo(path):
        ds=[];pn=[]
        for u,(p,q) in zip(k,E): a=path(u); v=(a[0]-p[0],a[1]-p[1]); f=(q[0]-p[0],q[1]-p[1]); ds.append(math.dist(a,p)+.4); pn.append(max(-.9,min(.9,(v[0]*f[1]-v[1]*f[0])/(math.hypot(*v)*math.hypot(*f)+1e-6))))
        ds=np.array(ds); return ds,np.interp(t,k,ds),np.interp(t,k,1-np.clip(np.gradient(ds,k),-60,60)/343),np.array(pn)
    def spd(path): v=np.array([math.dist(path(u+.02),path(u-.02))/.04 for u in k]); return np.interp(t,k,v),np.interp(t,k,np.clip(np.gradient(v,k)/9.8,-1,1))
    hush=lambda x:F(x,None,900)*1.1+F(x,900,None)*.12 if ck else x      # inside the car the world is muffled
    alive=1.
    if nm=='gone': alive=np.clip((1.40-t)/.10,0,1)
    if 'hero' in C:
        _,D,dop,p=geo(C['hero']['p']); v,a=spd(C['hero']['p'])
        if ck: D=np.full(n,3.2); p=0.
        gear=np.where(v<30,1.,np.where(v<34.5,.82,.72)); rev=.50+.0215*v*gear+.17*a; pos=np.cumsum(np.maximum(.35,rev)*dop); e=np.interp(pos%(len(eng)-2),np.arange(len(eng)),eng); ld=np.clip(.60+1.0*a,.28,1.1); near=np.clip(24/D,0,1); put((F(e,60,900)*(1-near)+F(e,70,9000)*near)*ld*np.clip(8/D,.03,1.15)*alive,T0,1 if not ck else -3,p); put(hush(wet[:n]*np.clip(9/D,.05,1.)*np.clip(v/34,0,1.1))*alive,T0,-12,p)
    for i,c in enumerate([c for c in C if c[:3]=='cop']):
        _,D,dop,p=geo(C[c]['p']); v,a=spd(C[c]['p']); mv_=np.clip(v/20,0,1); on=1.
        if nm=='gone': on=np.where(t<1.52,1.,0.)      # power gone: sirens die mid-wail and do not come back
        if i<2:
            si=(si1,si2)[i%2]; x=np.interp((np.cumsum(dop)+(T0*SR+i*4*SR))%(len(si)-2),np.arange(len(si)),si); nr=np.clip(26/D,0,1); put(hush(F(x,300,1300)*(1-nr)*1.2+F(x,300,6200)*nr)*np.clip(12/D,.06,.9)*on,T0,-13-3*i,p)
        e=np.interp((np.cumsum((.55+.017*v+.12*a)*dop)+i*SR)%(len(v8)-2),np.arange(len(v8)),v8); put(hush(F(e,55,4200))*np.clip(7/D,.02,.9)*mv_*(on if nm=='gone' else 1),T0,-7,p)
        if nm=='gone' and i<4: sk=L('c_skid/71740',1+i*1.3,2.4+i*1.3); put(F(sk,500,5000),T0+.08*i,-17,(-.6,.6,-.2,.3)[i],.02,.4)
    for c in C:      # everyone we fly past: a short whoosh at the closest moment
        if c[:3] in('dan','tru','sed','kek') and nm not in('hunt','ramps','found','gone','caught','lagoon'):
            ds,*_=geo(C[c]['p']); j=int(np.argmin(ds)); 
            if 3<j<156 and ds[j]<7: whoosh(T0+k[j],-10+(7-ds[j])*.8,d=.5)
    if s.get('heli'):
        hp=[s['beam'](u)[0] for u in k]; ds=np.array([math.dist(a,b[0]) for a,b in zip(hp,E)]); x=slap(d,ds,1)
        put(x*(1. if nm!='gone' else np.where(t<1.5,1.,.55)),T0,{'hunt':-3,'caught':-1,'found':-4}.get(nm,-7),.2 if nm!='hunt' else .3)
    wv={'hunt':-13,'found':-12,'ramps':-15,'lagoon':-16}.get(nm,-20); put(hush(F(gust[int(7*SR*X.S.index(s))%SR*20:][:n],80,1100)),T0,wv)
    # ------- moments
    if nm=='gap':
        a=T0+X.TIP; thump(a+.02,-3); whoosh(a+.05,-1,.6,-.6,.8); put(L('d_impact/381589',0,.6),a+.04,-11,-.4); put(L('c_glass/778600',0,1.1),a+.08,-15,-.5)
        put(F(L('d_horn/371833',0,1.2),350,4200),a+.35,-13,-.5); put(F(L('d_horn/571348'),400,3800),a+.72,-15,.6); put(F(L('d_wood/669457',.2,1.3),200,4500),a+.3,-17,.5); thump(a+.98,-11,.5,40); put(L('d_impact/381582',0,.7),a+.98,-15,.5)      # keke comes down on its third wheel
        for q in(.5,.62,.80): put(F(nse(.12),200,1200)*np.exp(-U(.12)*30),a+q,-20,-.5)
        thump(T0+X.HIT+.72,-6); whoosh(T0+X.HIT+.72,-2,0,0,.7)      # he passes under the lens
    if nm=='driver':
        put(F(nse(d),60,420)*(.8+.2*np.sin(2*np.pi*1.7*t)),T0,-22); put(np.sin(2*np.pi*58*t)*.5+np.sin(2*np.pi*87*t)*.3,T0,-24)
        for j in range(int(d*36/14)): thump(T0+j*14/36+.05,-24,0,30)      # deck joints under the wheels
        put(F(L('c_glass/156579',0,.5),1500),T0+.9,-22,.2)
    if nm=='ram':
        for m in X.RAM:
            if m['a']<0: continue
            a=T0+m['a']; w=m['tag'][1]=='wall'; pn=-.4 if w else .15
            if m['peak']>.5: g=min(1.6,m['peak']); put(L('c_crash/592388' if not w else 'c_crash/237375',0,1.3),a-.02,-10+4*g,pn,.002,.3); put(L('d_impact/381582'),a,-7+2*g,pn,.002,.2); thump(a,-6+2*g,pn)
            if m['b']-m['a']>.10: x=np.tile(scr,2)[:int((m['b']-m['a']+.18)*SR)]; put(x,a,-9 if w else -14,pn,.02,.14); put(F(nse(m['b']-m['a']+.18),2500,9000),a,-24,pn)
        for j in range(10): put(F(nse(.05)*np.exp(-U(.05)*180),1500,9000),T0+X.HW+.12+j*.12+R_(0,.06),-21,-.3,.001,.01)
        put(F(L('c_skid/76806',1.,2.2),300,5000),T0+2.35,-15,-.1,.05,.4)
    if nm=='lagoon': put(F(nse(d),200,1400)*(.6+.4*np.sin(2*np.pi*.7*t)),T0,-27)
    if nm=='found': thump(T0+1.86,-8); put(F(L('d_impact/381583'),200,3000),T0+1.86,-16)
    if nm=='caught':
        thump(T0+.34,-1,0,80); put(L('d_impact/381582'),T0+.34,-9); put(F(nse(d),120,1600)*np.clip((t-.3)*5,0,1)*(.65+.35*np.sin(2*np.pi*26.5*t)),T0,-13); put(F(L('c_skid/71736',.5,1.9),300,5000),T0+.05,-17,0,.05,.5)
    if nm=='gone':
        # lamps: heavy switches, far ones first, one after the other
        for sc,base in ((0,0),(1,X.DARK+.05)):
            for j in range(11):
                w=X.wave(X.C0+(j%2*2-1)*(720-62*j)); a=T0+base+(1.28 if not sc else 1.25)*(1-w); u=U(.32); x=np.sin(2*np.pi*(92+5*j)*u)*np.exp(-u*18)+F(nse(.32),700,3200)*np.exp(-u*70)*.7; put(x,a,-19+1.05*j if not sc else -22+.8*j,(-.7,.7)[j%2]*(1-j/11),.001,.05)
        put(np.sin(2*np.pi*np.cumsum(210*np.exp(-np.maximum(0,U(1.4)-.05)*2.6))/SR)*np.exp(-U(1.4)*1.6),T0+1.44,-19)      # everything electric runs down
        wt=F(nse(d),160,900)*(.55+.45*np.sin(2*np.pi*.23*t+1)); put(wt*np.clip((t-1.5)*1.2,0,1),T0,-29,-.3); put(F(nse(d),300,2200)*(np.sin(2*np.pi*.31*t)**6)*np.clip((t-1.5),0,1),T0,-31,.5)      # water against the piers
        hm=sum(np.sin(2*np.pi*f*t)/i for i,f in enumerate((100,200,300,400),1)); put(hm*np.clip((t-X.DARK-1.1)*1.4,0,1)*(1-.8*np.exp(-((t-X.LAST-.1)/.16)**2)),T0,-37)      # lamps hum again
        for j in range(9): u=U(.06); put(np.sin(2*np.pi*R_(2600,4800)*u)*np.exp(-u*90),T0+X.BACK+.5+abs(Rn.randn())*1.6,-33,R_(-.4,.4),.001,.01)      # hot metal ticking where the car stood
        kp=C['keke_1p']['p']; _,D,dop,p=geo(kp); fr=(24+3*np.sin(2*np.pi*.5*t))*dop; q=np.cumsum(fr)/SR; ky=np.exp(-(q%1)*8)*np.sin(2*np.pi*(q%1)*4.2)+F(Rn.randn(n),250,3200)*np.exp(-(q%1)*12)*.5; put(F(ky,75,3600)*np.clip(6.5/D,0,1.1)*np.clip((t-X.K0)*2.2,0,1),T0,-5,p)
        x=sum(np.sin(2*np.pi*f*U(.5)) for f in(100,200,300))*np.exp(-U(.5)*7); put(x,T0+X.LAST-.05,-20,.2)      # the last dip
b=subprocess.run([sys.executable,'open_sound.py','/tmp/_open.wav'],env={**os.environ,'SHOTS':'open_shot'},check=True,capture_output=True); op=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/_open.wav','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float); n0=int(X.S[1]['f0']/24*SR); m=min(n0,len(op))
o=o[:N]; bd=[(s['f0']/24,(s['f0']+s['n'])/24,s['name']) for s in X.S[1:]]; pk=np.percentile(abs(o[n0:]),99.9); o*=.95/pk; o=np.tanh(o*1.25)*.86; gn=np.ones(N)
for a_,b_,c_ in bd: gn[int(a_*SR):int(b_*SR)]=10**({'ramps':9,'lagoon':4,'found':5,'hunt':2}.get(c_,0)/20)
o*=np.convolve(gn,np.ones(1200)/1200,'same')[:,None]; o[:m]+=op[:m]*np.linspace(1,1,m)[:,None]
o[-int(.10*SR):]*=np.linspace(1,0,int(.10*SR))[:,None]
if len(sys.argv)>2: mu=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[2],'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2); q=min(N,len(mu)); o[:q]=o[:q]*.72+mu[:q]*.62
o=np.tanh(o*1.05); o*=.89/abs(o).max(); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',sys.argv[1]],input=o.astype(np.float32).tobytes(),check=True)
db=lambda a,b:round(20*np.log10(np.sqrt((o[int(a*SR):int(b*SR)]**2).mean())+1e-6)); print('open',db(0,9.7),{c:db(a,b) for a,b,c in bd}); G=bd[-1][0]; print('ending by second',[db(G+i,G+i+1) for i in range(9)])
