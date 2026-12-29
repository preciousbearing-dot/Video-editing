import sys,subprocess,numpy as np;sys.path.insert(0,"/home/claude/r")
import io,contextlib
src=open("/home/claude/r/spec.py").read().split('print("   ')[0];exec(src)
B=[90,180,370,750,1500,3000,6000,10000,14000]; T=np.array([-14,6.5,4.5,0,-8.5,-10.5,-17,-21,-29.])
def meas(p):
    a=load(p,0,20);N=2048;h=512;F=np.array([np.abs(np.fft.rfft(a[i:i+N]*np.hanning(N)))**2 for i in range(0,len(a)-N,h)]);e=10*np.log10(F.sum(1)+1e-9);sp=F[e>np.percentile(e,60)].mean(0);f=np.fft.rfftfreq(N,1/44100)
    E=[(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,12000),(12000,16000)];v=np.array([10*np.log10(sp[(f>=l)&(f<u)].mean()+1e-12) for l,u in E]);return v-v[3]
g=np.zeros(9)
for it in range(4):
    if it: g+=.8*(T-meas("t1.wav"))
    g=np.clip(g,-12,9); ent=";".join(f"entry({f},{x:.2f})" for f,x in zip([20]+B+[20000],[-12]+list(g)+[g[-1]-6]))
    subprocess.run(["ffmpeg","-y","-v","error","-i","dfo/a0.wav","-af",f"firequalizer=gain_entry='{ent}':delay=0.03,deesser=i=0.35,acompressor=threshold=-24dB:ratio=3.2:attack=6:release=90:knee=6,acompressor=threshold=-14dB:ratio=2:attack=20:release=200,asoftclip=type=tanh:threshold=0.95:output=1","t1.wav"],check=True)
print("gain",g.round(1));print("result",meas("t1.wav").round(1))
r=subprocess.run("ffmpeg -i t1.wav -af ebur128 -f null -",shell=True,capture_output=True,text=True).stderr;I=float(r[r.rindex(" I:")+3:].split()[0])
subprocess.run(["ffmpeg","-y","-v","error","-i","t1.wav","-af",f"volume={-14-I:.2f}dB,alimiter=limit=0.84:level=false","voice.wav"],check=True)
