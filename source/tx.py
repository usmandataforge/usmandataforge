import subprocess, numpy as np, cv2, lib
from kit import tex
def svg_rgba(w,h,body,scale=1.):
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'
    r=subprocess.run(['rsvg-convert','-w',str(int(w*scale)),'-h',str(int(h*scale))],input=s.encode(),capture_output=True,check=True).stdout
    a=cv2.imdecode(np.frombuffer(r,np.uint8),cv2.IMREAD_UNCHANGED);return cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA)
def svgtex(key,w,h,body,scale=2.): return tex(key,svg_rgba(w,h,body,scale))
