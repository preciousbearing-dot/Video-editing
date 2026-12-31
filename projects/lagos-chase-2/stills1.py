"""Step 1 look-dev stills: 0 keke at the roadside, 1 damaged cars on the bridge, 2 helicopter. SHOTS=stills1"""
import math
from geo import B,Byaw,ZD
from shots import ss,mix,nz,FPS,od,oo,bd,bo
park=lambda x,y,yaw,z=.1:dict(p=lambda t:(x,y,z),slip=None,yaw=lambda t:yaw)
S=[]
S.append(dict(name='calm',n=1,world='oshodi',cars=dict(hero=od(1.6,-175,30),cop1=od(-1.9,-196,30),cop2=od(1.2,-208,30),keke_1=park(6.2,21.7,.10,0),keke_2p=park(6.3,2.5,.03,0),danfo_1=od(-5.2,-60,12)),
  smokes=[((10.5,18.2,1.25),46,3.6,.42,.16,(.60,.58,.56),(-1.6,-.6))],
  cam=lambda t:dict(p=(8.3,30.4,1.10),q=(7.8,20.,2.45),lens=25.5,shake=.05,fixed=7.0,fstop=3.2)))
s0=905.
S.append(dict(name='scars',n=1,world='bridge',dmg=dict(hero=2,cop1=1),cars=dict(hero=bd(s0,31,1.9),cop1=bd(s0-10.5,31,4.0),cop2=bd(s0-20,31,-2.0)),heli=1,shaft=.14,
  beam=lambda t:(B(s0-34,-5,17),B(s0-9,1.0,0),.075,.5),bounce=420,cam=lambda t:dict(p=B(s0+31*t+6.1,5.2,.72),q=B(s0+31*t-.75,1.55,1.18),lens=27,shake=.12,focus='hero',fstop=4)))
S.append(dict(name='chopper',n=1,world='bridge',dmg=dict(hero=2,cop1=1),cars=dict(hero=bd(1000,31,1.9),cop1=bd(988,31,-2.3),cop2=bd(976,31,1.6)),heli=1,shaft=.10,moon=.6,ev=1.25,fog=.0012,
  hsim=lambda t:(0,0,0,math.radians(-9),math.radians(9),Byaw(950)+.12),beam=lambda t:(B(950,9,25),B(1000,1.9,0),.055,1.),cam=lambda t:dict(p=B(967,17.5,24.2),q=B(949,6.5,25.0),lens=26,shake=.1,fixed=17.,fstop=5.6)))
a=0
for s in S: s['f0']=a; a+=s['n']
TOTAL=a; BACK=9e9; C=640.
