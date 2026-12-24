# Glowhance: the shop window. A slow carousel, a glass bottle, and a proud shopkeeper.
from robot import *; import film, kit
from tx import svgtex
import lib
T_=kit.T
W,H,T=1236,480,6.4;ROI=(500,0,1236,480);BLOOM=.10;SPP=8
def setup():
    lights([light_rect((-10,15,12),(1,.8,0),9,9,'#FFF1E2',22),light_rect((9,9,-4),(0,1.4,0),3,6,'#FFE1EA',14)])
    env((.52,.50,.54),(.44,.42,.44),(.26,.24,.24))
    D=24;f=2*math.degrees(math.atan(14.6*H/W/2/D));p=math.radians(12);l=(0,1.62,0);cam((0,l[1]+D*math.sin(p),D*math.cos(p)),l,f,0,D,-1.27,.06)
GL=dict(rough=.02,f0=.05,trans=1,ior=1.38)
def label(k,txt,bg,fg): return svgtex('gl'+k,400,240,f'<rect width="400" height="240" fill="{bg}"/>'+lib.text(txt,200,142,'d5',62,fg,'middle')+f'<rect x="120" y="176" width="160" height="9" rx="4" fill="{fg}" opacity=".5"/>')
def serum(a,s=1.):
    a(lathe(((0,0),(.52,0),(.60,.08),(.60,1.12),(.50,1.36),(.24,1.46),(.24,1.66),(0,1.66)),.09,56),mat('#FF9A82',**GL,absorb=(.10,.85,.95)),np.eye(4))
    a(cyl(.27,.30,.05),glaze(PAPER),T_(0,1.78,0));a(cyl(.16,.16,.04),glaze('#FFFFFF'),T_(0,1.98,0));a(lathe(((0,0),(.17,0),(.19,.20),(.15,.42),(0,.50)),.09,40),glaze(PLUM),T_(0,2.04,0))
    a(plate(.62,.52,.03,.05,.012),mat('#FFF7F2',.4,.04,tx=label('a','glow','#FFF7F2',PLUM)),T_(0,.62,.605))
def jar(a): a(cyl(.50,.52,.12),glaze('#FFF7F2'),T_(0,.27,0));a(cyl(.52,.26,.07),glaze(PLUM),T_(0,.64,0));a(cyl(.505,.10,.02),glaze(CORAL),T_(0,.26,0))
def tubeb(a): a(cyl(.24,.24,.05),glaze(PAPER),T_(0,.12,0));a(rbox(.56,1.25,.40,.19,6),glaze(MARI),T_(0,.86,0));a(rbox(.58,.16,.14,.05),glaze(MARI),T_(0,1.50,0));a(cyl(.13,.05,.02),glaze(PAPER),T_(0,.92,.20)@RX(90))
def pump(a): a(cyl(.40,1.02,.12),glaze(LILAC),T_(0,.51,0));a(cyl(.16,.18,.04),glaze(PAPER),T_(0,1.10,0));a(cyl(.06,.24,.02),glaze(PAPER),T_(0,1.28,0));a(rbox(.50,.13,.22,.05),glaze(PAPER),T_(.12,1.43,0));a(cyl(.405,.30,.02),glaze(PAPER),T_(0,.50,0))
def bar(a): a(rbox(.86,.30,.60,.13,6),glaze(MINT),T_(0,.15,0));a(rbox(.78,.28,.54,.12,6),glaze('#FFF7F2'),T_(.03,.44,0)@RY(18));a(sphere(.16,28),glaze(CORAL),T_(0,.72,0))
def fn(t):
    o=[(cyc(back=-5.5),matte('#FFDCCF'),np.eye(4))];ang=360*t/T
    o.append((cyl(2.95,.20,.08,80),glaze(PLUM),T_(0,.10,0)));o.append((cyl(2.72,.20,.08,80),glaze('#FFF1EA'),T_(0,.26,0)))
    for q in range(24): a_=math.radians(q*15+ang);o.append((sphere(.055,16),glow('#FFD890',.75+.7*max(0,math.sin(2*math.pi*(t*4/T-q/8)))),T_(2.84*math.sin(a_),.20,2.84*math.cos(a_))))
    bobs=[jar,tubeb,pump,bar,jar]
    for i,f in enumerate(bobs):
        a_=ang+i*72;r=1.92;M=T_(0,.36,0)@RY(a_)@T_(0,0,r)@RY(-a_*1.0+20*math.sin(math.radians(a_)))
        u=(t-i*1.28)%T;hp=.42*math.sin(math.pi*u/.7) if u<.7 else 0;sq=1-.12*math.exp(-9*(u-.7))*math.cos(20*(u-.7)) if u>=.7 else 1+.06*math.sin(math.pi*u/.7)
        M=M@T_(0,hp,0)@S(1/math.sqrt(sq),sq,1/math.sqrt(sq));f(lambda m,mt,X,M=M:o.append((m,mt,M@X)))
    o.append((cyl(.98,.62,.08,64),glaze(CORAL),T_(0,.66,0)));o.append((cyl(.88,.08,.03,64),glaze('#FFF7F2'),T_(0,.99,0)))
    M=T_(0,1.02+.03*math.sin(4*math.pi*t/T),0)@RY(16*math.sin(2*math.pi*t/T));serum(lambda m,mt,X:o.append((m,mt,M@X)))
    # pearls in the air
    for q in range(9):
        a_=2*math.pi*(q/9+t/T);r=3.3+.35*math.sin(q*2.3);y=2.5+.75*math.sin(q*1.9)+.14*math.sin(2*math.pi*(2*t/T)+q);o.append((sphere([.16,.10,.22][q%3],28),mat(['#FFF7F2',CORAL,'#FFE3D8'][q%3],.10,.09),T_(r*math.sin(a_),y,r*math.cos(a_)*.75-.4)))
    k=2*math.pi*t/T;wv=ss((t-1.0)/.4)*(1-ss((t-3.2)/.4))
    o+=robot(pos=(-3.95,0,.7),yaw=22+4*math.sin(k),rh=mixv((.92,.98+.05*math.sin(2*k),.45),(1.02,1.55+.08*math.sin(2*math.pi*t*1.25),.35),wv),lh=(-.78,.66+.04*math.sin(2*k),.28),head=(8*math.sin(k),-3+3*math.sin(2*k),5*math.sin(2*k)),tilt=3*math.sin(2*k),squash=1+.015*math.sin(4*k),happy=1 if 1.0<t<3.5 or 4.6<t<5.8 else 0,blink=1 if 4.2<t<4.28 or 6.1<t<6.18 else 0,ant=.3*math.sin(2*k),skin=dict(SKIN,ear=PLUM,hand=CORAL,foot=PLUM,sf0=.018))
    return o
