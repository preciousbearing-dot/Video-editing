"""The edit: eleven shots. Every shot says where each car is at time t and where the camera is. Seconds, metres."""
import math
from world import deck, BX, A, LEAF, GAP, ZD
FPS=24   # 144 BPM = 10 frames a beat: every shot length is a multiple of 5 frames, so every cut is on the beat
def ss(a,b,x): u=max(0,min(1,(x-a)/(b-a))); return u*u*(3-2*u)
def mix(a,b,u): return a+(b-a)*u
def nz(t,s=0): return (math.sin(t*5.1+s)+.6*math.sin(t*11.3+s*2.1+1)+.35*math.sin(t*23.7+s*3.7))/1.95
def lane(*k):
    """lane((t,x),(t,x)...) = smooth lane changes"""
    def f(t):
        v=k[0][1]
        for (a,xa),(b,xb) in zip(k,k[1:]): v+= (xb-xa)*ss(a,b,t)
        return v
    return f
def drive(x,y0,v,slip=None,x0=0): return dict(p=lambda t:(x0+(x(t) if callable(x) else x),y0+v*t,0),slip=slip)
L=LEAF*math.cos(A)
def fly(y0,v,x):
    """Real ballistics: follows the deck, leaves the raised leaf, falls under gravity, lands on the far leaf."""
    vy=v*math.cos(A); ta=math.tan(A); zt=ZD+LEAF*math.sin(A)
    def z(y):
        if y<=0: return deck(y)
        b=zt+ta*y-4.905*(y/vy)**2
        return max(b,deck(y)) if y>=GAP else b
    return dict(p=lambda t:(BX+(x(t) if callable(x) else x),y0+vy*t,z(y0+vy*t)),slip=None,bridge=True,air=lambda t:0<y0+vy*t and z(y0+vy*t)>deck(y0+vy*t)+.02)
def corner(y0,v,x=-2.,r=17.,lag=0,slip=-.62):
    a=y0; ys=-r; arc=r*math.pi/2
    def p(t):
        s=v*t; d=ys-a
        if s<d: return (x,a+s,0)
        s-=d
        if s<arc: q=s/r; return (x+r-r*math.cos(q),ys+r*math.sin(q),0)
        return (x+r+s-arc,0,0)
    t0=(ys-a)/v; t1=t0+arc/v
    return dict(p=p,slip=lambda t:slip*ss(t0-.28,t0+.28,t)*(1-ss(t1-.15,t1+.45,t)))
def look(p,q,lens,**k): return dict(p=p,q=q,lens=lens,**k)
def H(c,t): return c['p'](t)
S=[]
def shot(name,dur,cars,cam,**k): S.append(dict(name=name,dur=dur,cars=cars,cam=cam,**k))

# 1 HOOK: buried in the road, the car comes straight at us, whips past, interceptors scream after it
h=drive(lane((0,.1),(.5,1.05),(1.0,.75)),60-.80*41,41); c1=drive(lane((.2,-1.8),(1.2,.6)),60-1.28*42,42); c2=drive(lane((.5,3.0),(1.5,1.2)),60-1.60*42,42)
def cam(t,h=h):
    u=ss(.70,1.08,t); a=math.radians(90+ (1-u)*-180); a=mix(-math.pi/2-.03,math.pi/2+.16,u) # look back, then whip round
    return look((3.1,60,.42),(3.1-math.sin(u*math.pi)*9+math.cos(a)*18*(1-math.sin(u*math.pi)) if 0 else 3.1+18*math.cos(mix(-1.66,-4.55,u)),60+18*math.sin(mix(-1.66,-4.55,u)),1.9-.2*u),mix(58,29,ss(.4,1.0,t)),shake=.10+.75*math.exp(-((t-.80)/.10)**2)+.5*math.exp(-((t-1.28)/.10)**2),focus='hero')
shot('hook',45/FPS,dict(hero=h,cop1=c1,cop2=c2,danfo_1=dict(p=lambda t:(-5.2,44-13*t,0),slip=None,rev=1),sedan_1=drive(5.3,20,12),truck_1=dict(p=lambda t:(-5.2,96-12*t,0),slip=None,rev=1)),cam)

