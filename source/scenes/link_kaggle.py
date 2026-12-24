# Kaggle: he conducts a bar chart
from links import *
B=[(.55,CORAL),(.92,MARI),(.74,MINT),(1.2,LILAC),(1.55,COB)]
def fn(t):
    o=floor(SKY);k=2*math.pi*t/T;o.append((rbox(3.7,.2,1.2,.08),glaze(INK),T_(1.55,.10,0)))
    for i,(h,c) in enumerate(B):
        u=t-.45-i*.16;g=back(u/.4,2.0) if u>0 else 0;d=ss((t-3.25-(4-i)*.05)/.3);v=mix(mix(.22,h,g),.22,d)+.06*math.sin(2*k*2-i*.9)*g*(1-d)
        o.append((rbox(.56,1.,.6,.10),glaze(c),T_(.27+i*.64,.2+v/2,0)@S(1,v,1)))
        if i==4:
            o.append((tile('o',.42,.16,.05),glaze(PAPER),T_(.27+i*.64,.52+v+.10*abs(math.sin(2*k))*g*(1-d),0)@RY(360*sss((t-1.5)/.8))@S(max(.01,g*(1-d)))))
    a=ss((t-.3)/.4)*(1-ss((t-3.2)/.35));b=math.sin(2*math.pi*t*1.5)
    o+=robot(pos=(-1.85,.08*a*abs(b),.1),yaw=24,sc=.86,rh=mixv((.84,.72,.3),(1.0,1.62+.16*b,.35),a),lh=mixv((-.8,.7,.25),(-.95,1.25-.16*b,.25),a),head=(6+6*a,-6*a,4*b*a),tilt=3*b*a,happy=1 if 1.1<t<3.1 else 0,blink=1 if .1<t<.18 else 0,ant=.4*b*a)
    return o
