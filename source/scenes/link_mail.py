# Email: the envelope opens and a letter pops up
from links import *
def fn(t):
    o=floor(MARI);k=2*math.pi*t/T
    op=ss((t-.5)/.35)*(1-ss((t-3.1)/.3));up=back((t-.8)/.45,1.6)*(1-ss((t-2.85)/.35)) if t>.8 else 0
    hop=.22*math.sin(math.pi*cl((t-.42)/.3));sq=1-.10*math.exp(-9*(t-.72)) if t>.72 else 1
    M=T_(1.35,.84+hop,0)@RY(-14)@RZ(3*math.sin(2*k))@S(1/math.sqrt(sq),sq,1/math.sqrt(sq))
    o.append((plate(2.0,1.15,.05,.08,.02),glaze('#FFFFFF'),M@T_(0,.05+.66*up,-.06)))
    for q,w in enumerate((1.3,.95)): o.append((rbox(w,.1,.04,.018),glaze([COB,CORAL][q]),M@T_(-.62+w/2-.02,.42+.66*up-q*.24,-.025)))
    o.append((plate(2.35,1.45,.10,.12,.04),glaze(PAPER),M@T_(0,0,-.17)));o.append((plate(2.35,1.45,.12,.12,.04),glaze(PAPER),M@T_(0,-.16,.08)@S(1,.78,1)))
    F=M@T_(0,.50,.15 if op<.5 else -.02)@RX(-176*op)
    o.append((prism(((-1.10,0),(0,-.74),(1.10,0)),.07,.025),glaze(CORAL),F));o.append((cyl(.15,.08,.03),glaze(COB),F@T_(0,-.60,.05)@RX(90)))
    w=math.sin(2*math.pi*t*1.75);j=ss((t-.8)/.2)*(1-ss((t-3.0)/.3))
    o+=robot(pos=(-1.75,.10*j*abs(math.sin(2*k)),.1),yaw=20,sc=.86,rh=mixv((.86,.95,.45),(.98,1.45,.4),j),lh=mixv((-.8,.7,.25),(-1.0+.2*w,1.85,.15),j),head=(8,-4*j,5*math.sin(2*k)),tilt=3*math.sin(2*k),happy=1 if j>.5 else 0,blink=1 if 3.5<t<3.58 else 0,ant=.4*w*j)
    return o
