"""Voice + effects + music from one cue file. Usage: mix.py cues.json out.wav   (all times are FINISHED-video seconds unless noted)
{"voice":"voice.wav", "segments":[[0.08,9.6],0.5,[9.78,12.6]],   source seconds to keep; a plain number is a silent hold (freeze frame)
 "fx":[{"t":1.2,"file":"pop.mp3","db":-14,"pan":-0.5,"rate":1.05,"max":0.5,"peak":true}],   peak: the loudest point lands on t
 "music":{"file":"song.mp3","start":11,"db":-18,"duck":0.32}, "mute":[[9.5,9.7]], "muffle":[[12.7,13.8]], "lufs":-14}"""
import sys,os,json,subprocess as sp,numpy as np;from scipy.signal import butter,sosfiltfilt
J=json.load(open(sys.argv[1]));B=os.path.dirname(os.path.abspath(sys.argv[1]));R=48000;P=lambda p:p if os.path.isabs(p) else os.path.join(B,p)
def ld(p,ss=0):
    r=sp.run(["ffmpeg","-v","error","-ss",str(ss),"-i",P(p),"-vn","-ac","2","-ar",str(R),"-f","f32le","-"],capture_output=True);x=np.frombuffer(r.stdout,np.float32).reshape(-1,2).copy();assert len(x),"cannot read "+p;return x
G=J["segments"];D=sum(s if not isinstance(s,list) else s[1]-s[0] for s in G);N=int(D*R);vo=np.zeros((N+R,2),np.float32);fx=vo.copy();o=0
V=ld(J["voice"]) if J.get("voice") else None
for s in G:
    if not isinstance(s,list): o+=s;continue
    if V is not None:
        x=V[int(s[0]*R):int(s[1]*R)].copy();k=int(.012*R);x[:k]*=np.linspace(0,1,k)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];i=int(o*R);x=x[:len(vo)-i];vo[i:i+len(x)]+=x
    o+=s[1]-s[0]
for c in J.get("fx",[]):
    x=ld(c["file"]);e=np.abs(x).max(1);x=x[max(0,np.argmax(e>.06*e.max())-48):];r=c.get("rate",1)
    if r!=1:n=int(len(x)/r);x=np.stack([np.interp(np.arange(n)*r,np.arange(len(x)),x[:,q]) for q in(0,1)],1)
    if c.get("max"):x=x[:int(c["max"]*R)].copy();k=min(len(x),int(.08*R));x[-k:]*=np.linspace(1,0,k)[:,None]
    a=c.get("pan",0);x=x/np.abs(x).max()*10**(c.get("db",-14)/20)*np.array([min(1,1-a),min(1,1+a)]);i=int(c["t"]*R)-(int(np.abs(x).max(1).argmax()) if c.get("peak") else 0)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,len(fx)-i)];fx[i:i+len(x)]+=x
mu=np.zeros_like(vo);m=J.get("music")
if m:
    y=ld(m["file"],m.get("start",0))[:N+R];y=np.pad(y,((0,N+R-len(y)),(0,0)));y=y/np.sqrt((y[:N]**2).mean())*10**(m.get("db",-18)/20);t=np.arange(len(y))/R
    def gate(L,k):
        g=np.ones(len(t))
        for a,b in L:g[(t>=a)&(t<b)]=0
        k=int(k*R);return np.convolve(np.pad(g,k,mode="edge"),np.ones(k)/k,"same")[k:-k]
    u=gate(J.get("muffle",[]),.08)[:,None];y=y*u+sosfiltfilt(butter(4,420,fs=R,output="sos"),y,axis=0)*1.1*(1-u);e=np.abs(vo).max(1);e=np.convolve(e,np.ones(4800)/4800,"same");d=np.convolve(1-m.get("duck",.32)*np.clip(e/.08,0,1),np.ones(9600)/9600,"same");mu=y*(gate(J.get("mute",[]),.02)*d*np.clip((D-t)/.3,0,1))[:,None]
q=lambda x:round(float(20*np.log10(np.sqrt((x[:N]**2).mean())+1e-9)),1);print("voice",q(vo),"fx",q(fx),"music",q(mu),"dB | music should sit about 2-5 under the voice for energetic edits, 8-12 for calm ones")
x=(vo+fx+mu)[:N].astype(np.float32);inp=["-f","f32le","-ar",str(R),"-ac","2","-i","-"];r=sp.run(["ffmpeg"]+inp+["-af","ebur128","-f","null","-"],input=x.tobytes(),capture_output=True).stderr.decode();I=float(r[r.rindex(" I:")+3:].split()[0]);sp.run(["ffmpeg","-y","-v","error"]+inp+["-af",f"volume={J.get('lufs',-14)-I:.2f}dB,alimiter=limit=0.86:level=false:attack=4:release=80",sys.argv[2]],input=x.tobytes(),check=True);print(f"{D:.2f}s ->",sys.argv[2])
