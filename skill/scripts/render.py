"""Render an HTML scene that defines window.DUR (seconds), window.SIZE=[w,h] and async window.render(t).
render.py scene.html out.mp4 [--audio mix.wav] [--fps 60] [--jobs 2] [--range a b]    or    render.py scene.html --stills 0.5 2 7.1  (-> stills.png)"""
import sys,os,subprocess as sp,shutil,tempfile
from playwright.sync_api import sync_playwright
A=sys.argv[1:];url="file://"+os.path.abspath(A[0]);opt=lambda k,d,n=1:(A[A.index(k)+1:A.index(k)+1+n] if n>1 else A[A.index(k)+1]) if k in A else d
exe=next((x for x in map(shutil.which,("google-chrome","chromium","chromium-browser","chrome")) if x),None)
def page(pw):
    b=pw.chromium.launch(executable_path=exe,args=["--no-sandbox","--allow-file-access-from-files"]);g=b.new_page();err=[];g.on("pageerror",lambda e:err.append(str(e)));g.goto(url);g.evaluate("Promise.all([...document.fonts].map(f=>f.load()))");assert not err,err
    w,h=g.evaluate("window.SIZE||[1080,1920]");g.set_viewport_size(dict(width=w,height=h));return b,g
if "--stills" in A:
    ts=[float(x) for x in A[A.index("--stills")+1:]];d=tempfile.mkdtemp()
    with sync_playwright() as pw:
        b,g=page(pw)
        for i,t in enumerate(ts):g.evaluate("t=>render(t)",t);g.screenshot(path=f"{d}/{i:03d}.png")
        b.close()
    c=min(len(ts),8);sp.run(["ffmpeg","-y","-v","error","-i",d+"/%03d.png","-vf",f"scale={2200//c}:-1,tile={c}x{-(-len(ts)//c)}","-frames:v","1","stills.png"],check=True);print("stills.png");sys.exit()
fps=float(opt("--fps",60));out=A[1]
if "--part" in A:
    a,b_=map(int,opt("--part",0,2))
    with sync_playwright() as pw:
        b,g=page(pw);p=sp.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-c:v","mjpeg","-r",str(fps),"-i","-","-c:v","libx264","-crf","16","-preset","veryfast","-pix_fmt","yuv420p",out],stdin=-1)
        for i in range(a,b_):g.evaluate("t=>render(t)",i/fps);p.stdin.write(g.screenshot(type="jpeg",quality=96))
        p.stdin.close();assert p.wait()==0;b.close()
    sys.exit()
with sync_playwright() as pw:b,g=page(pw);D=g.evaluate("window.DUR");b.close()
r=opt("--range",None,2);a,z=(int(float(r[0])*fps),int(float(r[1])*fps)) if r else (0,round(D*fps));n=int(opt("--jobs",2));d=tempfile.mkdtemp();P=[]
for k in range(n):P.append(sp.Popen([sys.executable,__file__,A[0],f"{d}/{k}.mp4","--fps",str(fps),"--part",str(a+(z-a)*k//n),str(a+(z-a)*(k+1)//n)]))
assert all(p.wait()==0 for p in P);open(d+"/l.txt","w").write("".join(f"file {k}.mp4\n" for k in range(n)));au=opt("--audio",None)
sp.run(["ffmpeg","-y","-v","error","-f","concat","-i",d+"/l.txt"]+(["-ss",str(a/fps),"-i",au,"-c:a","aac","-b:a","256k","-shortest"] if au else [])+["-c:v","copy","-movflags","+faststart",out],check=True);print(out,f"{(z-a)/fps:.2f}s at {fps:g} fps")
