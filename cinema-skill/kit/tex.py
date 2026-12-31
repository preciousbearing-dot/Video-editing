"""Paints every texture used by the scene (no downloads): rooms behind windows, shop fronts, road, soft puffs."""
import numpy as np, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','tex'); os.makedirs(D,exist_ok=True)
F=next((p for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"] if os.path.exists(p)),None)
def font(s): return ImageFont.truetype(F,s) if F else ImageFont.load_default(s)
def noise(n,oct=5,seed=0,tile=True):
    r=np.random.RandomState(seed); out=np.zeros((n,n),np.float32); a=1
    for o in range(oct):
        k=4*2**o; g=r.rand(k,k).astype(np.float32)
        g=np.pad(g,1,mode='wrap'); im=Image.fromarray((g*255).astype(np.uint8)).resize((int(n*(k+2)/k),)*2,Image.BICUBIC)
        m=int(n/k); out+=a*np.asarray(im)[m:m+n,m:m+n]/255.; a*=.5
    out-=out.min(); return out/out.max()
def rooms():
    N=8;C=192; im=Image.new('RGB',(N*C,N*C)); R=random.Random(4)
    warm=[(255,196,120),(255,214,160),(255,176,92),(226,238,255),(255,232,200),(180,214,255)]
    for j in range(N):
        for i in range(N):
            c=Image.new('RGB',(C,C)); d=ImageDraw.Draw(c); lit=R.random()<.62; w=R.choice(warm); k=R.uniform(.35,1) if lit else R.uniform(.015,.05)
            col=lambda f:tuple(int(min(255,x*k*f)) for x in w)
            for y in range(C): d.line([(0,y),(C,y)],fill=col(.62-.35*y/C))
            d.polygon([(0,0),(C,0),(C*.8,C*.22),(C*.2,C*.22)],fill=col(.85))
            d.polygon([(0,C),(C,C),(C*.8,C*.76),(C*.2,C*.76)],fill=col(.22))
            d.polygon([(0,0),(C*.2,C*.22),(C*.2,C*.76),(0,C)],fill=col(.42))
            if lit:
                if R.random()<.5:
                    for q in (.38,.62): d.rectangle([C*q-14,C*.08,C*q+14,C*.14],fill=(255,250,240))
                else: x=C*R.uniform(.3,.7); d.ellipse([x-9,C*.2,x+9,C*.2+18],fill=(255,240,210))
                for _ in range(R.randint(1,4)):
                    x=R.uniform(.05,.8)*C; h=R.uniform(.15,.42)*C; d.rectangle([x,C*.92-h,x+R.uniform(.1,.25)*C,C*.95],fill=col(R.uniform(.05,.3)))
                if R.random()<.18: # someone at the window
                    x=C*R.uniform(.25,.75); d.ellipse([x-11,C*.42,x+11,C*.42+26],fill=col(.05)); d.rounded_rectangle([x-24,C*.55,x+24,C],10,fill=col(.05))
            q=R.random()
            if q<.35:
                b=R.uniform(.2,.75)*C
                for y in range(0,int(b),6): d.rectangle([0,y,C,y+4],fill=col(.5 if lit else 1.2))
            elif q<.55:
                b=R.uniform(.15,.35)*C
                for x in range(0,int(b),7): d.rectangle([x,0,x+5,C],fill=col(.45)); d.rectangle([C-x-5,0,C-x,C],fill=col(.4))
            c=c.filter(ImageFilter.GaussianBlur(1.3)); d=ImageDraw.Draw(c); d.rectangle([0,0,C-1,C-1],outline=(6,6,7),width=7); d.line([(C/2,0),(C/2,C)],fill=(6,6,7),width=5)
            im.paste(c,(i*C,j*C))
    im.save(D+'/rooms.png')
SHOPS=[("MAMA TOLA KITCHEN",(255,120,40)),("EKO NIGHTS",(255,40,150)),("SUYA 24/7",(255,60,30)),("ZUMA PHONES",(40,190,255)),("BALOGUN FABRICS",(255,200,60)),("PALM & CO",(60,255,170)),("ISLAND BARBERS",(90,140,255)),("LAGOON PHARMACY",(60,255,110)),("OGA AUTO PARTS",(255,170,30)),("CLUB VELA",(190,70,255)),("JOLLOF REPUBLIC",(255,90,50)),("NOVA CINEMA",(80,220,255))]
def shops():
    W,H=768,512; im=Image.new('RGB',(W*4,H*3)); R=random.Random(9)
    for n,(name,c) in enumerate(SHOPS):
        s=Image.new('RGB',(W,H),(10,10,12)); d=ImageDraw.Draw(s); tint=R.choice([(255,226,180),(235,244,255),(255,205,150)])
        shut=n in (4,8)
        if shut:
            for y in range(130,H-20,14): v=30+(y//14%2)*16; d.rectangle([24,y,W-24,y+13],fill=(v,v+2,v+6))
        else:
            for y in range(130,H): f=.95-.6*(y-130)/(H-130); d.line([(24,y),(W-24,y)],fill=tuple(int(x*f) for x in tint))
            for r in range(3):
                y=205+r*85; d.rectangle([30,y,W-30,y+6],fill=(70,55,45))
                x=36
                while x<W-60: w=R.randint(12,40);h=R.randint(22,62); q=R.uniform(.25,1);d.rectangle([x,y-h,x+w,y],fill=tuple(int(q*R.randint(40,255)) for _ in range(3))); x+=w+R.randint(3,16)
            for x in (24,W//3,2*W//3,W-30): d.rectangle([x,125,x+9,H],fill=(12,12,14))
            for _ in range(2): x=R.randint(80,W-90); d.ellipse([x-15,270,x+15,306],fill=(16,12,10)); d.rounded_rectangle([x-30,308,x+30,H],12,fill=(18,14,14))
        s=s.filter(ImageFilter.GaussianBlur(1)); d=ImageDraw.Draw(s)
        d.rectangle([10,8,W-10,118],fill=tuple(int(x*.14) for x in c)); fs=74
        while d.textlength(name,font=font(fs))>W-60: fs-=2
        g=Image.new('RGB',(W,H)); ImageDraw.Draw(g).text((W/2,63),name,font=font(fs),fill=c,anchor='mm')
        a=np.asarray(s).astype(int)+np.asarray(g.filter(ImageFilter.GaussianBlur(9))).astype(int); s=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
        ImageDraw.Draw(s).text((W/2,63),name,font=font(fs),fill=tuple(min(255,int(x*.6+130)) for x in c),anchor='mm')
        im.paste(s,((n%4)*W,(n//4)*H))
    im.save(D+'/shops.png')
def road():
    """14 m wide x 28 m long tile. RGB albedo, separate gloss map (white = smooth water)."""
    n=2048; g=noise(n,7,1); g2=noise(n,4,7); r=np.random.RandomState(2); grain=r.rand(n,n)
    a=.045+.03*g+.035*(grain-.5)*(.5+g)
    for w in (1.9,5.1,8.9,12.1):   # darker, polished wheel tracks
        x=np.arange(n)/n*14; a*=1-.22*np.exp(-((x-w)/.45)**2)[None]
    rgb=np.repeat(a[...,None],3,2); im=Image.new('L',(n,n)); d=ImageDraw.Draw(im); X=lambda m:m/14*n
    for m in (3.5,10.5):
        for y in range(0,n,n//4): d.rectangle([X(m)-10,y,X(m)+10,y+int(n*.107)],fill=255)
    m2=Image.new('L',(n,n)); d2=ImageDraw.Draw(m2)
    for o in (-.16,.16): d2.rectangle([X(7+o)-8,0,X(7+o)+8,n],fill=255)
    for m in (.25,13.75): d.rectangle([X(m)-8,0,X(m)+8,n],fill=255)
    worn=np.clip((g2*.6+grain*.35+g*.5-.42)*3,0,1)
    rgb=rgb*(1-(np.asarray(im)/255.*worn)[...,None])+np.array([.62,.62,.6])*(np.asarray(im)/255.*worn)[...,None]
    rgb=rgb*(1-(np.asarray(m2)/255.*worn)[...,None])+np.array([.7,.42,.04])*(np.asarray(m2)/255.*worn)[...,None]
    cr=Image.new('L',(n,n)); d=ImageDraw.Draw(cr); R=random.Random(3)
    for _ in range(26):
        x,y=R.random()*n,R.random()*n; q=R.random()*6.28
        for _ in range(60): q+=R.uniform(-.5,.5); x2,y2=x+16*np.cos(q),y+16*np.sin(q); d.line([(x,y),(x2,y2)],fill=200,width=2); x,y=x2,y2
    for _ in range(5): x,y=R.random()*n,R.random()*n; d.rectangle([x,y,x+R.randint(120,420),y+R.randint(150,600)],outline=170,width=5)
    rgb*=1-.6*(np.asarray(cr)/255.)[...,None]
    Image.fromarray((np.clip(rgb,0,1)**(1/2.2)*255).astype(np.uint8)).save(D+'/road.png')
    h=np.clip(.5+.5*(grain-.5)*.8+.3*(g-.5)-.5*np.asarray(cr)/255.,0,1); Image.fromarray((h*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)).save(D+'/road_h.png')
def puffs():
    n=256; y,x=np.mgrid[0:n,0:n]/n*2-1; r=np.sqrt(x*x+y*y); o=np.zeros((n*2,n*2),np.float32)
    for k in range(4):
        q=noise(n,5,20+k); a=np.clip(1-r,0,1)**1.3*np.clip(q*2.1-.55+.35*(1-r),0,1); o[(k//2)*n:(k//2+1)*n,(k%2)*n:(k%2+1)*n]=a
    Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(D+'/puff.png')
def far():
    N=64;C=16; R=random.Random(8); im=Image.new('RGB',(N*C,N*C),(3,4,6)); d=ImageDraw.Draw(im); warm=[(255,190,110),(255,214,160),(215,232,255),(255,170,90),(190,215,255)]
    for j in range(N):
        band=R.random(); base=R.choice(warm)
        for i in range(N):
            p=.75 if band<.10 else .20
            if R.random()<p: c=base if band<.10 else R.choice(warm); k=R.uniform(.12,1)**1.6; d.rectangle([i*C+2,j*C+4,i*C+C-3,j*C+C-3],fill=tuple(int(x*k) for x in c))
            else: d.rectangle([i*C+2,j*C+4,i*C+C-3,j*C+C-3],fill=(6,8,11))
    im.save(D+'/far.png')
if __name__=='__main__': far();rooms();shops();road();puffs();print(os.listdir(D))
