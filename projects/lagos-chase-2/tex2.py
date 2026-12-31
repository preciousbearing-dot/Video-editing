"""Extra painted textures for Lagos 2: expressway road, signs, billboards, danfo slogans, market goods. No real brands."""
import sys,os,random,numpy as np
D0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(D0,'..','lagos-chase'))
import tex as T; from PIL import Image,ImageDraw,ImageFilter
D=D0+'/assets/tex'; os.makedirs(D,exist_ok=True); F=T.font
def road():
    n=2048; g=T.noise(n,7,31); g2=T.noise(n,4,17); r=np.random.RandomState(5); grain=r.rand(n,n); a=.062+.04*g+.035*(grain-.5)*(.5+g)
    x=np.arange(n)/n*14
    for w in (.95,2.6,4.45,6.1,7.95,9.6,11.45,13.1): a*=1-.20*np.exp(-((x-w)/.36)**2)[None]
    rgb=a[...,None]*np.array([.97,1.0,.93]); X=lambda m:m/14*n
    im=Image.new('L',(n,n)); d=ImageDraw.Draw(im)
    for m in (3.5,7,10.5):
        for y in range(0,n,n//3): d.rectangle([X(m)-11,y,X(m)+11,y+int(n*.13)],fill=255)
    y2=Image.new('L',(n,n)); d=ImageDraw.Draw(y2)
    for m in (.35,13.65): d.rectangle([X(m)-11,0,X(m)+11,n],fill=255)
    worn=np.clip((g2*.6+grain*.35+g*.5-.36)*3,0,1)
    for q,c in ((im,(.72,.72,.70)),(y2,(.75,.47,.05))): k=(np.asarray(q)/255.*worn)[...,None]; rgb=rgb*(1-k)+np.array(c)*k
    cr=Image.new('L',(n,n)); d=ImageDraw.Draw(cr); R=random.Random(13)
    for _ in range(20):
        px,py=R.random()*n,R.random()*n; q=R.random()*6.28
        for _ in range(60): q+=R.uniform(-.5,.5); a_,b_=px+16*np.cos(q),py+16*np.sin(q); d.line([(px,py),(a_,b_)],fill=190,width=2); px,py=a_,b_
    for _ in range(6): px,py=R.random()*n,R.random()*n; d.rectangle([px,py,px+R.randint(120,420),py+R.randint(150,600)],outline=150,width=5)
    d.rectangle([0,n//2-7,n,n//2+7],fill=230)   # deck joint
    rgb*=1-.6*(np.asarray(cr)/255.)[...,None]
    Image.fromarray((np.clip(rgb,0,1)**(1/2.2)*255).astype(np.uint8)).save(D+'/road2.png')
def fit(d,t,w,s):
    while d.textlength(t,font=F(s))>w: s-=2
    return F(s)
def sign(name,lines,arrow='↑'):
    W,H=1024,384; im=Image.new('RGB',(W,H),(8,48,128)); d=ImageDraw.Draw(im); d.rounded_rectangle([14,14,W-14,H-14],26,outline=(240,240,240),width=9)
    for i,l in enumerate(lines): d.text((60,H*(i+.5)/len(lines)),l,font=fit(d,l,W-240,110),fill=(245,245,245),anchor='lm')
    cx=W-105; d.polygon([(cx,70),(cx-52,150),(cx-18,150),(cx-18,310),(cx+18,310),(cx+18,150),(cx+52,150)],fill=(245,245,245)); im.save(f'{D}/{name}.png')
def ojo():
    W,H=2048,768; y,x=np.mgrid[0:H,0:W]; b=np.exp(-(((x-1480)/520.)**2+((y-420)/330.)**2)); a=np.stack([.16+.95*b,.035+.42*b,.02+.08*b],-1); im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([1330,250,1630,690],36,fill=(236,150,50),outline=(255,225,170),width=10); d.rectangle([1410,150,1550,250],fill=(130,44,20)); d.ellipse([1405,400,1555,590],fill=(255,205,95)); d.polygon([(1480,300),(1412,460),(1548,460)],fill=(255,205,95))
    d.text((120,330),"ÒJÒ",font=F(330),fill=(255,232,196),anchor='lm'); d.text((130,585),"THE FIRST RAIN",font=F(88),fill=(255,196,120),anchor='lm'); im.save(D+'/ad1.png')
def study():
    W,H=2048,768; im=Image.new('RGB',(W,H),(14,84,92)); d=ImageDraw.Draw(im)
    for i in range(0,W,64): d.line([(i,0),(i,H)],fill=(22,102,110),width=3)
    for i in range(0,H,64): d.line([(0,i),(W,i)],fill=(22,102,110),width=3)
    d.text((110,300),"StudyFolio",font=F(230),fill=(255,250,235),anchor='lm'); d.text((118,520),"MATHS, SOLVED BY YOU",font=F(92),fill=(255,205,80),anchor='lm'); d.text((1790,400),"∑",font=F(400),fill=(255,205,80),anchor='mm'); im.save(D+'/ad2.png')
def puffs():
    n=256; y,x=np.mgrid[0:n,0:n]/n*2-1; r=np.sqrt(x*x+y*y); o=np.zeros((n*2,n*2),np.float32)
    for k in range(4): q=T.noise(n,2,60+k); o[(k//2)*n:(k//2+1)*n,(k%2)*n:(k%2+1)*n]=np.clip(1-r,0,1)**1.7*(.45+.75*q)
    Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)).save(D+'/puff2.png')
def small():
    for n,t,c,k in (('slogan1','NO CONDITION IS PERMANENT',(20,20,20),(214,140,8)),('slogan2','E GO BETTER',(150,10,10),(214,140,8)),('route1','OSHODI - CMS',(255,255,255),(20,20,24)),('route2','IYANA IPAJA',(255,255,255),(130,14,14))):
        im=Image.new('RGB',(768,128),k); d=ImageDraw.Draw(im); d.text((384,64),t,font=fit(d,t,720,92),fill=c,anchor='mm'); im.save(f'{D}/{n}.png')
    im=Image.new('RGB',(512,512),(3,4,5)); d=ImageDraw.Draw(im); d.arc([40,90,472,522],150,390,fill=(235,60,30),width=10)   # rev counter
    for i in range(9):
        a=np.radians(150+30*i); c,s=np.cos(a),np.sin(a); d.line([(256+c*190,306+s*190),(256+c*160,306+s*160)],fill=(235,235,235),width=7); d.text((256+c*128,306+s*128),str(i),font=F(36),fill=(230,230,230) if i<7 else (255,60,30),anchor='mm')
    a=np.radians(338); d.line([(256,306),(256+np.cos(a)*175,306+np.sin(a)*175)],fill=(255,70,30),width=10); d.text((256,372),"151",font=F(92),fill=(255,255,255),anchor='mm'); d.text((256,436),"km/h",font=F(30),fill=(180,180,180),anchor='mm'); im.save(D+'/dial.png')
def keke():
    W,H=1024,352; im=Image.new('RGB',(W,H),(9,9,10)); d=ImageDraw.Draw(im); R=random.Random(4)
    for y,t in ((98,'NO CONDITION'),(252,'IS PERMANENT')):   # painted by hand: every letter sits a little differently
        f=fit(d,t,W-90,150); L=d.textlength(t,font=f); x=(W-L)/2
        for c in t:
            w=d.textlength(c,font=f); g=Image.new('L',(260,260)); ImageDraw.Draw(g).text((130,130),c,font=f,fill=255,anchor='mm'); g=g.rotate(R.uniform(-2.5,2.5)); q=(int(x+w/2-130),int(y-130+R.uniform(-5,5))); im.paste((150,20,12),(q[0]+6,q[1]+6),g); im.paste((255,196,34),q,g); x+=w
    a=np.asarray(im).astype(np.float32); n=T.noise(1024,6,9)[:H,:W,None]; Image.fromarray(np.clip(a*np.clip(.45+1.0*n,0,1),0,255).astype(np.uint8)).save(D+'/keke_back.png')
    im=Image.new('RGB',(1024,160),(196,104,4)); d=ImageDraw.Draw(im); d.text((512,80),'E GO BETTER',font=fit(d,'E GO BETTER',940,120),fill=(16,14,12),anchor='mm'); im.save(D+'/keke_side.png')
if __name__=='__main__': road(); sign('sign1',['OWORONSHOKI','3RD MAINLAND BR.']); sign('sign2',['OSHODI','IKEJA']); sign('sign3',['LAGOS ISLAND','YABA']); ojo(); study(); puffs(); small(); keke(); print(sorted(os.listdir(D)))
