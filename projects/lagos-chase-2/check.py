"""check.py: proves by geometry that no car runs through another car or the camera. Run before every full render."""
import math,os,importlib; X=importlib.import_module(os.environ.get('SHOTS','shots'))
H=lambda n:dict(h=(1.11,2.4),c=(1.11,2.5),d=(.98,2.42),s=(.9,2.33),t=(1.25,4.4))[n[0]] if n[0]!='k' else (.66,1.34)
def st(c,t):
    p,a,b=c['p'](t),c['p'](t-.03),c['p'](t+.03); v=(b[0]-a[0],b[1]-a[1]); y=math.atan2(-v[0],v[1]) if math.hypot(*v)>.02 else 0
    if c.get('yaw'): y=c['yaw'](t)
    elif c.get('slip'): y-=c['slip'](t)
    return p,y
def cor(p,y,h): c,s=math.cos(y),math.sin(y); return [(p[0]+c*a*h[0]-s*b*h[1],p[1]+s*a*h[0]+c*b*h[1]) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
def pen(A,B):
    m=9
    for P in(A,B):
        for i in range(2):
            ax=(P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]); l=math.hypot(*ax); ax=(ax[0]/l,ax[1]/l); a=[q[0]*ax[0]+q[1]*ax[1] for q in A]; b=[q[0]*ax[0]+q[1]*ax[1] for q in B]; m=min(m,max(a)-min(b),max(b)-min(a))
    return m
for s in X.S:
    r={}
    for f in range(s['n']):
        t=f/24*s.get('rate',1); S={n:(*st(c,t),H(n)) for n,c in s['cars'].items() if not(n=='hero' and t>s.get('vanish',99))}; N=list(S); q=s['cam'](t).get('p')
        for i,a in enumerate(N):
            for b in N[i+1:]:
                if abs(S[a][0][2]-S[b][0][2])<2:
                    m=pen(cor(*S[a]),cor(*S[b])); m>.05 and r.setdefault((a,b),[]).append((f,round(m,2)))
            if q and q[2]-S[a][0][2]<2:
                m=pen(cor(*S[a]),[(q[0]+u,q[1]+v) for u,v in((-.15,-.15),(.15,-.15),(.15,.15),(-.15,.15))]); m>0 and r.setdefault((a,'CAMERA'),[]).append((f,round(m,2)))
    print(s['name'],{k:(v[0][0],v[-1][0],max(z[1] for z in v)) for k,v in r.items()} or 'clean')
