import sys;sys.argv=["x"];exec(open("cut.py").read().split('if __name__')[0])
import json
p=subprocess.Popen(["ffmpeg","-v","error","-i","orig.mp4","-vf","fps=30,scale=1080:1920:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=-1)
r=[np.zeros((1,1,1,1),np.float32)]*4;i=0;info=[];num=np.zeros((240,135,3));den=np.zeros((240,135,1))
while (b:=p.stdout.read(1080*1920*3)):
    f=np.frombuffer(b,np.uint8).reshape(1920,1080,3)
    if i==0:
        for _ in range(4): o=S.run(None,dict(src=(f.transpose(2,0,1)[None]/255).astype(np.float32),r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.4],np.float32)));r=o[2:6]
    o=S.run(None,dict(src=(f.transpose(2,0,1)[None]/255).astype(np.float32),r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.4],np.float32)));r=o[2:6];a=o[1][0,0]
    g=grade(f,a); c,al=clean((g*255).astype(np.uint8),a)
    w=(cv2.dilate(a,np.ones((25,25)))<.02).astype(np.float32); s=cv2.resize(w,(135,240),interpolation=cv2.INTER_AREA)[...,None]; num+=cv2.resize(g*w[...,None],(135,240),interpolation=cv2.INTER_AREA); den+=s
    row=np.where(al[2]>.5)[0]; rows=np.where((al>.5).sum(1)>20)[0]; info.append([int(rows[0]),int(row[0]) if len(row) else -1,int(row[-1]) if len(row) else -1])
    cv2.imwrite(f"f/{i:03d}.webp",np.dstack([c[...,::-1]*255,al*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93]); i+=1
json.dump(info,open("info.json","w")); np.savez("wall.npz",num=num,den=den); print(i)
