"""assemble.py film_exr_dir splash_exr_dir out.mp4 mix.wav [--size 1080x1920] [--step 1] : finish, heat shimmer, titles, mux"""
import sys,os,argparse,subprocess,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import post
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import map_coordinates,gaussian_filter
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); a=argparse.ArgumentParser(); a.add_argument('film'); a.add_argument('splash'); a.add_argument('out'); a.add_argument('wav'); a.add_argument('--size',default='1080x1920'); a.add_argument('--step',type=int,default=1); a=a.parse_args(); Wd,Ht=map(int,a.size.split('x')); FPS=24; N=552
EXP=[(0,1.45),(53,1.35),(101,1.4),(158,1.4),(202,1.4),(272,1.35),(300,1.4),(343,1.4),(399,1.4),(552,1.4)]
ss=lambda x,y,t:(lambda q:q*q*(3-2*q))(np.clip((t-x)/(y-x),0,1))
def font(px): return ImageFont.truetype(H+'/Marcellus-Regular.ttf',int(px*Wd/1080))
def text(s,px,track,y):
    """tracked, centred line as a soft-edged mask"""
    im=Image.new('L',(Wd,Ht)); d=ImageDraw.Draw(im); f=font(px); tr=track*Wd/1080; w=[d.textlength(c,font=f) for c in s]; x=(Wd-sum(w)-tr*(len(s)-1))/2
    for c,q in zip(s,w): d.text((x,y*Ht/1920),c,font=f,fill=255,anchor='ls'); x+=q+tr
    return np.asarray(im,np.float32)/255
T={}
def titles(y,f):
    if f<405: return y
    if not T: T.update(n=text('\u00d2J\u00d2',190,34,395),l=text('Remember the scent of the first rain',44,3,520),c=text('Concept ad. Fictional brand.',24,2.5,1700)); T['sh']=[gaussian_filter(T[z],22*Wd/1080) for z in 'nl']
    t=f/FPS; col=np.array([1.,.93,.82]); out=1-ss(22.45,22.95,t)
    n=ss(16.95,17.75,t)*out; l=ss(17.85,18.8,t)*out; c=ss(19.4,20.4,t)*out*.62; bl=(1-ss(16.95,17.75,t))*9*Wd/1080; m=gaussian_filter(T['n'],bl) if bl>.4 else T['n']
    y=y*(1-(.42*(n*T['sh'][0]+l*T['sh'][1])).clip(0,.6)[...,None])
    for q,k in((m,n),(T['l'],l),(T['c'],c)): y=y*(1-(q*k)[...,None])+col*(q*k)[...,None]
    return y
def shimmer(y,f,amt):
    h,w=y.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); s=w/1080; t=f/FPS; v=yy/h; k=amt*s*np.exp(-((v-.60)/.085)**2); k=k*(1-np.exp(-(((xx/w-.655)/.17)**4)-(((v-.55)/.15)**4))); dx=k*(np.sin(yy/(13*s)-t*17+np.sin(xx/(61*s)+t*3)*1.6)+.6*np.sin(yy/(7.3*s)-t*25+xx/(47*s))); dy=.55*k*np.sin(xx/(24*s)+t*11+yy/(31*s)); return np.stack([map_coordinates(y[...,c],[yy+dy,xx+dx],order=1,mode='nearest') for c in range(3)],-1)
def one(f):
    p=f'{a.splash}/{f-158+6:04d}.exr' if 158<=f<202 else f'{a.film}/{f:04d}.exr'
    if not os.path.exists(p): return f,False
    e=[v for s,v in EXP if s<=f][-1]; y=post.finish(post.load(p),f,e,(Wd,Ht)).astype(np.float32)/255
    if f<53: y=shimmer(y,f,3.2)
    y=titles(y,f); y=y*(1-ss(22.55,22.98,f/FPS)); Image.fromarray((np.clip(y,0,1)*255+.5).astype(np.uint8)).save(f'{TMP}/{f:04d}.png',compress_level=1); return f,True
TMP=a.out+'_png'
if __name__=='__main__':
    os.makedirs(TMP,exist_ok=True); F=list(range(0,N,a.step)); miss=[f for f,ok in Pool(2).imap(one,F,4) if not ok]; print('missing',miss)
    for j,f in enumerate(F): os.replace(f'{TMP}/{f:04d}.png',f'{TMP}/s{j:04d}.png') if f not in miss else os.link(f'{TMP}/s{j-1:04d}.png',f'{TMP}/s{j:04d}.png')
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',f'{FPS}/{a.step}','-i',f'{TMP}/s%04d.png','-i',a.wav,'-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-af','alimiter=limit=0.84:level=false','-c:a','aac','-b:a','256k','-t','23','-movflags','+faststart',a.out],check=True)
