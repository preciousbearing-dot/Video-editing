"""Fast rough cut: pauses, fillers, retakes, punch-ins, captions. Usage:
 quick_cut.py plan  raw.mp4 job/            -> job/words.json + job/edl.json (edit edl.json by hand or by Claude)
 quick_cut.py render raw.mp4 job/ out.mp4 [--behind "BIG WORD" start end]   (times are in the FINISHED video)
"""
import sys, json, subprocess, re, os, glob
import numpy as np
M=os.environ.get("VE_MODELS",os.path.expanduser("~/ve-models")); SR=16000
FILL={"um","uh","umm","uhm","erm","hmm","mm","uhh","ah","er"}
def run(c): subprocess.run(c,check=True)
def pcm(p):
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32)
def probe(p):
    j=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,avg_frame_rate:stream_side_data=rotation:format=duration","-of","json",p]))
    s=j["streams"][0]; w,h=s["width"],s["height"]
    rot=next((d["rotation"] for d in s.get("side_data_list",[]) if "rotation" in d),0)
    if abs(int(rot))%180==90: w,h=h,w
    return w,h,float(j["format"]["duration"])
def rms(a,hop=160):
    n=len(a)//hop; return 20*np.log10(np.sqrt((a[:n*hop].reshape(n,hop)**2).mean(1))+1e-6)
def speech(a):
    """speech spans from the waveform; threshold adapts to the room noise"""
    d=np.convolve(rms(a),np.ones(3)/3,"same"); lo,hi=np.percentile(d,10),np.percentile(d,95)
    on=d>max(lo+0.3*(hi-lo),hi-35); sp=[]
    for i,v in enumerate(on):
        if v:
            if sp and i*.01-sp[-1][1]<.30: sp[-1][1]=(i+1)*.01
            else: sp.append([i*.01,(i+1)*.01])
    return [s for s in sp if s[1]-s[0]>.08]
def transcribe(a,sp):
    import sherpa_onnx as so
    d=glob.glob(M+"/sherpa*parakeet*/")[0]
    r=so.OfflineRecognizer.from_transducer(d+"encoder.int8.onnx",d+"decoder.int8.onnx",d+"joiner.int8.onnx",d+"tokens.txt",num_threads=os.cpu_count(),model_type="nemo_transducer")
    ch=[]
    for s,e in sp:
        if ch and e-ch[-1][0]<25: ch[-1][1]=e
        else: ch.append([s,e])
    out=[]
    for s,e in ch:
        s=max(0,s-.2); e=e+.2; st=r.create_stream(); st.accept_waveform(SR,a[int(s*SR):int(e*SR)]); r.decode_stream(st)
        T,X=st.result.tokens,st.result.timestamps
        for i,(t,x) in enumerate(zip(T,X)):
            nx=X[i+1] if i+1<len(X) else x+.25
            if t[:1] in " ▁" or not out: out.append(dict(w=t.strip(" ▁"),s=round(s+x,3),e=round(s+min(nx,x+.45),3)))
            else: out[-1]["w"]+=t; out[-1]["e"]=round(s+min(nx,x+.45),3)
    return [w for w in out if w["w"]]
norm=lambda w: re.sub(r"[^a-z0-9']","",w.lower())
def plan(raw,job):
    os.makedirs(job,exist_ok=True); a=pcm(raw); sp=speech(a); W=transcribe(a,sp); n=[norm(w["w"]) for w in W]
    for w,k in zip(W,n): w["cut"]="filler" if k in FILL else ""
    # retakes: same 3+ words said again soon after -> keep the LAST take
    i=0
    while i<len(W):
        for j in range(i+1,min(i+40,len(W)-2)):
            if n[i:i+3]==n[j:j+3] and len(set(n[i:i+3]))>1:
                for k in range(i,j): W[k]["cut"]=W[k]["cut"] or "retake"
                i=j-1; break
        i+=1
    keep=[]
    for w in W:
        if w["cut"]: continue
        # snap to the nearest real speech span so no syllable is clipped
        s,e=w["s"],w["e"]
        if keep and s-keep[-1]["e"]<.35 and not any(x["cut"] and keep[-1]["e"]<=x["s"]<s for x in W): keep[-1]["e"]=e; keep[-1]["t"]+=" "+w["w"]
        else: keep.append(dict(s=s,e=e,t=w["w"]))
    for x in keep:
        for s,e in sp:
            if s<=x["e"]<=e+.05:
                nxt=min([w["s"] for w in W if w["s"]>=x["e"]-.001]+[1e9]); x["e"]=min(e,nxt)
        x["s"]=round(max(0,x["s"]-.07),3); x["e"]=round(x["e"]+.09,3)
    for p,q in zip(keep,keep[1:]):
        if q["s"]<p["e"]: p["e"]=q["s"]=round((q["s"]+p["e"])/2,3)
    for i,x in enumerate(keep): x["zoom"]=[1.0,1.14][i%2]
    json.dump(W,open(job+"/words.json","w"),indent=0); json.dump(keep,open(job+"/edl.json","w"),indent=1)
    kept=sum(x["e"]-x["s"] for x in keep)
    print(f"raw {len(a)/SR:.1f}s -> cut {kept:.1f}s | {len(keep)} segments"); print("CUT:",[(w["w"],w["cut"]) for w in W if w["cut"]]); [print(x["s"],x["e"],x["t"]) for x in keep]
