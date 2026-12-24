# Ultimate 3D Animation Studio: a dance on a lit stage while the camera rides its rail
from robot import *; import film, kit
T_=kit.T
SPP=6
W,H,T=820,608,4.0;ROI=(0,0,820,392);BLOOM=.13
def setup(): film.studio(.92,.92,rim=9); film.cardcam(10.3,15,look=(.1,1.42,0),sy=-.35)
PAL=[MARI,CORAL,MINT,SKY,PAPER]
def moviecam(M):
    o=[];k=glaze(INK);a=lambda m,mt,X:o.append((m,mt,M@X))
    a(rbox(.62,.62,1.0,.12),k,T_(0,0,0));a(cyl(.22,.42,.05),glaze(CORAL),T_(0,-.03,.66)@RX(90));a(cyl(.17,.04,.015),mat('#0A1038',.05,.08),T_(0,-.03,.88)@RX(90));a(cyl(.27,.09,.03),glaze(CORAL),T_(0,-.03,.9)@RX(90)@S(1,.4,1))
    for z,r in((.26,.34),(-.42,.40)): a(cyl(r,.2,.05),glaze(MARI),T_(0,.31+r*.82,z)@RZ(90));a(cyl(r*.36,.24,.03),k,T_(0,.31+r*.82,z)@RZ(90))
    a(sphere(.05),glow('#FF4A3A',2.4),T_(.2,.22,.5));return o
def fn(t):
    o=[(cyc(),matte(LILAC),np.eye(4))];b=t/.5;tt=2*math.pi*t/T
    o.append((cyl(2.35,.22,.08,72),glaze(COB),T_(0,.11,0)));o.append((cyl(2.1,.24,.08,72),glaze(PAPER),T_(0,.27,0)))
    beat=math.floor(b+1e-6);f=b-beat
    for i in range(-3,4):
        for j in range(-3,4):
            x,z=i*.52,j*.52
            if math.hypot(abs(x)+.2,abs(z)+.2)>1.98: continue
            def lv(q): return ((i*3+j*5+q*3)%7)<3
            on=mix(1. if lv(beat-1) else 0,1. if lv(beat) else 0,ss(f/.28)) if beat>0 or True else 0
            if beat==0: on=mix(1. if lv(7) else 0,1. if lv(0) else 0,ss(f/.28))
            c=PAL[(i+2*j)%4];e=lin(c)*(.10+1.5*on)
            o.append((rbox(.47,.1,.47,.03),mat(c,.25,.05,emit=tuple(np.round(e,2))),T_(x,.40+.02*on,z)))
    # eight-count: sway, sway, arms, arms, twist x2, jump spin
    bounce=abs(math.sin(math.pi*b));sway=math.sin(math.pi*b)
    y=.44;yaw=8*math.sin(tt);lh=rh=None;tilt=9*sway;hr=(-8*sway,-3+5*bounce,-9*sway);sq=1-.09*(1-bounce);happy=0;lf=(-.22,.0,.05);rf=(.22,.0,.05);jump=0
    A=lambda k:ss(k)
    up=lambda s,a:(s*mix(.86,.72,a),mix(.62,2.0+.12*bounce,a),.25)
    if b<2: L_=.45+.45*sway;R__=.45-.45*sway
    elif b<4: L_=A((b-2)/.35)*(1 if sway>-9 else 0);R__=L_
    elif b<6: k=b-4;L_=.5+.5*math.cos(math.pi*k);R__=.5-.5*math.cos(math.pi*k)
    else: L_=R__=1
    if b<.3: q=b/.3;L_=mix(1,L_,ss(q));R__=mix(1,R__,ss(q))
    if 2<=b<2.3: q=(b-2)/.3;L_=mix(.45,1,ss(q));R__=mix(.45,1,ss(q))
    if 4<=b<4.3: q=(b-4)/.3;R__=mix(1,.5-.5*math.cos(math.pi*(b-4)),ss(q))
    lh=up(-1,L_);rh=up(1,R__)
    if 2<=b<6: happy=1
    if b>=6:
        k=(b-6)/2;happy=1;yaw=8*math.sin(tt)+360*sss((k-.12)/.62);jump=.74*4*cl((k-.14)/.6)*(1-cl((k-.14)/.6));tilt*=1-ss(k*6)*(1-ss((k-.85)/.15));w=math.exp(-((k-.08)/.06)**2)+math.exp(-((k-.80)/.05)**2);sq=1-.22*w+.10*math.sin(math.pi*cl((k-.14)/.6));hr=(0,-4,0) if .15<k<.75 else hr
        lh=(-mix(.72,1.12,math.sin(math.pi*k)),mix(2.0,1.35,math.sin(math.pi*k)),.15);rh=(-lh[0],lh[1],.15);lf=(-.22,.10*jump,.05);rf=(.22,.10*jump,.05)
    if 1<=b<5: rf=(.22+.12*max(0,sway),.16*max(0,sway),.08);lf=(-.22-.12*max(0,-sway),.16*max(0,-sway),.08)
    o+=robot(pos=(.12*sway,y+jump,0),yaw=yaw,tilt=tilt,squash=sq,head=hr,lh=lh,rh=rh,lf=lf,rf=rf,happy=happy,ant=.5*sway,look=(.03*sway,0),blink=1 if .9<b<1.05 else 0)
    # camera on its rail
    a=math.radians(62*math.sin(tt)*.62+0);rr=3.25
    for q in(-.16,.16): o.append((tube(tuple(((rr+q)*math.sin(math.radians(d)),.05,(rr+q)*math.cos(math.radians(d))*.9+.0) for d in range(-78,79,6)),.045,8),glaze(INK),np.eye(4)))
    # it rides at the left so it never hides the dancer
    ang=math.radians(-58+16*math.sin(tt));cx,cz=rr*math.sin(ang),rr*math.cos(ang)*.9;look=math.degrees(math.atan2(-cx,-cz))
    o.append((rbox(.8,.16,.6,.06),glaze(CORAL),T_(cx,.17,cz)@RY(look)));o.append((cyl(.07,1.0,.02),glaze(INK),T_(cx,.7,cz)));o+=moviecam(T_(cx,1.42,cz)@RY(look)@RX(-3-5*jump)@S(.86))
    # soft lamps
    for sx,c,yy in((1,'#FFE2B0',2.75),):
        M=T_(sx*3.35,0,-.9)
        for d in(0,120,240): o.append((tube(((0,.75,0),(.5*math.cos(math.radians(d+30)),.03,.5*math.sin(math.radians(d+30)))),.035,8),glaze(INK),M))
        o.append((cyl(.05,yy-.6,.01),glaze(INK),M@T_(0,.7+(yy-.6)/2,0)));P=M@T_(0,yy,0)@RY(-sx*48)@RX(16);o.append((rbox(1.5,1.15,.34,.12),glaze(INK),P));o.append((plate(1.3,.95,.06,.12,.02),glow(c,1.5+.5*math.sin(2*math.pi*b/2)),P@T_(0,0,.17)))
    return o
