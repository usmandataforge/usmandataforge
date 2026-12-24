# Motion Video Editor: pauses get chopped, clips close up
from robot import *; import film, kit
from tx import svgtex
T_=kit.T
W,H=820,608;ROI=(0,0,820,392);BEAT=1.25;NB=4;T=BEAT*NB
FLOOR='#172268';CW=1.75;PW=.85;COLS=[SKY,MARI,MINT,CORAL]
def setup():
    film.studio(1.15,1.0,rim=11); film.cardcam(10.2,15,look=(0,1.22,0),sy=-.36)
def motif(i):
    c=COLS[i];k=INK
    b={0:f'<path d="M20 110V30A80 80 0 0 1 100 110Z" fill="{k}"/><circle cx="140" cy="60" r="28" fill="#fff"/>',1:f'<path d="M20 110L100 110L60 40Z" fill="{k}"/><path d="M80 110L160 110L120 56Z" fill="#fff"/>',2:f'<rect x="24" y="30" width="60" height="80" fill="{k}"/><path d="M100 30H170A70 70 0 0 1 100 100Z" fill="#fff"/>',3:f'<circle cx="62" cy="70" r="40" fill="{k}"/><rect x="118" y="30" width="44" height="80" fill="#fff"/>'}[i]
    return svgtex(f'clip{i}',190,140,f'<rect width="190" height="140" fill="{c}"/>{b}')
CH=.42            # the chop happens CH seconds into every beat
def items(t):
    v=CW/BEAT;out=[];X0=1.05                    # chop station
    for j in range(-4,7):
        # pause j sits in front of clip j and is chopped at time tj
        tj=CH+BEAT*j;x_l=X0-v*(t-tj)           # left edge of pause j once everything before it is closed
        # open gaps between the station and this pause
        def openw(tc): 
            u=t-tc;return PW*(1-back(u/.22,1.2)) if u>0 else PW
        before=sum(openw(CH+BEAT*i) for i in range(-6,j) )
        out.append((j,x_l+before,openw(tj),t-tj))
    return out
def fn(t):
    o=[(cyc(),matte(FLOOR),np.eye(4))];Z=.75
    o.append((rbox(16,.26,1.25,.1),glaze('#3247C9'),T_(0,.13,Z)));o.append((rbox(16,.06,.2,.025),glaze(PAPER),T_(0,.27,Z+.5)))
    since=(t-CH)%BEAT;to=(CH-t)%BEAT;b=math.floor((t-CH)/BEAT+1e-9)
    for j,x,w,u in items(t):
        # pause block
        if u<=0:
            o.append((rbox(PW-.1,.42,.78,.09),matte('#6A78C8'),T_(x+PW/2,.49,Z)));o.append((rbox(PW*.5,.05,.05,.02),matte('#C9D0FF'),T_(x+PW/2,.5,Z+.4)))
        else: o+= [(rbox(PW-.1,.42,.78,.09),matte('#6A78C8'),T_(0,-6,0)),(rbox(PW*.5,.05,.05,.02),matte('#C9D0FF'),T_(0,-6,0))]
        for q in range(7):   # bits
            if 0<u<.75:
                a=q*51.+j*17;sx=math.cos(math.radians(a))*1.9;sz=math.sin(math.radians(a))*1.0+.5;vy=3.4+1.1*math.sin(q*2.1);yy=.4+vy*u-5.4*u*u
                M=T_(x+PW/2+sx*u,max(.05,yy),Z+sz*u)@RX(500*u+a)@RZ(400*u)@S(max(.02,1-u/.75))
            else: M=T_(0,-6,0)
            o.append((rbox(.17,.17,.17,.05),glaze([ '#6A78C8',PAPER,MARI][q%3]),M))
        c=j%4;jy=.10*ring(u-.16,3.2,9) if u>0 else 0
        o.append((rbox(CW-.08,.98,.86,.1),mat(COLS[c],.18,.05,tx=motif(c)),T_(x+w+CW/2,.76+abs(jy),Z)@RZ(-14*jy)))
    # playhead
    px=-2.9;o.append((rbox(.07,1.75,.07,.03),glow('#FFFFFF',1.1),T_(px,1.05,Z+.55)));o.append((prism(((-.24,.17),(-.24,.02),(0,-.22),(.24,.02),(.24,.17)),.13,.03),glow('#FFFFFF',1.1),T_(px,2.02,Z+.55)))
    # the editor: alternating chops, hand reaches the block exactly on the cut
    n=math.floor((t-CH+.62)/BEAT+1e-9);u=t-CH-n*BEAT;s=1 if n%2==0 else -1
    hit=in3((u+.09)/.09) if u<0 else math.exp(-9*u);wind=ss((u+.55)/.38)*(1-in3((u+.09)/.09)) if u<0 else 0
    up=(.42,2.15,.45);dn=(.36,.16,1.32);rest=(.78,.70,.42)
    if u<-.09:h=mixv(rest,up,ss((u+.55)/.38))
    elif u<0:h=mixv(up,dn,in3((u+.09)/.09))
    elif u<.12:h=dn
    else:h=mixv(dn,rest,ss((u-.12)/.3))
    m=lambda p:(-p[0],p[1],p[2]);other=(.80,.78+.05*math.sin(2*math.pi*t/BEAT),.42)
    rh,lh=(h,m(other)) if s>0 else (other,m(h))
    o.append((rbox(1.5,.5,1.1,.14),glaze('#3247C9'),T_(1.45,.25,-.72)))
    o+=robot(pos=(1.45,.5,-.72),yaw=-6,squash=1-.10*hit+.05*wind,lean=10*hit-7*wind,tilt=-5*s*wind+4*s*hit,head=(-9+3*s*wind,10+7*hit-9*wind,3*s*wind),rh=rh,lh=lh,look=(-.02,-.05+.05*wind),blink=.6*hit)
    return o