# 2 behind the hero, threading traffic
h=drive(lane((0,2.0),(.15,2.0),(.62,-1.7),(.95,-1.7),(1.45,2.1)),-240,43)
def cam(t,h=h):
    x,y,_=H(h,t-.10); return look((x*.72+.35,y-3.9+.3*t,1.0),(H(h,t)[0]*.9,H(h,t)[1]+7,1.75),23,shake=.34,focus='hero')
shot('weave',40/FPS,dict(hero=h,danfo_1=drive(2.1,-240+43*.72-13*.72,13),truck_1=drive(5.4,-240+43*1.05-11*1.05,11),sedan_1=dict(p=lambda t:(-5.3,-168-13*t,0),slip=None,rev=1),danfo_2=dict(p=lambda t:(-5.4,-140-12*t,0),slip=None,rev=1),sedan_2=drive(5.2,-120,13)),cam)

# 3 wheel and spray, interceptor filling the background
h=drive(lane((0,-1.2),(.9,.4)),60,43); c1=drive(lane((0,1.9),(.9,2.9)),60-10,44.2)
def cam(t,h=h):
    x,y,_=H(h,t); return look((x+1.72,y+3.35,.40),(x+1.0,y+.6,.66),26,shake=.30,focus=(1.0,1.5,.4),fstop=2.2)
shot('wheel',25/FPS,dict(hero=h,cop1=c1),cam)

# 4 running backwards in front of them, traffic slices through the frame
h=drive(lane((0,1.9),(.42,1.9),(.92,-1.5),(1.8,-1.0)),110,42); c1=drive(lane((.2,-1.9),(1.0,-3.9),(1.7,-4.1)),110-9.0,43.6); c2=drive(lane((.5,3.6),(1.3,2.0)),110-13,43.4)
def cam(t,h=h):
    x,y,_=H(h,t-.06); return look((-.9+.35*x,y+11.2-1.6*t,.62),(H(h,t)[0]*.80,H(h,t)[1]-1.5,1.35),31,shake=.32,focus='hero')
shot('front',40/FPS,dict(hero=h,cop1=c1,cop2=c2,danfo_1=drive(2.2,110+42*.62-13*.62+1,13),sedan_1=dict(p=lambda t:(-5.4,190-13*t,0),slip=None,rev=1),truck_1=drive(5.5,150,11)),cam)

# 5 the hit
h=drive(lane((0,-1.0),(.50,-1.0),(.72,-1.95),(1.3,-1.5)),-330,41,slip=lambda t:.13*math.exp(-max(0,t-.52)*5)*(t>.5)); c1=drive(lane((0,2.7),(.22,2.7),(.52,1.25),(.95,2.1)),-330.3,41,slip=lambda t:.09*ss(.2,.45,t)*(1-ss(.5,.8,t)))
def cam(t,h=h):
    y=H(h,t)[1]; return look((.9-.9*t,y+9.2-1.4*t,.80),(.1-.5*ss(.4,.9,t),y+.1,1.35),27,shake=.28+1.3*math.exp(-((t-.55)/.10)**2),focus='hero')
shot('ram',30/FPS,dict(hero=h,cop1=c1,danfo_2=dict(p=lambda t:(-5.4,-280-12*t,0),slip=None,rev=1)),cam,sparks=[(.52,.42,(1.05,1.2,.55),420,(0,-9,1.5),'hero')])

# 6 from the sky
h=drive(lane((0,-1.6),(.5,1.8),(1.0,-1.8),(1.5,-1.2)),-120,43); c1=drive(lane((.1,-1.4),(.7,1.6),(1.25,-1.6)),-120-10,43); c2=drive(lane((.3,3.9),(1.0,2.0)),-120-18,43.5)
def cam(t,h=h):
    y=H(h,t)[1]; return look((2.5-2.2*t,y-15+3*t,27-3*t),(0,y+1,0),30,shake=.12,roll=.16-.16*t,focus='hero')
shot('drone',35/FPS,dict(hero=h,cop1=c1,cop2=c2,danfo_1=drive(-1.9,-120+43*.5-13*.5+2,13),truck_1=drive(5.3,-95,11),sedan_1=drive(2.0,-120+43*1.05-13*1.05+1,13),danfo_2=dict(p=lambda t:(-5.4,-52-12*t,0),slip=None,rev=1),sedan_2=dict(p=lambda t:(-5.3,-88-12*t,0),slip=None,rev=1)),cam)

