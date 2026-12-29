import sys,numpy as np;sys.path.insert(0,"/home/claude/kit");import subprocess
def load(p,s,d):
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(s),"-t",str(d),"-i",p,"-ac","1","-ar","44100","-f","f32le","-"],capture_output=True).stdout;return np.frombuffer(r,np.float32)
def an(n,a):
    N=2048;h=512;F=np.array([np.abs(np.fft.rfft(a[i:i+N]*np.hanning(N)))**2 for i in range(0,len(a)-N,h)]);e=10*np.log10(F.sum(1)+1e-9);sp=F[e>np.percentile(e,60)].mean(0);f=np.fft.rfftfreq(N,1/44100)
    B=[(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,12000),(12000,16000)]
    v=np.array([10*np.log10(sp[(f>=l)&(f<u)].mean()+1e-12) for l,u in B]);v-=v[3]
    print(f"{n:10s}"," ".join(f"{x:6.1f}" for x in v)," noise gap",round(np.percentile(e,95)-np.percentile(e,5),1))
print("            60-120 -250 -500 -1k -2k -4k -8k -12k -16k")
an("OURS raw",load("/home/claude/v/orig.mp4",0,20));an("OURS test",load("/home/claude/v/vo.wav",0,5));an("ref Millie",load("r.mp4",5,13));an("ref Azhai",load("r.mp4",24,7));an("ref Azhai2",load("r.mp4",50,7));an("ref vlog",load("r.mp4",89,5))
