import cv2,numpy as np,onnxruntime as ort,glob,json,subprocess
B=glob.glob(__import__("os").path.expanduser("~/ve-models/buf/2d106det.onnx"),recursive=True)[0]; L=ort.InferenceSession(B); n=L.get_inputs()[0].name; print(L.get_inputs()[0].shape)
p=subprocess.Popen(["ffmpeg","-v","error","-i","orig.mp4","-vf","fps=30,scale=1080:1920:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=-1)
box=[500,650,900];P=[]
while (b:=p.stdout.read(1080*1920*3)):
    f=np.frombuffer(b,np.uint8).reshape(1920,1080,3)
    for _ in range(4 if not P else 2):
        s=192/(box[2]*1.5);M=np.array([[s,0,96-box[0]*s],[0,s,96-box[1]*s]]);c=cv2.warpAffine(f,M,(192,192)).astype(np.float32).transpose(2,0,1)[None]
        o=L.run(None,{n:c})[0].reshape(-1,2);o=(o+1)*96;o=(o-M[:,2])/s;mn,mx=o.min(0),o.max(0);box=[*(mn+mx)/2,(mx-mn).max()]
    P.append(o)
P=np.array(P);np.save("lm.npy",P);print(P.shape)
i=360;f=cv2.imread(f"f/{i:03d}.webp",-1)[...,:3].copy()
for k,(x,y) in enumerate(P[i]): cv2.circle(f,(int(x),int(y)),4,(0,255,0),-1);cv2.putText(f,str(k),(int(x),int(y)),0,.6,(255,255,0),1)
cv2.imwrite("lm.png",f)
