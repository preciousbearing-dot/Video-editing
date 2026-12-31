import parselmouth as pm,numpy as np,glob,os
from parselmouth.praat import call
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../projects/ojo-first-rain/voice/')
def segs(s,th=-32,gap=.16):
    I=s.to_intensity(60,.01); x=I.values[0]; t=I.xs(); on=x>x.max()+th; out=[]; a=None
    for i,o in enumerate(on):
        if o and a is None: a=t[i]
        if not o and a is not None: out.append([a,t[i]]); a=None
    if a is not None: out.append([a,t[-1]])
    m=[]
    for q in out:
        if m and q[0]-m[-1][1]<gap: m[-1][1]=q[1]
        else: m.append(q)
    return [q for q in m if q[1]-q[0]>.12]
def an(s,a,b):
    P=s.to_pitch(.005,55,200); F=s.to_formant_burg(.005,5,4200,.025); T=np.arange(a,b,.01); f=np.array([P.get_value_at_time(t) for t in T]); I=s.to_intensity(60,.005); it=np.array([I.get_value(t) for t in T]); 
    f1=np.array([F.get_value_at_time(1,t) for t in T]); f2=np.array([F.get_value_at_time(2,t) for t in T]); n=len(T)
    pr=lambda x:' '.join('%4.0f'%v if v==v else '   -' for v in x[::max(1,n//14)])
    print(f'   {a:5.2f}-{b:5.2f} dur {b-a:.2f}\n     f0 {pr(f)}\n     F1 {pr(f1)}\n     F2 {pr(f2)}\n     dB {pr(it)}')
if __name__=='__main__':
    for f in sorted(glob.glob(V+'round2*'))+[V+'round1-algenib.wav']:
        s=pm.Sound(f); S=segs(s); print(os.path.basename(f),'%.2fs'%s.duration,[tuple(np.round(q,2)) for q in S])
        for q in (S if 'yo-' in f else S[:1] if 'mix' in f else S[-2:-1]): an(s,*q)
