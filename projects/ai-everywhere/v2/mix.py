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
def music(name,ss,db=-10):
    m=ld(glob.glob(L+name)[0],ss);
    while len(m)<N: m=np.concatenate([m,m])
    m=m[:N+R];rm=np.sqrt((m**2).mean());m=m/rm*10**((db-14)/20)
    t=np.arange(len(m))/R;g=np.ones(len(m))
    for a,b,v in MUTES: g=np.where((t>=a)&(t<b),v,g)
    k=int(.02*R);g=np.convolve(g,np.ones(k)/k,"same")
    e=np.abs(vo).max(1);e=np.convolve(e,np.ones(4800)/4800,"same");duck=1-.45*np.clip(e/.08,0,1);duck=np.convolve(duck,np.ones(7200)/7200,"same")
    g*=duck*np.clip((DUR-t)/.35,0,1);return m*g[:,None]
def save(x,p):
    from subprocess import run;x=x[:N];run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(R),"-ac","2","-i","-","-af","alimiter=limit=0.84:level=false",p],input=x.astype(np.float32).tobytes(),check=True)
if __name__=="__main__":
    M=json.load(open("music.json"))
    save(vo+fx,"m_nomusic.wav")
    for k,(f,ss) in M.items(): save(vo+fx+music(f,ss),f"m_{k}.wav")
