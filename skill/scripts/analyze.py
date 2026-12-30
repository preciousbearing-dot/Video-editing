"""Study any clip before planning. Usage: analyze.py clip.mp4 job/
Writes job/words.json (word timings), job/sheet.png (one frame a second) and prints format, loudness, pauses, cuts, transcript, head room."""
import sys,os,json,subprocess as sp,numpy as np;sys.path.insert(0,os.path.dirname(__file__));import quick_cut as q
v,job=sys.argv[1:3];os.makedirs(job,exist_ok=True)
sh=lambda c:sp.run(c,capture_output=True,text=True)
W,H,D=q.probe(v);fr=sh(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=avg_frame_rate","-of","csv=p=0",v]).stdout.strip();has=bool(sh(["ffprobe","-v","error","-select_streams","a","-show_entries","stream=index","-of","csv=p=0",v]).stdout.strip())
print(f"{W}x{H}  {D:.2f}s  rate {fr}  audio {has}")
if has:
    r=sh(["ffmpeg","-i",v,"-af","ebur128=peak=true","-f","null","-"]).stderr;print("loudness",r[r.rindex(" I:")+3:].split()[0],"LUFS")
    a=q.pcm(v);s=q.speech(a);print("speech spans",[[round(x,2) for x in z] for z in s])
    w=q.transcribe(a,s) if s else [];json.dump(w,open(job+"/words.json","w"),indent=0);print("transcript:"," ".join(f"{x['w']}[{x['s']:.2f}]" for x in w))
r=sh(["ffmpeg","-i",v,"-vf","select='gt(scene,0.25)',metadata=print:file=-","-an","-f","null","-"]).stdout;print("hard cuts",[float(l.split("pts_time:")[1]) for l in r.splitlines() if "pts_time" in l][:60])
n=min(48,max(6,int(D)));c=8 if H>W else 5;sp.run(["ffmpeg","-y","-v","error","-i",v,"-vf",f"fps={n/D:.5f},scale={230 if H>W else 380}:-2,drawtext=text='%{{pts\\:hms}}':fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile={c}x{-(-n//c)}","-frames:v","1",job+"/sheet.png"])
fx,fy=q.face(v,W,H);print(f"typical face centre {fx:.2f},{fy:.2f} of the frame (0,0 = top left). Under 0.35 down with a close face usually means no room for text above the head.")
