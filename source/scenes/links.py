# Shared stage for the three small link cards
from robot import *; import film, kit
T_=kit.T
W,H,T=542,336,4.0;ROI=(0,0,542,212);SPP=10
def setup(): film.studio(1.0,.98); film.cardcam(7.3,12,W=W,H=H,look=(0,1.05,0),sy=-.36)
def floor(c): return [(cyc(),matte(c),np.eye(4))]
