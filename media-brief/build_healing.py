import numpy as np, subprocess
from PIL import Image
import sys
S=sys.argv[1].rstrip('/')+'/'  # inbox folder with stills/ and clips/
L=lambda n:np.asarray(Image.open(S+'stills/'+n+'.png').convert('RGB'),np.float32)
rep,glow,ok=L('anat_repair'),L('anat_healing'),L('res-rotator-cuff-anatomy')
healed=rep*.3+ok*.7   # stitches stay faintly visible under the healed tendon
e=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(max((t-a)/(b-a),0),1))
W,H=2688,1512; cx,cy=1960,690
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',S+'clips/anat_healing.mp4'],stdin=subprocess.PIPE)
for f in range(240):
    t=f/24; g=e(t,1.2,3.2)*(1-e(t,6.2,8.4))*(1+.15*np.sin((t-3.2)*2.2)*(3.2<t<6.2)); h=e(t,3.8,7.4)
    z=1+.75*e(t,.5,5); w,hh=W/z,H/z
    k=(z-1)/.75; x0=min(max((cx-w/2)*k,0),W-w); y0=min(max((cy-hh/2)*k,0),H-hh)
    a,b,c,d=int(y0)//2*2,int(y0+hh)+4,int(x0)//2*2,int(x0+w)+4
    s=np.s_[a:b,c:d]
    im=rep[s]*(1-h)+healed[s]*h+(glow[s]-rep[s])*g
    im=Image.fromarray(np.clip(im,0,255).astype(np.uint8)).resize((1280,720),Image.BICUBIC,box=(x0-c,y0-a,min(x0-c+w,im.shape[1]),min(y0-a+hh,im.shape[0])))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
