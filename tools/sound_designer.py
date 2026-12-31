"""Sounds we cannot find, made from physics. Every function returns mono audio at 48 kHz and takes the timing you need.
Usage: python3 sound_designer.py demo.wav   |   from sound_designer import *"""
import numpy as np, subprocess, sys
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; R=np.random.RandomState(7)
def T(d): return np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def noise(d): return R.randn(int(d*SR))
def curve(d,pts): return np.interp(T(d),[p[0]*d for p in pts],[p[1] for p in pts])
def norm(x,p=.8): return x/(np.abs(x).max()+1e-9)*p
def pulses(hz,jit=.03):
    """phase of a firing engine: slightly uneven, like a real one"""
    k=len(hz)//800+2; w=np.interp(np.arange(len(hz)),np.arange(k)*800,R.randn(k)); return np.cumsum(hz*(1+jit*w))/SR
def helicopter(d,near=((0,.2),(.5,1),(1,.35)),rotor=11.5):
    """near = distance curve 0..1. Blade slap + body thump + turbine whine + downwash"""
    n=curve(d,near); ph=pulses(np.full(int(d*SR),rotor),.006)%1; slap=np.exp(-ph*16)*(1-np.exp(-ph*220))
    x=filt(noise(d),70,900)*slap*2.4+np.sin(2*np.pi*46*ph/rotor)*slap*1.5+filt(noise(d),200,2600)*(.10+.22*slap); tw=2*np.pi*np.cumsum(2350+40*np.sin(T(d)*.8))/SR; x+=(np.sin(tw)+.5*np.sin(tw*1.51))*.035
    far=filt(x,None,520); return norm((x*n+far*(1-n))*n**1.2)
def keke(d,revs=((0,.35),(.4,.9),(.45,.6),(1,1))):
    """three-wheeler: single small cylinder, rattly body"""
    r=curve(d,revs); p=pulses(18+42*r,.05); q=p%1; pop=np.exp(-q*9)*np.sin(2*np.pi*q*5.2)+.6*np.exp(-q*22)*filt(noise(d),300,3800); rat=filt(noise(d),1800,5200)*np.exp(-((p*2)%1)*10)*.22
    return norm(filt(np.tanh(pop*1.8)+rat,75,6500)*(.5+.5*r))
def danfo_horn(d=.9,beeps=((0,.18),(.27,.18),(.52,.36))):
    x=np.zeros(int(d*SR)); 
    for a,l in beeps:
        t=T(l); y=sum(np.sign(np.sin(2*np.pi*f*t*(1+.004*np.sin(37*t))))*.5 for f in (398,502)); y=filt(y,350,3600)*np.minimum(1,t*140)*np.minimum(1,(l-t)*70); i=int(a*SR); m=min(len(y),len(x)-i); x[i:i+m]+=y[:m]
    return norm(x)
def generator(d,hz=25):
    p=pulses(np.full(int(d*SR),hz*1.),.02); q=p%1; return norm(filt(np.tanh((np.exp(-q*7)*np.sin(2*np.pi*q*3)+.35*filt(noise(d),200,2500)*np.exp(-q*12))*2),60,3200)+.05*np.sin(2*np.pi*100*T(d)),.6)
def whoosh(d=1.,peak=.5,low=200,high=3500):
    t=T(d)/d; e=np.exp(-((t-peak)/.17)**2); return norm(filt(noise(d),low,high)*e+filt(noise(d),60,300)*e**2*1.4)
def tyre_screech(d=1.4,pitch=((0,820),(.5,1010),(1,700))):
    f=curve(d,pitch); p=2*np.pi*np.cumsum(f*(1+.012*filt(noise(d),None,60)*9))/SR; y=np.sin(p)+.55*np.sin(2.01*p)+.3*np.sin(3.02*p); return norm(filt(y*(1+.6*filt(noise(d),None,90)*6)+filt(noise(d),700,4200)*.8,400,6500)*np.minimum(1,T(d)*14)*np.minimum(1,(d-T(d))*7))
def impact(d=1.6,weight=1.,metal=1.):
    t=T(d); x=np.sin(2*np.pi*(38*t+3.2*(1-np.exp(-t*30))))*np.exp(-t*5/weight)*1.6+filt(noise(d),90,5200)*np.exp(-t*26)
    for _ in range(16): f=R.uniform(280,4200); x+=metal*.10*np.sin(2*np.pi*f*t+R.rand()*6)*np.exp(-t*R.uniform(5,18))
    for _ in range(30): a=int(R.uniform(.06,.75)*SR); k=int(.02*SR); x[a:a+k]+=R.randn(k)*np.exp(-np.arange(k)/160)*.25*metal
    return norm(np.tanh(x*1.5))
def riser(d=2.): t=T(d)/d; return norm(filt(noise(d),500,9000)*t**3+np.sin(2*np.pi*np.cumsum(120+900*t**2)/SR)*t**2*.35)
def save(x,path): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-',path],input=x.astype(np.float32).tobytes(),check=True)
if __name__=='__main__':
    gap=np.zeros(int(.6*SR)); L=[('helicopter',helicopter(5)),('keke',keke(3.5)),('danfo horn',danfo_horn()),('generator',generator(2.5)),('tyre screech',tyre_screech()),('crash',impact()),('whoosh',whoosh())]; out=[];a=0
    for n,x in L: print(f'{a:5.1f}s {n}'); out+=[x,gap]; a+=(len(x)+len(gap))/SR
    save(np.concatenate(out),sys.argv[1])
