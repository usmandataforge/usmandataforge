# Motion SFX: the ball lands, and the sound is exactly there
from robot import *; import film, kit
T_=kit.T
W,H,T=820,608,3.2
ROI=(0,0,820,392)
PX=[-.35,1.75,3.85];HIT=[.4,1.2,2.0];COL=[LILAC,MINT,SKY]
def setup(): film.studio(1.0,1.0); film.cardcam(9.6,13,look=(.35,1.0,0),sy=-.37)
def hits(t):
    """time since each landing, wrapped"""
    return [((t-h)%T) for h in HIT]
def ball(t):
    seqs=[(HIT[0],HIT[1],PX[0],PX[1],1.55),(HIT[1],HIT[2],PX[1],PX[2],1.55),(HIT[2],HIT[0]+T,PX[2],PX[0],1.95)]
    for u in(t,t+T):
        for a,b,x0,x1,h in seqs:
            if a<=u<b: k=(u-a)/(b-a);return mix(x0,x1,k),4*h*k*(1-k),(u-a),(b-u)
def fn(t):
    o=[(cyc(),matte(CORAL),np.eye(4))];tau=hits(t);x,y,since,to=ball(t);t=t%T
    # pads
    for i,(px,c) in enumerate(zip(PX,COL)):
        q=1-.45*max(0,math.exp(-9*tau[i])*math.cos(2*math.pi*2.6*tau[i])) if tau[i]<1 else 1
        M=T_(px,0,.55)@S(1+.10*(1-q),q,1+.10*(1-q))
        o.append((cyl(.86,.34,.1),glaze(INK),M@T_(0,.17,0)));o.append((cyl(.72,.12,.05),glaze(c),M@T_(0,.35,0)))
        k=tau[i]/.75
        rr=.9+1.5*out3(k);a=max(0,1-k)
        o.append((torus(1.,.045),glaze(PAPER),T_(px,.02,.55)@S(rr,max(.02,1.1*a),rr) if k<1 else T_(0,-5,0)))
    # the wave
    n=25;o.append((rbox(6.9,.42,.7,.12),glaze(INK),T_(1.75,.21,-1.25)))
    for i in range(n):
        bx=mix(-1.42,4.92,i/(n-1));h=.40+.20*math.sin(i*1.9)**2
        for px,ta in zip(PX,tau):
            d=abs(bx-px);u=ta-d*.13
            if 0<u<1.2: h+=3.3*math.exp(-d*.5)*math.exp(-3.6*u)*(1-math.exp(-26*u))*(.72+.28*math.cos(i*2.3))*(.65+.35*math.cos(u*26))
        o.append((rbox(.175,1.,.26,.08,4),glaze(PAPER if i%2 else '#FFE9E2'),T_(bx,h/2+.42,-1.25)@S(1,h,1)))
    sq=1-.38*math.exp(-22*since)-.30*math.exp(-26*to);st=1+.16*math.exp(-((since-.12)/.08)**2)
    o.append((sphere(.38,40),glaze(MARI),T_(x,.41+.36*sq*st+y,.55)@S(1/math.sqrt(sq*st),sq*st,1/math.sqrt(sq*st))))
    # the listener
    nod=sum(math.exp(-7*u)*(1-math.exp(-40*u)) for u in tau);bob=.06*nod
    tap=max(math.exp(-8*u) for u in tau)
    o+=robot(pos=(-2.95,0,.35),yaw=26,squash=1-bob,head=(4+4*math.sin(2*math.pi*t/T),16*nod-3,5*math.sin(2*math.pi*t/T*1)),happy=1 if (tau[2]<.95) else 0,phones=True,lh=(-.79,1.62,.18),rh=(.95+.05*nod,.92-.35*tap+.2*math.sin(2*math.pi*t/T),.55),rf=(.24,.0,.12),rfr=-18*(1-tap),look=(.05,-.01),blink=1 if .92<t<1.0 else 0)
    return o

