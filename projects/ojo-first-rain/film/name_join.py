"""Joins the Yoruba name (option C) to a closing line so it sounds like one man in one take:
same vowel tone, throat size, pitch, loudness, a natural pause, one breath-level room tone and one shared room."""
import os,sys,subprocess,numpy as np,parselmouth as pm
from parselmouth.praat import call
from scipy.signal import firwin2,fftconvolve,welch,butter,sosfilt
from scipy.ndimage import gaussian_filter1d
H=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(H,'../voice/'); SR=24000; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',V+f+'.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
cut=lambda x,a,b:x[int(a*SR):int(b*SR)].copy()
def track(x):
    s=pm.Sound(x,SR); p=s.to_pitch(.005,55,220); f=s.to_formant_burg(.005,5,4600,.025); t=p.xs(); g=lambda n:np.array([f.get_value_at_time(n,q) for q in t]); return t,p.selected_array['frequency'],[g(k) for k in(1,2,3,4)]
def frames(x,vowel):
    """spectra of the frames where this voice says an o-like vowel"""
    t,p,F=track(x); k=(F[0]>260)&(F[0]<vowel)&(F[1]>620)&(F[1]<1050); k&=np.array([np.sqrt((x[int(q*SR):int(q*SR)+400]**2).mean()+1e-12) for q in t])>.03; S=[]
    for q in t[k]:
        i=int(q*SR)-512
        if i>=0 and i+1024<len(x): w=x[i:i+1024]; w=w/np.sqrt((w**2).mean()); S.append(abs(np.fft.rfft(w*np.hanning(1024)))**2)
    return np.mean(S,0),len(S),[np.nanmedian(F[j][k]) for j in(2,3)],np.median(p[(p>0)])
def match(x,ref,name):
    a,na,fa,pa=frames(x,520); b,nb,fb,pb=frames(ref,520); r=1.  # changing throat size bent the vowels, so leave it
    y=x
    f=np.fft.rfftfreq(1024,1/SR); L=lambda q:gaussian_filter1d(10*np.log10(q+1e-9),16); g=np.clip(L(b)-L(a),-8,8); g-=np.interp(300,f,g); g=np.clip(g,-5,5); g[f<90]=g[f>=90][0]; g[f>9500]*=.3
    h=firwin2(511,f/(SR/2),10**(g/20)); z=fftconvolve(y,h)[255:255+len(y)]; c,_,_,_=frames(z,520); d=lambda q:np.sqrt(np.mean((L(q)-L(b)-np.mean((L(q)-L(b))[(f>100)&(f<6000)]))[(f>100)&(f<6000)]**2)); print(f'{name}: vowel frames {na}/{nb}, tone gap {d(a):.1f} -> {d(c):.1f} dB'); return z
def pitch(x,k):
    s=pm.Sound(x,SR); m=call(s,'To Manipulation',.005,55,220); t=call(m,'Extract pitch tier'); call(t,'Multiply frequencies',0,10,k); call([t,m],'Replace pitch tier'); return call(m,'Get resynthesis (overlap-add)').values[0]
loud=lambda x:np.sqrt(np.mean(np.sort(x**2)[-int(.4*len(x)):]))
def fade(x,a,b): n,m=int(a*SR),int(b*SR); x=x.copy(); x[:n]*=np.sin(np.linspace(0,np.pi/2,n))**2; x[-m:]*=np.cos(np.linspace(0,np.pi/2,m))**2; return x
R=np.random.RandomState(1)
def room(n):
    t=np.arange(int(.38*SR))/SR; ir=R.randn(len(t))*np.exp(-t/.075); ir=sosfilt(butter(2,[220,3600],'band',fs=SR,output='sos'),ir); ir[:int(.011*SR)]=0; return ir/np.sqrt((ir**2).sum())
IR=room(0)
def finish(parts,name):
    x=np.concatenate(parts); n=R.randn(len(x)); n=sosfilt(butter(1,[90,1400],'band',fs=SR,output='sos'),n); x=x+n/np.std(n)*10**(-63/20)
    x=x+.13*fftconvolve(x,IR)[:len(x)]; e=np.sqrt(sosfilt(butter(1,12,fs=SR,output='sos'),x**2).clip(1e-9)); g=np.minimum(1,(e/.11)**-.33); x=x*g
    subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-b:a','192k',f'{OUT}/{name}.mp3'],input=x.astype(np.float64).tobytes()); print('  ',name,'%.1fs'%(len(x)/SR))
r1=rd('round1-algenib'); C=cut(rd('round2-algenib-yo-rain'),2.85,3.34); sil=lambda s:np.zeros(int(s*SR))
# first: C with the closing line already chosen
line=fade(cut(r1,17.03,20.2),.01,.05); n=match(C,r1,'to film voice'); n=pitch(n,.96); n=fade(n*loud(line)/loud(n)*1.0,.012,.09); lead=fade(cut(r1,8.95,14.75),.02,.05)
finish([lead,sil(.65),n,sil(.42),line,sil(.4)],'OJO-line-1-film-voice')
# second: C with a line spoken in the same smooth tone, matched to how that take itself says the name
L=rd('round3-algenib-one-lead'); own=cut(L,4.88,5.42); line2=fade(cut(L,6.13,8.6),.01,.05); n2=match(C,np.concatenate([own,cut(L,0,.5)]),'to smooth take'); n2=pitch(n2,1.03); n2=fade(n2*loud(own)/loud(n2),.012,.09); line2b=line2*loud(line)/loud(line2); n2*=loud(line)/loud(line2)
finish([lead,sil(.65),n2,sil(.42),line2b,sil(.4)],'OJO-line-2-smooth')
# third: one untouched breath, C's own recipe with the line added
B=rd('round4-algenib-c-line2'); own=fade(cut(B,3.08,6.45),.02,.05); finish([lead,sil(.65),own*loud(line)/loud(own),sil(.4)],'OJO-line-3-one-breath')

# FINAL: Precious chose line 1. Whole voiceover through one chain; every line placed on the film clock (seconds)
f1=lambda a,b:fade(cut(r1,a,b),.015,.05)
CUES=[(.40,f1(.0,3.72)),(8.45,f1(4.84,7.68)),(11.42,f1(8.98,10.20)),(12.76,f1(10.57,12.32)),(14.62,f1(12.90,14.62)),(16.99,n),(17.85,line)]
T=np.zeros(int(21.5*SR)); end=0
for t,x in CUES:
    i=int(t*SR); assert t>=end-.02,(t,end); T[i:i+len(x)]+=x; end=t+len(x)/SR; print('%.2f - %.2f'%(t,end))
finish([T],'OJO-voiceover-final')
