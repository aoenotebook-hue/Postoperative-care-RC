# Arm-down picture -> arm-raised picture and back, by turning the arm bone about the centre of the ball.
import cv2, numpy as np, subprocess, sys
from scipy.interpolate import RBFInterpolator
S=sys.argv[1].rstrip('/')+'/'; frames=[float(x) for x in sys.argv[2:]]
W,H=1920,1080; K=1.5
im=lambda n:cv2.resize(cv2.imread(S+'stills/'+n+'.png'),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
D,U=im('anat_repair'),im('anat_no_lift')
C=np.array([785,372.])
# matching points (1280x720): down -> raised
arm=[((853,303),(823,293)),((735,460),(777,497)),((850,373),(840,360)),((945,405),(945,345)),((988,372),(970,300)),
 ((917,377),(903,329)),((981,327),(946,276)),((1007,393),(998,327)),((987,487),(1040,460)),((1000,717),(1163,654)),
 ((1012,860),(1238,772)),((763,493),(810,503)),((803,540),(887,540)),((847,717),(996,686)),((880,860),(1085,800)),((925,600),(1030,560))]
soft=[((902,262),(857,237)),((867,289),(831,267)),((930,307),(897,268)),((737,253),(713,253)),((867,227),(842,221)),((860,317),(862,293)),
 ((960,173),(987,187)),((1040,253),(1070,270)),((1100,433),(1160,433)),((1113,633),(1253,633)),((1120,800),(1330,760))]
fix=[(0,0),(640,0),(1280,0),(1280,300),(1420,500),(0,360),(0,720),(300,720),(560,300),(600,420),(660,290),(640,470),(640,240),(697,387),(783,275),
 (700,130),(745,140),(800,135),(560,210),(400,160),(830,90),(690,520),(500,600),(660,600)]
def pol(a,b,w):
    a,b=np.array(a)-C,np.array(b)-C; ra,rb=np.hypot(*a),np.hypot(*b); ta,tb=np.arctan2(a[1],a[0]),np.arctan2(b[1],b[0])
    d=(tb-ta+np.pi)%(2*np.pi)-np.pi; r,t=ra+(rb-ra)*w,ta+d*w
    return C+r*np.array([np.cos(t),np.sin(t)])
PD=np.array([a for a,_ in arm+soft]+fix,float); PU=np.array([b for _,b in arm+soft]+fix,float)
gx,gy=np.meshgrid(np.linspace(0,1280,65),np.linspace(0,720,37)); G=np.c_[gx.ravel(),gy.ravel()]
def warp(img,P,T):
    f=RBFInterpolator(P,T-P,kernel='thin_plate_spline')(G).reshape(37,65,2)
    full=G.reshape(37,65,2)+f
    big=cv2.resize(full.astype(np.float32),(64*30+30,36*30+30),interpolation=cv2.INTER_CUBIC)[15:15+H,15:15+W]*K
    ok=cv2.GaussianBlur(((big[...,0]>2)&(big[...,0]<W-3)&(big[...,1]>2)&(big[...,1]<H-3)).astype(np.float32),(0,0),6)
    ok=np.clip(ok*2-1,0,1)
    return cv2.remap(img,big[...,0],big[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),ok
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def g8(a): return cv2.resize(cv2.createCLAHE(3,(8,8)).apply(np.clip(a[...,1]*.5+a[...,0]*.5,0,255).astype(np.uint8)),(960,540),interpolation=cv2.INTER_AREA)
def flow(a,b,oa,ob):
    f=cv2.GaussianBlur(dis.calc(g8(a),g8(b),None),(0,0),5); n=np.hypot(f[...,0],f[...,1])[...,None]; f*=np.minimum(1,14/np.maximum(n,1e-3))
    return cv2.resize(f,(W,H))*2*cv2.GaussianBlur(oa*ob,(0,0),8)[...,None]
def mv(a,f): return cv2.remap(a,XX+f[...,0],YY+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# bones that never move, laid on top so the sliding tendon passes underneath
m=np.zeros((H,W),np.uint8)
acr=np.array([(744,146),(752,134),(772,129),(800,136),(830,152),(856,172),(869,196),(869,216),(858,229),(800,219),(742,203),(725,180)])*K
cv2.fillPoly(m,[acr.astype(np.int32)],255); 
sca=np.array([(560,330),(640,335),(672,318),(690,306),(704,311),(690,345),(684,385),(688,418),(700,448),(720,474),(741,488),(742,499),(728,513),(706,519),(690,517),(668,535),(640,578),(604,640),(575,700),(566,730),(300,730),(300,330)])*K
cv2.fillPoly(m,[sca.astype(np.int32)],255)
m=(cv2.GaussianBlur(m,(0,0),3).astype(np.float32)/255)[...,None]
e=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(max((t-a)/(b-a),0),1))
cache={}
def frame(t):
    w=e(t,1.3,4.6)*(1-e(t,6.4,9.2)); key=round(w,4)
    if key in cache: im=cache[key]
    else:
        P=np.array([pol(a,b,w) for a,b in arm]+[np.array(a)*(1-w)+np.array(b)*w for a,b in soft]+fix,float)
        one=np.ones((H,W),np.float32); v=e(w,.15,.85)
        (A,oa),(B,ob)=((D,one) if w==0 else warp(D,P,PD)),((U,one) if w==1 else warp(U,P,PU))
        if 0<w<1:
            A,B=mv(A,flow(B,A,ob,oa)*w),mv(B,flow(A,B,oa,ob)*(1-w))
        q=(v*ob/np.maximum(v*ob+(1-v)*oa,1e-4))[...,None]
        im=A*(1-q)+B*q; im=im*(1-m)+D*m
        if w in(0,1): cache[key]=im
    im=np.clip(im,0,255).astype(np.uint8)[:1026,:1824]  # trim the edge where the arm leaves the picture
    return cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    if frames:
        cv2.imwrite(S+'../nl.jpg',np.vstack([np.hstack([frame(t)[:,560:] for t in frames[i:i+2]]) for i in range(0,len(frames),2)]))
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',S+'clips/anat_no_lift.mp4'],stdin=subprocess.PIPE)
        for f in range(240): p.stdin.write(frame(f/24).tobytes())
        p.stdin.close(); p.wait()
