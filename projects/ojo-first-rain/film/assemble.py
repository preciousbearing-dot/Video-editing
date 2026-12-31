"""assemble.py film_exr_dir splash_exr_dir out.mp4 mix.wav [--size 1080x1920] [--step 1] : finish, heat shimmer, titles, mux"""
import sys,os,math,argparse,subprocess,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import post
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import map_coordinates,gaussian_filter
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); a=argparse.ArgumentParser(); a.add_argument('film'); a.add_argument('splash'); a.add_argument('out'); a.add_argument('wav'); a.add_argument('--size',default='1080x1920'); a.add_argument('--step',type=int,default=1); a.add_argument('--first',type=int,default=0); a.add_argument('--last',type=int,default=9999); a=a.parse_args(); Wd,Ht=map(int,a.size.split('x')); FPS=24; N=574
EXP=lambda f: float(np.interp(f,[0,34,62,101,101.5,150,170,200,216,236,271.5,272,300,342.5,343,552],[2.1,1.9,1.5,1.4,1.45,1.8,1.8,1.55,1.4,1.12,1.10,1.40,1.6,1.7,1.4,1.4]))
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
    if not T: T.update(n=text('\u00d2J\u00d2',190,34,395),l=text('Remember the scent of the first rain',44,3,520),c=text('Concept ad. Fictional brand.',25,3,588)); T['sh']=[gaussian_filter(T[z],22*Wd/1080) for z in 'nl']
    t=f/FPS; col=np.array([1.,.93,.82]); out=1-ss(23.37,23.87,t)
    n=ss(17.62,17.90,t)*out; l=ss(18.75,19.6,t)*out; c=ss(20.3,21.3,t)*out*.62; bl=(1-ss(17.62,17.95,t))*7*Wd/1080; m=gaussian_filter(T['n'],bl) if bl>.4 else T['n']
    y=y*(1-(.42*(n*T['sh'][0]+l*T['sh'][1])).clip(0,.6)[...,None])
    hot=math.exp(-max(0,t-17.75)*2.6) if t>17.6 else 0   # the name is lit by the strike, then cools to cream
    if hot>.02: y=np.minimum(1.,y+(gaussian_filter(T['n'],16*Wd/1080)*hot*.75*n)[...,None]*np.array([.80,.90,1.]))
    col=col*(1-hot)+np.array([1.,1.,1.])*hot
    for q,k in((m,n),(T['l'],l),(T['c'],c)): y=y*(1-(q*k)[...,None])+col*(q*k)[...,None]
    return y
def shimmer(y,f,amt):
    h,w=y.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); s=w/1080; t=f/FPS; v=yy/h; k=amt*s*np.exp(-((v-.50)/.045)**2); k=k*(1-np.exp(-(((xx/w-.53)/.19)**4)-(((v-.55)/.2)**4))); dx=k*(np.sin(yy/(13*s)-t*17+np.sin(xx/(61*s)+t*3)*1.6)+.6*np.sin(yy/(7.3*s)-t*25+xx/(47*s))); dy=.55*k*np.sin(xx/(24*s)+t*11+yy/(31*s)); return np.stack([map_coordinates(y[...,c],[yy+dy,xx+dx],order=1,mode='nearest') for c in range(3)],-1)
# strike, then two return strokes down the same channel; the branches only glow on the first
MAIN=dict(zip(range(420,433),(1,.8,.35,.9,.7,.35,.15,.7,.5,.28,.14,.06,.02))); TWIG=dict(zip(range(420,425),(1,.6,.3,.16,.06)))
def strike(x,f):
    p=f'{a.film}/S_{f:04d}.exr'
    if f not in MAIN or not os.path.exists(p): return x
    m=post.load(p); z=lambda c:np.asarray(Image.fromarray(np.clip(m[...,c],0,1)).resize((x.shape[1],x.shape[0]),Image.LANCZOS)).clip(0,1); k=x.shape[1]/1080
    r_=z(0)*MAIN[f]; g_=z(1)*TWIG.get(f,0); L=r_*16+g_*5; q=r_*1.+g_*.4
    for sg,w in((4,1.6),(16,1.8),(60,2.6)): L=L+gaussian_filter(q,sg*k)*w
    return x+L[...,None]*np.array([.70,.84,1.12],np.float32)
def jolt(y,f):
    """the thunder lands on the camera: a short, decaying knock, with a hair of zoom so no edge shows"""
    d=f-420
    if not 0<=d<22: return y
    k=math.exp(-d/5.); s=y.shape[1]/1080; dx=15*s*k*math.sin(d*2.3+.9); dy=20*s*k*math.cos(d*2.9); z=1+.030*k; h,w=y.shape[:2]; im=[np.asarray(Image.fromarray(y[...,c]).transform((w,h),Image.AFFINE,(1/z,0,w/2*(1-1/z)-dx/z,0,1/z,h/2*(1-1/z)-dy/z),Image.BICUBIC)) for c in range(3)]; return np.stack(im,-1).clip(0,1)
KICK={420:1.62,421:1.30,422:1.05,423:1.28,424:1.12,427:1.18,428:1.08}
def one(f):
    p=f'{a.film}/{f:04d}.exr'
    if not os.path.exists(p): p=f'{a.splash}/{f:04d}.exr'
    if not os.path.exists(p): return f,False
    e=EXP(f)*KICK.get(f,1.); y=post.finish(strike(post.load(p),f),f,e,(Wd,Ht)).astype(np.float32)/255
    for tk_,s_,e_ in(('A',101,108),('E',343,355)):   # the outgoing take melts into the next one
        pt=f'{a.film}/{tk_}_{f:04d}.exr'
        if s_<=f<=e_ and os.path.exists(pt): w_=float(ss(s_-1,e_+1,f)); y=post.finish(post.load(pt),f,1.4 if tk_=='A' else 1.7,(Wd,Ht)).astype(np.float32)/255*(1-w_)+y*w_
    if False: y=shimmer(y,f,2.6*float(ss(30,44,f)))
    y=titles(jolt(y,f),f); y=y*(1-ss(23.47,23.9,f/FPS)); Image.fromarray((np.clip(y,0,1)*255+.5).astype(np.uint8)).save(f'{TMP}/{f:04d}.png',compress_level=1); return f,True
TMP=a.out+'_png'
if __name__=='__main__':
    os.makedirs(TMP,exist_ok=True); F=list(range(0,N,a.step)); miss=[f for f,ok in Pool(2).imap(one,[f for f in F if a.first<=f<=a.last],4) if not ok]; print('missing',miss)
    for j,f in enumerate(F): os.replace(f'{TMP}/{f:04d}.png',f'{TMP}/s{j:04d}.png') if a.first<=f<=a.last and f not in miss else None if not a.first<=f<=a.last else os.link(f'{TMP}/s{j-1:04d}.png',f'{TMP}/s{j:04d}.png')
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',f'{FPS}/{a.step}','-i',f'{TMP}/s%04d.png','-i',a.wav,'-c:v','libx264','-b:v','14M','-maxrate','22M','-bufsize','28M','-preset','slow','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-af','aresample=192000,alimiter=limit=0.74:attack=1:release=60:level=false,aresample=48000','-c:a','aac','-b:a','256k','-t','23.9167','-movflags','+faststart',a.out],check=True)
