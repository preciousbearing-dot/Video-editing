import sys;sys.argv=["x"];exec(open("grade.py").read().split("for n,t in")[0])
p=subprocess.Popen(["ffmpeg","-v","error","-ss","7.2","-t","5.6","-i","orig.mp4","-vf","fps=30,scale=1080:1920:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=-1)
r=[np.zeros((1,1,1,1),np.float32)]*4;i=0;top=[]
while (b:=p.stdout.read(1080*1920*3)):
    f=np.frombuffer(b,np.uint8).reshape(1920,1080,3)
    o=S.run(None,dict(src=(f.transpose(2,0,1)[None]/255).astype(np.float32),r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.3],np.float32)));r=o[2:6];a=o[1][0,0]
    k=i-15
    if k>=0:
        g=(grade(f,a)[...,::-1]*255).astype(np.uint8)
        cv2.imwrite(f"s/g{k:03d}.jpg",g,[1,93])
        rows=np.where((a>.5).sum(1)>20)[0]; top.append(int(rows[0]))
        if k<70: cv2.imwrite(f"s/c{k:03d}.webp",cv2.copyMakeBorder(np.dstack([g,(a*255).astype(np.uint8)]),0,0,200,200,cv2.BORDER_REFLECT_101),[cv2.IMWRITE_WEBP_QUALITY,92])
    i+=1
print(i,top[:70])
