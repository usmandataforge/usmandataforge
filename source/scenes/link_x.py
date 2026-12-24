# X: he has something to say
from links import *
def bubble(o,x,y,w,h,c,s,tail):
    M=T_(x,y,0)@RY(-8)@S(max(.01,s));o.append((plate(w,h,.34,.28,.08),glaze(c),M));o.append((prism(((-.22,.20),(tail*.34,-.34),(.22,.20)),.26,.05),glaze(c),M@T_(tail*w*.28,-h/2,0)));return M
def fn(t):
    o=floor(CORAL);k=2*math.pi*t/T
    s1=(back((t-.35)/.35,2.2) if t>.35 else 0)*(1-in3((t-3.45)/.25));s2=(back((t-1.45)/.35,2.2) if t>1.45 else 0)*(1-in3((t-3.55)/.25))
    M=bubble(o,.85,1.75+.05*math.sin(2*k),2.0,.98,PAPER,s1,-1)
    for q in range(3): o.append((sphere(.14,28),glaze([COB,MINT,MARI][q]),M@T_(-.48+q*.48,.14*max(0,math.sin(2*math.pi*(t*1.25-q*.16))),.22)))
    M=bubble(o,2.35,.80+.05*math.sin(2*k+1),1.5,.80,COB,s2,1)
    for sx in(-1,1): o.append((plate(.13,.22,.06,.05,.02),glow('#6BFFE0',1.4),M@T_(sx*.24,.04,.17)))
    tf=math.floor(t*25+1e-6)/25;talk=1 if .35<tf<1.5 else 0;b=math.sin(2*math.pi*t*3);j=ss((t-1.45)/.2)*(1-ss((t-3.3)/.3))
    o+=robot(pos=(-1.8,.14*j*abs(math.sin(2*k)),.1),yaw=22,sc=.86,rh=mixv((.84,.78,.35),(1.0,1.5,.35),max(talk*.8,j)),lh=mixv((-.8,.7,.25),(-.95,1.7,.15),j),head=(8,-3+3*b*talk,5*math.sin(2*k)),mouth=(.55+.45*b)*talk,happy=1 if j>.5 else 0,blink=1 if .12<t<.2 else 0,ant=.35*math.sin(3*k))
    return o
