# Calm breathing and a slow move closer to the see-through shoulder. Nothing inside the shoulder moves on its own.
import cv2, numpy as np, subprocess, sys
S=sys.argv[1].rstrip('/')+'/'
I=cv2.imread(S+'stills/anat_sling.png'); H,W=I.shape[:2]; cx,cy=1560,1300  # keeps his eyes and the sling in the picture
e=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(max((t-a)/(b-a),0),1))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',S+'clips/anat_sling.mp4'],stdin=subprocess.PIPE)
gx,gy=np.meshgrid(np.arange(1280)+.5,np.arange(720)+.5)
for f in range(240):
    t=f/24; k=e(t,1,7.5); z=1+.18*k; w,h=W/z,H/z
    x0=min(max((cx-w/2)*k,0),W-w); y0=min(max((cy-h/2)*k,0),H-h)
    X,Y=x0+gx*w/1280-.5,y0+gy*h/720-.5
    b=(1-np.cos(2*np.pi*t/5))/2            # two slow breaths
    u=np.exp(-((X-1330)/560)**4)*np.exp(-np.maximum(0,(760-Y)/330)**2)*np.exp(-np.maximum(0,(Y-1000)/420)**2)
    Xs=X-(X-1330)*.005*b*u; Ys=Y+8*b*u     # chest and shoulders rise together by a few pixels
    p.stdin.write(cv2.remap(I,Xs.astype(np.float32),Ys.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).tobytes())
p.stdin.close(); p.wait()
