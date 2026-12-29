FLY=[3.72,4.02,4.32,4.60,4.84]
COM=[9.84,10.26,10.50,10.82,11.06,11.30,11.56,11.80,12.02]
w=lambda t:O(t)-.05
for i,t in enumerate([.16,.48,.88,1.20]): S(w(t),"kick/190551.mp3",-9+i,rate=1+.06*i);S(w(t),"whoosh_fast/59995.mp3",-20,pan=[-.6,.6,-.6,.6][i],peak=True)
S(w(3.20),"click/687105.mp3",-14)
for i,t in enumerate(FLY): S(w(t),["card/84322.mp3","paper_slide/648387.mp3","card/651514.mp3","card/554208.mp3","paper_slide/648387.mp3"][i],-13,pan=[-.6,.6,0,-.6,.6][i],mx=.45,peak=True)
S(w(5.04),"whoosh_fast/877978.mp3",-15,peak=True);S(w(5.10),"can_open/386887.mp3",-12,mx=1.0)
S(w(5.76),"spray/536407.mp3",-13,mx=.7);S(w(5.76),"whoosh_soft/802465.mp3",-20,peak=True)
S(w(6.40),"stamp/683031.mp3",-9);S(w(7.35),"whoosh_soft/742833.mp3",-17,peak=True)
S(w(8.88),"bass_drop/475005.mp3",-13,mx=.75);S(O(9.60),"shutter/539132.mp3",-5)
for i,t in enumerate(COM): S(w(t),"pop/447910.mp3",-14,pan=[-.6,.6,-.5,.5,-.7,.7,-.4,.5,0][i%9],rate=1+.05*(i%5))
S(w(12.48),"tape_stop/881747.mp3",-15,mx=.5)
S(w(15.44),"impact/882994.mp3",-11);S(w(18.08),"impact/879272.mp3",-10)
MUTES=[(O(8.86),O(9.60)+FZ,0),(O(12.44),O(14.05),0),(O(14.05),O(18.0),.7),(O(18.0),O(19.3),0)]
