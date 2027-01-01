import numpy as np, subprocess
from PIL import Image
import sys
S=sys.argv[1].rstrip('/')+'/'  # inbox folder with stills/ and clips/
L=lambda n:np.asarray(Image.open(S+'stills/'+n+'.png').convert('RGB'),np.float32)
ok,torn=L('res-rotator-cuff-anatomy'),L('anat_tear')
e=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(max((t-a)/(b-a),0),1))
W,H=2688,1512; cx,cy=1800,620
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',S+'clips/anat_tear.mp4'],stdin=subprocess.PIPE)
for f in range(240):
    t=f/24; h=e(t,3.6,5.6)
    z=1+.75*e(t,.8,4.5); w,hh=W/z,H/z
    k=(z-1)/.75; x0=min(max((cx-w/2)*k,0),W-w); y0=min(max((cy-hh/2)*k,0),H-hh)
    a,b,c,d=int(y0)//2*2,int(y0+hh)+4,int(x0)//2*2,int(x0+w)+4
    s=np.s_[a:b,c:d]
    im=ok[s]*(1-h)+torn[s]*h
    im=Image.fromarray(np.clip(im,0,255).astype(np.uint8)).resize((1280,720),Image.BICUBIC,box=(x0-c,y0-a,min(x0-c+w,im.shape[1]),min(y0-a+hh,im.shape[0])))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
