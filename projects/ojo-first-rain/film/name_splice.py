import numpy as np,subprocess,sys
import parselmouth as pm; import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools')); from voice_measure import an,segs,V
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
SR=24000; base=rd(V+'round1-algenib.wav'); s=pm.Sound(V+'round1-algenib.wav'); print('ORIGINAL NAME'); an(s,15.5,16.08)
r=lambda x:np.sqrt((x[abs(x)>.02]**2).mean())
C={'A':('yo-thrice',3.76,4.42),'B':('yo-thrice',0.0,.66),'C':('yo-rain',2.80,3.32),'D':('yo-sentence',2.27,2.79)}
for k,(f,a,b) in C.items():
    x=rd(V+f'round2-algenib-{f}.wav'); x=x[int(a*SR):int(b*SR)]; n=int(.03*SR); x[:n]*=np.linspace(0,1,n); m=int(.06*SR); x[-m:]*=np.linspace(1,0,m); x*=r(base[int(17.05*SR):int(18.5*SR)])/r(x)
    y=np.concatenate([np.zeros(int(.25*SR)),x,np.zeros(int(.95*SR)),base[int(17.02*SR):]]).astype(np.float32)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','volume=6dB,alimiter=limit=0.85','-ar','48000','-b:a','192k',f'/home/claude/r/name/OJO-name-{k}.mp3'],input=y.tobytes()); print(k,f,len(y)/SR,abs(y).max())
