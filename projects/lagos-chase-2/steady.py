"""Steady light: each frame is averaged with its neighbours, moved along the motion between them. Where something really changed (a passing car, a police flash), the neighbour is ignored."""
import numpy as np, cv2
tm=lambda c:np.log1p(4*np.clip(c,0,60))
G=lambda c:np.clip(c.mean(-1)/np.log1p(240)*255*1.9,0,255).astype(np.uint8)
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def blend(cur,others,sig=.26):
    """cur: picture (linear light); others: neighbours, nearest first"""
    h,w=cur.shape[:2]; a=tm(cur); ga=G(a); y,x=np.mgrid[0:h,0:w].astype(np.float32); acc=a.copy(); W=np.ones((h,w,1),np.float32); k=max(1.2,3.2*h/1920)
    for i,o in enumerate(others):
        b=tm(o); f=DIS.calc(cv2.GaussianBlur(ga,(0,0),1.),cv2.GaussianBlur(G(b),(0,0),1.),None); f=cv2.GaussianBlur(f,(0,0),1.5); b=cv2.remap(b,x+f[...,0],y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        d=cv2.GaussianBlur(np.abs(a-b).max(-1),(0,0),k); fast=np.hypot(f[...,0],f[...,1])/(h*.012); m=(np.exp(-(d/sig)**2)*np.exp(-fast**2)).astype(np.float32)[...,None]; inside=((x+f[...,0]>=0)&(x+f[...,0]<w)&(y+f[...,1]>=0)&(y+f[...,1]<h))[...,None]; m=m*inside; acc+=b*m; W+=m
    return np.expm1(acc/W)/4
