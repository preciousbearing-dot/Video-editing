"""voice + effects + music"""
import numpy as np,subprocess,sys,json,glob
from tl import *
R=48000;L="/home/claude/video-editing/sound/files/"
def ld(p,ss=0,d=None):
    c=["ffmpeg","-v","error","-ss",str(ss)]+(["-t",str(d)] if d else [])+["-i",p,"-ac","2","-ar",str(R),"-f","f32le","-"]
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
N=int(DUR*R);V=ld("voice.wav");vo=np.zeros((N+R,2),np.float32);o=0
for s in SEG:
    if s is None: o+=FZ;continue
    x=V[int(s[0]*R):int(s[1]*R)].copy();k=int(.012*R);x[:k]*=np.linspace(0,1,k)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];i=int(o*R);vo[i:i+len(x)]+=x;o+=s[1]-s[0]
fx=np.zeros_like(vo)
def trim(x):
    e=np.abs(x).max(1);i=np.argmax(e>.06*e.max());return x[max(0,i-48):]
def S(t,name,db,pan=0,rate=1,peak=False,mx=None):
    """t = finished-video time of the sound's start (or of its loudest point with peak=True); db = peak level"""
    x=trim(ld(glob.glob(L+name)[0]))
    if rate!=1: n=int(len(x)/rate);x=np.stack([np.interp(np.arange(n)*rate,np.arange(len(x)),x[:,c]) for c in(0,1)],1).astype(np.float32)
    if mx: x=x[:int(mx*R)];k=min(len(x),int(.08*R));x[-k:]*=np.linspace(1,0,k)[:,None]
    x=x/np.abs(x).max()*10**(db/20);x=x*np.array([min(1,1-pan),min(1,1+pan)],np.float32)
    i=int(t*R)-(int(np.abs(x).max(1).argmax()) if peak else 0)
    if i<0:x=x[-i:];i=0
    x=x[:len(fx)-i];fx[i:i+len(x)]+=x
exec(open("events.py").read())
from scipy.signal import butter,sosfiltfilt
def music(path,ss,db):
    m=ld(path,ss)[:N+R];m=np.pad(m,((0,max(0,N+R-len(m))),(0,0)));rm=np.sqrt((m[:N]**2).mean());m=m/rm*10**(db/20);t=np.arange(len(m))/R
    lo=sosfiltfilt(butter(4,420,fs=R,output="sos"),m,axis=0)*1.1
    def gate(L,v,k):
        g=np.ones(len(t))
        for a in L: g=np.where((t>=a[0])&(t<a[1]),a[2] if v is None else v,g)
        k=int(k*R);return np.convolve(np.pad(g,k,mode="edge"),np.ones(k)/k,"same")[k:-k]
    u=gate([(a,b) for a,b in MUF],0,.08)[:,None];m=m*u+lo*(1-u)      # muffled under "like... yeah"
    g=gate(MUTES,None,.02);e=np.abs(vo).max(1);e=np.convolve(e,np.ones(4800)/4800,"same");d=1-DUCK*np.clip(e/.08,0,1);d=np.convolve(d,np.ones(9600)/9600,"same")
    return (m*(g*d*np.clip((DUR-t)/.45,0,1))[:,None]).astype(np.float32)
DUCK=.32;MDB={'1':-20.5,'2':-17.5}
def save(x,p):
    x=x[:N];w=lambda a,o:subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(R),"-ac","2","-i","-"]+a+[o],input=x.astype(np.float32).tobytes(),check=True)
    w([],"pre.wav");r=subprocess.run("ffmpeg -i pre.wav -af ebur128 -f null -",shell=True,capture_output=True,text=True).stderr;I=float(r[r.rindex(" I:")+3:].split()[0])
    w(["-af",f"volume={-13.5-I:.2f}dB,alimiter=limit=0.86:level=false:attack=4:release=80"],p)
if __name__=="__main__":
    q=lambda x:20*np.log10(np.sqrt((x[:N]**2).mean())+1e-9)
    F=fx*10**(3.5/20)
    for k,(p,ss) in {"1":("mus1.mp3",0),"2":("mus2.mp3",11)}.items():
        M=music(p,ss,MDB[k]);print(k,"voice",q(vo).round(1),"fx",q(F).round(1),"music",q(M).round(1));save(vo+F+M,f"v3_{k}.wav")
