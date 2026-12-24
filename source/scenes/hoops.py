# Prompt Motion Studio: one throw, three frames. Sketch, colour, finished.
from robot import *; import film, kit
from kit import _tube
T_=kit.T
SPP=6
W,H,T=820,608,3.2;ROI=(0,0,820,392);BLOOM=.12
def setup(): film.studio(1.0,.98); film.cardcam(9.7,14,look=(.12,1.15,0),sy=-.36)
FX=[-.95,1.0,2.95];FC=[PAPER,COB,CORAL];Y0=1.42
@cached
def hoop(s,r):
    p=[(s/2,0)]+rrect_pts(s,s,.42,8)+[(s/2,0)];v,n,t=_tube(np.array([(x,y,0) for x,y in p]),r,14,False);return v,n,t
@cached
def star(R1,R2,n,d):
    """soft star, drawn as a fan of rounded rays"""
    return _prism([(R1*math.cos(2*math.pi*i/n),R1*math.sin(2*math.pi*i/n)) for i in range(n)],d,.03)
REL=.62;XR=-2.05;XE=6.3;TF=1.95   # release time, start and end x, flight time
def ballpos(t):
    k=(t-REL)/TF;x=mix(XR,XE,k)
    # three shallow hops, touching the floor between the frames
    pts=[(XR,1.95),(-1.55,None)];return x
def path(x):
    fl=.36
    xs=[-2.05,.02,1.97,3.98,6.3];y0=[1.95,fl,fl,fl,fl]
    for i in range(4):
        if x<=xs[i+1] or i==3:
            k=(x-xs[i])/(xs[i+1]-xs[i]);h=[.55,1.12,1.12,1.12][i];return mix(y0[i],y0[i+1],k)+4*h*k*(1-k),min(abs(x-q) for q in xs[1:4])
def fn(t):
    o=[(cyc(),matte(MARI),np.eye(4))];tp=[REL+TF*(fx-XR)/(XE-XR) for fx in FX]
    for i,(fx,c) in enumerate(zip(FX,FC)):
        u=t-tp[i];w=ring(u,2.6,4.2) if u>0 else ring(u+T,2.6,4.2);M=T_(fx,0,0)@RY(-52)@RX(9*w)
        o.append((hoop(2.0,.15),mat(c,.16,.055,emit=round(.9*math.exp(-6*u),2) if u>0 else 0),M@T_(0,1.34,0)@S(1+.05*w)));o.append((rbox(1.0,.24,.72,.1),glaze(INK),M@T_(0,.12,0)))
        for sx in(-1,1): o.append((sphere(.075),glow([SKY,MINT,'#FFE27A'][i],.5+2.2*math.exp(-3*u) if u>0 else .5),M@T_(sx*.3,.13,.36)))
    fly=REL<=t<REL+TF
    if fly:
        x=ballpos(t);y,near=path(x);stage=sum(t>=q for q in tp);sq=1-.30*math.exp(-(near/.16)**2) if x>-1 else 1;v=1+.10*(1-math.exp(-(near/.5)**2))
        M=T_(x,y,0)@S(v/math.sqrt(sq),sq/math.sqrt(v),1)@RZ(-150*(t-REL)*2)
        since=t-tp[stage-1] if stage else 9;pop=1+.35*ring(since,3,8)
    else:
        k=back((t-(REL+TF)-.12)/.35) if t>=REL+TF else 1;k=max(.001,k) if t>=REL+TF+.12 else (.001 if t>=REL+TF else 1);stage=0;M=None;pop=k
    # hand and throw
    if t<REL: a=t/REL;hand=track(t,[(0,(.62,.95,.62)),(.30,(-.15,1.0,.55)),(.44,(-.20,1.12,.5)),(REL,(.98,1.72,.35))],ss)
    else: hand=track(t,[(REL,(.98,1.72,.35)),(REL+.18,(1.05,1.2,.4)),(REL+.75,(.80,.72,.35)),(T-.45,(.80,.72,.35)),(T,(.62,.95,.62))],ss)
    wind=ss(t/.32)*(1-ss((t-.44)/.18)) if t<REL else 0;go=math.exp(-((t-REL-.04)/.16)**2)
    pos=np.array((-3.15,0,.2));yaw=38;Rm=T_(*pos)@RY(yaw)
    if M is None: hp=(Rm@np.array([hand[0]+.05,hand[1]+.36,hand[2]+.05,1]))[:3];M=T_(*hp)
    sp=.40
    if stage==0:
        o.append((sphere(sp,40),matte(PAPER),M@S(pop)))
        for q in(RX(0),RX(90),RZ(90)): o.append((torus(sp+.003,.016),matte(INK),M@S(pop)@q))
        for q in range(8): o.append((sphere(.05),glaze(PAPER),T_(0,-9,0)))
        o.append((torus(sp+.05,.05),glaze(CORAL),T_(0,-9,0)))
    elif stage==1:
        o.append((sphere(sp,40),matte(CORAL),M@S(pop)))
        for q in(RX(0),RX(90),RZ(90)): o.append((torus(sp+.003,.016),matte(INK),T_(0,-9,0)))
        for q in range(8): o.append((sphere(.05),glaze(PAPER),T_(0,-9,0)))
        o.append((torus(sp+.05,.05),glaze(CORAL),T_(0,-9,0)))
    else:
        fin=stage==3
        o.append((sphere(sp,40),glaze(CORAL if not fin else COB),M@S(pop*(1 if not fin else 1.12))))
        for q in(RX(0),RX(90),RZ(90)): o.append((torus(sp+.003,.016),matte(INK),T_(0,-9,0)))
        for q in range(8):
            if fin: d=.32+q*.17;xx=x-d;yy,_=path(xx) if xx>tpx(2) else (-9,0);o.append((sphere(.05),glow([PAPER,COB,MINT][q%3],.9),T_(xx,yy+.14*math.sin(q*2.4+t*9),.12*math.cos(q*3.1))@S(1.35*(1-q/9))))
            else: o.append((sphere(.05),glaze(PAPER),T_(0,-9,0)))
        o.append((torus(sp+.09,.055),glaze(PAPER if not fin else MINT),M@S(pop*(1 if not fin else 1.12))@RZ(24)))
    follow=cl((t-REL)/TF) if t<REL+TF else 1-ss((t-REL-TF)/.5)
    o+=robot(pos=pos,yaw=yaw,rh=hand,lh=(-.80,.72-.1*go+.35*wind,.25+.25*go),lean=-7*wind+12*go,tilt=5*wind-6*go,squash=1-.07*wind+.05*go,head=(-14*wind+16*follow,-2-3*follow,-4*wind),rf=(.24,.0,.12+.10*go),happy=1 if REL+.95<t<REL+TF+.35 else 0,look=(.05*follow,0),ant=-.6*go+.3*wind,blink=1 if T-.36<t<T-.28 else 0)
    return o
def tpx(i): return FX[i]