def face(raw,W,H):
    import cv2
    c=cv2.CascadeClassifier(M+"/face.xml") if hasattr(cv2,"CascadeClassifier") else None
    if c is None or c.empty(): return .5,.38
    cap=cv2.VideoCapture(raw); N=int(cap.get(7)); P=[]
    for f in np.linspace(0,max(N-2,0),12):
        cap.set(1,int(f)); ok,im=cap.read()
        if not ok: continue
        k=640/max(im.shape[:2]); g=cv2.cvtColor(cv2.resize(im,None,fx=k,fy=k),6)
        r=c.detectMultiScale(g,1.1,6,minSize=(60,60))
        if len(r): x,y,w,h=max(r,key=lambda r:r[2]); P.append(((x+w/2)/g.shape[1],(y+h/2)/g.shape[0]))
    return tuple(np.median(P,0)) if P else (.5,.38)
def ass(W,edl,w,h,path):
    t=lambda x:f"{int(x//3600)}:{int(x//60)%60:02d}:{x%60:05.2f}"
    fs=int(min(w,h)*.092); out=[]; off=0
    for s in edl:
        for x in W:
            if not x["cut"] and s["s"]-.02<=x["s"]<s["e"]: out.append((x["w"],off+max(0,x["s"]-s["s"]),off+min(x["e"],s["e"])-s["s"]))
        off+=s["e"]-s["s"]
    G=[]
    for x in out:
        if G and len(G[-1])<3 and x[1]-G[-1][-1][2]<.5 and not re.search(r"[.!?,]$",G[-1][-1][0]) and sum(len(y[0]) for y in G[-1])+len(x[0])<17: G[-1].append(x)
        else: G.append([x])
    L=[]
    for gi,g in enumerate(G):
        end=G[gi+1][0][1] if gi+1<len(G) and G[gi+1][0][1]-g[-1][2]<.6 else g[-1][2]+.15
        for i,x in enumerate(g):
            e=g[i+1][1] if i+1<len(g) else end
            tx=" ".join((r"{\c&H3DD6FF&}"+y[0]+r"{\c&HFFFFFF&}") if k==i else y[0] for k,y in enumerate(g))
            pop=r"{\fscx90\fscy90\t(0,80,\fscx100\fscy100)}" if i==0 else ""
            L.append(f"Dialogue: 0,{t(x[1])},{t(e)},C,,0,0,0,,{pop}{tx}")
    mv=int(h*(.24 if h>w else .08))
    open(path,"w").write(f"""[Script Info]
PlayResX: {w}
PlayResY: {h}
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: C,Poppins,{fs},&H00FFFFFF,&H00101010,&H80000000,-1,1,{fs*.07:.1f},{fs*.04:.1f},2,40,40,{mv}
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""+"\n".join(L)); return off
def behind(src,dst,text,t0,t1,W,H,fps=30):
    """put a giant word BEHIND the speaker between t0 and t1"""
    import onnxruntime as ort
    from PIL import Image,ImageDraw,ImageFont
    s=ort.InferenceSession(M+"/rvm.onnx",providers=["CPUExecutionProvider"])
    fp=glob.glob("/usr/share/fonts/truetype/google-fonts/**/Anton-Regular.ttf",recursive=True) or ["/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"]
    z=100; f=ImageFont.truetype(fp[0],z); f=ImageFont.truetype(fp[0],int(z*W*.92/f.getlength(text)))
    im=Image.new("L",(W,H)); ImageDraw.Draw(im).text((W/2,H*.20),text,255,f,anchor="mm"); A0=np.asarray(im,np.float32)[...,None]/255
    rd=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=-1)
    wr=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-i",src,"-map","0:v","-map","1:a","-c:a","copy","-c:v","libx264","-crf","17","-preset","veryfast","-pix_fmt","yuv420p",dst],stdin=-1)
    rec=[np.zeros((1,1,1,1),np.float32)]*4; i=0; col=np.array([255,214,61],np.float32)
    while (b:=rd.stdout.read(W*H*3)):
        t=i/fps
        if t0-.3<=t<=t1:
            F=np.frombuffer(b,np.uint8).reshape(H,W,3)
            o=s.run(None,dict(src=(F.transpose(2,0,1)[None]/255).astype(np.float32),r1i=rec[0],r2i=rec[1],r3i=rec[2],r4i=rec[3],downsample_ratio=np.array([512/max(W,H)],np.float32)))
            rec=o[2:6]
            if t>=t0:
                k=min(1,(t-t0)/.25,(t1-t)/.2); k=1-(1-max(k,0))**3
                A=np.roll(A0,int((1-k)*H*.05),0)*k*(1-o[1][0].transpose(1,2,0)); b=(F*(1-A)+col*A).astype(np.uint8).tobytes()
        wr.stdin.write(b); i+=1
    wr.stdin.close(); wr.wait(); rd.wait()
def render(raw,job,out,beh=None):
    W,H,D=probe(raw); W-=W%2; H-=H%2; E=json.load(open(job+"/edl.json")); Wd=json.load(open(job+"/words.json"))
    # cuts sit on whole frames so sound and picture never drift apart
    for x in E: x["e"]=x["s"]+max(1,round((x["e"]-x["s"])*30))/30
    fx,fy=face(raw,W,H); ass(Wd,E,W,H,job+"/cap.ass"); f=["[0:v]fps=30,split=%d"%len(E)+"".join(f"[i{i}]" for i in range(len(E)))+";[0:a]aresample=48000,asplit=%d"%len(E)+"".join(f"[j{i}]" for i in range(len(E)))]
    for i,x in enumerate(E):
        z=x.get("zoom",1); d=x["e"]-x["s"]; cw,ch=int(W/z)//2*2,int(H/z)//2*2; cx=int(min(max(fx*W-cw/2,0),W-cw)); cy=int(min(max(fy*H-ch*.4,0),H-ch))
        n=round(d*30)
        f.append(f"[i{i}]trim=start={x['s']}:duration={d+.1},setpts=PTS-STARTPTS,trim=end_frame={n},crop={cw}:{ch}:{cx}:{cy},scale={W}:{H}:flags=lanczos,setsar=1[v{i}]")
        f.append(f"[j{i}]atrim=start={x['s']}:duration={d:.5f},asetpts=PTS-STARTPTS,apad=whole_dur={d:.5f},afade=t=in:d=0.015,afade=t=out:st={d-.015:.4f}:d=0.015[a{i}]")
    f.append("".join(f"[v{i}][a{i}]" for i in range(len(E)))+f"concat=n={len(E)}:v=1:a=1[v][a]")
    f.append("[v]eq=contrast=1.06:saturation=1.08:gamma=1.02,unsharp=5:5:0.4[vo]")
    f.append("[a]highpass=f=80,afftdn=nr=12:nf=-40,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=3,deesser=i=0.3,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,aresample=48000[ao]")
    open(job+"/graph.txt","w").write(";\n".join(f)); c=job+"/cut.mp4"
    run(["ffmpeg","-y","-v","error","-i",raw,"-filter_complex_script",job+"/graph.txt","-map","[vo]","-map","[ao]","-r","30","-c:v","libx264","-crf","17","-preset","veryfast","-pix_fmt","yuv420p","-c:a","pcm_s16le",job+"/cut.mov"])
    # two-pass loudness: measure, then set to -14 LUFS (what YouTube/TikTok play at)
    r=subprocess.run(["ffmpeg","-i",job+"/cut.mov","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
    m=json.loads(r[r.rindex("{"):r.rindex("}")+1]); g=-14-float(m["input_i"])
    run(["ffmpeg","-y","-v","error","-i",job+"/cut.mov","-c:v","copy","-af",f"volume={g:.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60","-ar","48000","-c:a","aac","-b:a","192k",c])
    if beh: behind(c,job+"/beh.mp4",beh[0],float(beh[1]),float(beh[2]),W,H); c=job+"/beh.mp4"
    run(["ffmpeg","-y","-v","error","-i",c,"-vf",f"ass={job}/cap.ass","-c:v","libx264","-crf","19","-preset","fast","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",out])
if __name__=="__main__":
    a=sys.argv
    if a[1]=="plan": plan(a[2],a[3])
    else: render(a[2],a[3],a[4],a[a.index("--behind")+1:][:3] if "--behind" in a else None)
