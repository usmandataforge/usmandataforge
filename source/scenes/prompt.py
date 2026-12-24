# Prompt Engineering Master: loose parts fly up and land in order, then every part passes
from robot import *; import film, kit
from tx import svgtex
import lib
T_=kit.T
SPP=6
W,H,T=820,608,4.8;ROI=(0,0,820,392)
def setup(): film.studio(1.0,.98); film.cardcam(10.2,13,look=(.2,1.42,0),sy=-.35)
ROW=[('Output',SKY),('Example',LILAC),('Task',MARI),('Role',CORAL)]     # bottom to top
PW,PH=3.7,.60
def label(i):
    n,c=ROW[i];w,h=740,120
    bars={'Role':(300,),'Task':(210,130),'Example':(130,190),'Output':(250,80)}[n];x=330;b=''
    for q in bars: b+=f'<rect x="{x}" y="51" width="{q-20}" height="18" rx="9" fill="{INK}" opacity=".82"/>';x+=q
    return svgtex('lab'+n,w,h,f'<rect width="{w}" height="{h}" fill="{c}"/>'+lib.text(n,42,80,'d7',58,INK)+b,1.6)
ST=.62;UP=.95
def fn(t):
    o=[(cyc(),matte(MINT),np.eye(4))];X=1.75;base=.30
    o.append((rbox(4.3,.3,1.3,.12),glaze(INK),T_(X,.15,0)))
    kick=t-ST;lands=[ST+UP+.12+i*.30 for i in range(4)];wob=0
    for l in lands: wob+=ring(t-l,3.2,8) if t>l else 0
    for i,(n,c) in enumerate(ROW):
        y1=base+PH/2+i*(PH+.03);l=lands[i];rs=np.random.RandomState(i*3+5)
        if t<ST or t>=l:
            u=t-l if t>=l else 9;sq=1-.22*max(0,math.exp(-11*u)*math.cos(2*math.pi*3*u));push=sum(.05*math.exp(-12*(t-q)) for q in lands[i+1:] if t>=q);M=T_(X,y1-push*.5,0)@S(1+.04*(1-sq),sq,1)
        else:
            k=(t-ST)/(l-ST);hgt=[1.15,1.2,1.05,.78][i]+.5*k*(1-k);y=y1+4*hgt*k*(1-k)*(1 if k<.5 else 1);dx=[-1.5,1.35,-.75,.95][i];dz=[.5,-.4,.8,-.2][i];e=math.sin(math.pi*k)
            sp=[1,-1,1,-1][i];rz=sp*360*sss(k);rx=[25,-35,30,-20][i]*e
            M=T_(X+dx*e,y,dz*e)@RZ(rz)@RX(rx)
        o.append((plate(PW,PH,.66,.14,.05),mat(c,.2,.05,tx=label(i)),M))
        # the pass mark
        ck=lands[3]+.42+(3-i)*.17;off=ST-.42+(i)*.05
        if t>=ck: k=back((t-ck)/.26,2.6);kk=max(.001,k)
        elif t<off: kk=1
        elif t<off+.16: kk=max(.001,1-in3((t-off)/.16))
        else: kk=.001
        P=T_(X+PW/2-.02,y1,.40)@RZ(-40*(1-min(1,kk)))@S(kk);o.append((cyl(.235,.12,.045),glaze(COB),P@RX(90)));o.append((tube(((-.10,.0,0),(-.03,-.075,0),(.115,.085,0)),.032,8),glow('#FFFFFF',.9),P@T_(0,0,.075)))
    # stomp, look up, cheer
    st=math.exp(-((t-ST)/.05)**2) if t<ST else math.exp(-7*(t-ST));cr=ss((t-.12)/.3)*(1-in3((t-ST+.12)/.12)) if t<ST else 0
    foot=.55*ss((t-.12)/.32)*(1-in3((t-ST+.10)/.10)) if t<ST else 0
    lookup=ss((t-ST-.05)/.2)*(1-ss((t-lands[2])/.5));ch=lands[3]+.42;joy=ss((t-ch-.35)/.2)*(1-ss((t-T+.32)/.28));hop=joy*abs(math.sin(2*math.pi*(t-ch-.35)/.62))
    lh=mixv((-.80,.68,.25),(-.74,2.0,.2),joy);rh=mixv(mixv((.80,.68,.25),(.92,1.25,.45),lookup),(.74,2.0,.2),joy)
    lh=mixv(lh,(-.95,1.05,.1),cr);rh=mixv(rh,(.95,1.05,.1),cr)
    o+=robot(pos=(-2.55,.30*hop,.35),yaw=24,squash=1-.13*st+.04*cr-.06*joy*(1-min(1,hop*3)),rf=(.24,foot,.14),rfr=-12*(foot>0),tilt=5*cr,head=(10*lookup+4,-17*lookup+7*st,4*math.sin(4*t)*joy),lh=lh,rh=rh,happy=1 if joy>.5 else 0,look=(.05*lookup,.05*lookup),blink=1 if 3.0<t<3.08 else 0,ant=.4*math.sin(9*t)*joy)
    k=(t-ST)/.55;o.append((torus(1.,.05),glaze(PAPER),T_(-2.3,.02,.6)@S(.4+1.5*out3(k),max(.02,1-k),.4+1.5*out3(k)) if 0<k<1 else T_(0,-9,0)))
    return o
