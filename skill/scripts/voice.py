"""Make a phone voice sound close and full. Usage: voice.py clip_or_audio out.wav [--keep-tone]
Removes noise and some room, matches the tone curve of popular creators, evens the level, -14 LUFS."""
import sys,os,subprocess as sp,numpy as np,tempfile
src,out=sys.argv[1:3];M=os.environ.get("VE_MODELS",os.path.expanduser("~/ve-models"));t=tempfile.mkdtemp();R=lambda *c:sp.run(c,check=True,capture_output=True)
R("ffmpeg","-y","-v","error","-i",src,"-vn","-ar","48000","-ac","1",t+"/a.wav");R(M+"/deep-filter","--pf","-a","22",t+"/a.wav","-o",t+"/o")
E=[(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,12000),(12000,16000)];C=[90,180,370,750,1500,3000,6000,10000,14000];T=np.array([-14,6.5,4.5,0,-8.5,-10.5,-17,-21,-29.])
def meas(p):
    a=np.frombuffer(sp.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","44100","-f","f32le","-"],capture_output=True).stdout,np.float32);N=2048
    F=np.array([np.abs(np.fft.rfft(a[i:i+N]*np.hanning(N)))**2 for i in range(0,len(a)-N,1024)]);e=F.sum(1);S=F[e>np.percentile(e,60)].mean(0);f=np.fft.rfftfreq(N,1/44100);v=np.array([10*np.log10(S[(f>=l)&(f<u)].mean()+1e-12) for l,u in E]);return v-v[3]
g=np.zeros(9)
for i in range(1 if "--keep-tone" in sys.argv else 4):
    if i:g+=.8*(T-meas(t+"/b.wav"))
    g=np.clip(g,-12,9);z=";".join(f"entry({f},{x:.2f})" for f,x in zip([20]+C+[20000],[-12]+list(g)+[g[-1]-6]))
    R("ffmpeg","-y","-v","error","-i",t+"/o/a.wav","-af",f"firequalizer=gain_entry='{z}':delay=0.03,deesser=i=0.35,acompressor=threshold=-24dB:ratio=3.2:attack=6:release=90:knee=6,acompressor=threshold=-14dB:ratio=2:attack=20:release=200",t+"/b.wav")
r=sp.run(["ffmpeg","-i",t+"/b.wav","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;I=float(r[r.rindex(" I:")+3:].split()[0]);R("ffmpeg","-y","-v","error","-i",t+"/b.wav","-af",f"volume={-14-I:.2f}dB,alimiter=limit=0.84:level=false",out);print("tone change dB",g.round(1))