# 7 the drift
h=corner(-20,20); c1=dict(p=lambda t:(.8,-46+31*t-9.9*max(0,t-1.0)**2,0),slip=lambda t:-1.15*ss(1.05,1.95,t))
def cam(t,h=h):
    x,y,_=H(h,t); return look((15.5+.8*t,-6.0+.3*t,.40),(x+.3,y,1.35),mix(36,21,ss(.75,1.55,t)),shake=.20+.7*math.exp(-((t-1.57)/.12)**2),focus='hero',lag=.05)
shot('drift',45/FPS,dict(hero=h,cop1=c1),cam,smoke=dict(hero=1.0,cop1=.7),wet=.75)

# 8 the bridge is opening
h=fly(-66,33,lane((0,1.0),(.8,-.4))); c1=fly(-66-13,33.5,lane((0,-2.2),(1,-1.8)))
def cam(t,h=h):
    x,y,z=H(h,t); return look((x*1.0+1.1-.4*t,y-5.6,deck(y-5.6)+1.15+.15*t),(x-.1,y+9,z+1.35+.55*t),24,shake=.33,focus='hero')
shot('run',40/FPS,dict(hero=h,cop1=c1),cam,world='bridge',gate=.80,ev=1.25)

def stop(y1,v,T0,x): 
    return dict(p=lambda t:(BX+x,(lambda y:y)(y1-v*T0/2*(max(0,1-t/T0))**2),deck(y1-v*T0/2*(max(0,1-t/T0))**2)),slip=None,bridge=True)
# 9 the jump, slow motion: the camera hangs off the far leaf, the car comes at it and over it
h=fly(-3.5,33,lambda t:-.4+.5*t); R9=.35; q1=stop(-4.2,17,.95,-1.7); q2=stop(-9.5,18,1.25,2.6)
c1=dict(q1,p=lambda t,q=q1:q['p'](t+.42)); c2=dict(q2,p=lambda t,q=q2:q['p'](t+.25))
def cam(t,h=h):
    x,y,z=H(h,t); return look((BX+4.6-.5*t,29.5,15.3),(x+.1,y+.2,z+.55-.25*t),mix(47,20,ss(.30,.96,t)),shake=.05+.25*math.exp(-((t-.98)/.10)**2),focus='hero',fstop=2.8)
shot('jump',70/FPS,dict(hero=h,cop1=c1,cop2=c2),cam,world='bridge',rate=R9,air=1,ev=1.15)

# 10 touchdown
h=fly(40,33,lane((0,-.2),(1,-.9)))
def cam(t,h=h): 
    x,y,z=H(h,t); return look((BX+1.9,69.5,ZD+.42),(x+.35,y,z+1.0),mix(44,22,ss(.1,.80,t)),shake=.10+1.5*math.exp(-max(0,t-.47)*6)*(t>.47)+.6*math.exp(-((t-.90)/.08)**2),focus='hero')
shot('land',25/FPS,dict(hero=h),cam,world='bridge',sparks=[(.475,.40,(0,-1.9,.12),430,(0,-6,2.2),'hero')],land=.475)

# 11 nowhere to go
c1=stop(-4.2,17,.95,-1.7); c1['slip']=lambda t:.20*ss(0,.9,t); c2=stop(-9.5,18,1.25,2.6); c2['slip']=lambda t:-.30*ss(.1,1.2,t)
h=dict(p=lambda t:(BX+1.5,118+33*t,ZD),slip=None,bridge=True)
def cam(t,h=h):
    u=ss(.15,2.3,t); return look((BX+.7-.3*u,-18.5+3.4*u,deck(-18.5+3.4*u)+mix(.8,4.3,u)),(BX+.35,mix(-2,60,u),mix(17.1,18.0,u)),mix(27,30,u),shake=.12*(1-u)+.03,focus='cop1',fstop=5)
shot('edge',60/FPS,dict(cop1=c1,cop2=c2,hero=h),cam,world='bridge',smoke=dict(cop1=.24,cop2=.24),wet=.35)
a=0
for s in S: s['f0']=a; s['n']=round(s['dur']*FPS); a+=s['n']
TOTAL=a
if __name__=='__main__': print(TOTAL,TOTAL/FPS,[(s['name'],s['f0'],round(s['f0']/FPS,3)) for s in S])
