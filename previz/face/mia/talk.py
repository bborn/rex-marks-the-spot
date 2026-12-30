"""Mia's face track for shot n2 (6 s at 24 fps, t = seconds from the start of the shot): shape weights, gaze, small head turns"""
from poses import *
M_=lambda **k:k
VIS=dict(rest={},
 m=M_(mouthPress=.55,mouthRollLower=.25,mouthRollUpper=.2,jawOpen=.0), b=M_(mouthPress=.5,mouthRollLower=.3,mouthRollUpper=.25),
 ih=M_(jawOpen=.30,mouthStretch=.25,mouthUpperUp=.25,mouthLowerDown=.35), iy=M_(jawOpen=.16,mouthStretch=.4,mouthUpperUp=.25,mouthLowerDown=.35),
 l=M_(jawOpen=.26,mouthUpperUp=.2,mouthLowerDown=.2), k=M_(jawOpen=.16,mouthLowerDown=.25,mouthUpperUp=.15),
 ow=M_(jawOpen=.42,mouthFunnel=.65,mouthPucker=.35), ao=M_(jawOpen=.58,mouthFunnel=.5), aa=M_(jawOpen=.72,mouthLowerDown=.35,mouthUpperUp=.25), ae=M_(jawOpen=.62,mouthStretch=.3,mouthUpperUp=.35,mouthLowerDown=.35),
 s=M_(jawOpen=.05,mouthStretch=.3,mouthUpperUp=.35,mouthLowerDown=.45), r=M_(jawOpen=.16,mouthPucker=.5,mouthFunnel=.35), w=M_(jawOpen=.10,mouthPucker=.95,mouthFunnel=.25), n=M_(jawOpen=.16,mouthUpperUp=.15,mouthLowerDown=.25), uh=M_(jawOpen=.40,mouthLowerDown=.3,mouthUpperUp=.15), dh=M_(jawOpen=.18,mouthUpperUp=.25,mouthLowerDown=.3))
SEQ=[(0,'rest'),(.40,'rest'),(.49,'m'),(.60,'ih'),(.76,'l'),(.89,'k'),(1.02,'rest'),(1.28,'rest'),(1.36,'l'),(1.46,'iy'),(1.62,'ow'),(1.82,'ow'),(2.02,'rest'),(2.26,'rest'),(2.34,'dh'),(2.43,'ae'),(2.55,'s'),(2.67,'r'),(2.81,'ow'),(2.92,'ow'),(3.02,'s'),(3.16,'s'),(3.30,'rest'),(3.44,'rest'),(3.53,'ih'),(3.62,'s'),(3.70,'uh'),(3.79,'n'),(3.87,'b'),(3.94,'iy'),(4.08,'ao'),(4.17,'l'),(4.26,'w'),(4.37,'ao'),(4.51,'m'),(4.59,'ae'),(4.68,'n'),(4.78,'ih'),(4.87,'s'),(5.03,'uh'),(5.10,'s'),(5.15,'ih'),(5.21,'b'),(5.32,'aa'),(5.42,'n'),(5.54,'aa'),(5.70,'w'),(5.86,'rest'),(6.1,'rest')]
keysn=sorted({k for v in VIS.values() for k in v}); T=np.array([a for a,_ in SEQ])-.03; Y=np.array([[VIS[n].get(k,0) for k in keysn] for _,n in SEQ])
def vis(t):
    i=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-2)); u=np.clip((t-T[i])/(T[i+1]-T[i]),0,1); u=u*u*(3-2*u); return Y[i]*(1-u)+Y[i+1]*u
def cv(t,*k): a=np.array(k,float); i=np.clip(np.searchsorted(a[:,0],t)-1,0,len(a)-2); u=np.clip((t-a[i,0])/(a[i+1,0]-a[i,0]),0,1); u=u*u*(3-2*u); return a[i,1]*(1-u)+a[i+1,1]*u
def bl(t,*at): return max([ss(a,a+.075,t)*(1-ss(a+.10,a+.23,t)) for a in at])
def track_n2(t):
    w={}
    for k,x in zip(keysn,vis(t)):
        for n in ((k,) if k in names else (k+'_L',k+'_R')): w[n]=w.get(n,0)+float(x)
    def add(k,x,l=1,r=1):
        for n,g in (((k,1),) if k in names else ((k+'_L',l),(k+'_R',r))): w[n]=w.get(n,0)+float(x)*g
    up=cv(t,(0,.1),(.38,.1),(.56,1),(1.0,.75),(1.3,.5),(2.2,.25),(2.4,0),(3.35,0),(3.6,.55),(4.1,.35),(4.32,.75),(4.6,.25),(5.0,.1),(5.5,.5),(6,.4)); dn=cv(t,(0,.1),(1.25,.0),(1.45,.55),(1.95,.5),(2.35,.8),(2.75,1.15),(3.25,.95),(3.5,.35),(4.6,.4),(5.0,1.0),(5.3,.6),(6,.3))
    add('browInnerUp',.8*up,.8,1); add('browOuterUp',.8*up,.6,1.1); add('browDown',dn,1,.85); sn=cv(t,(0,0),(2.3,0),(2.75,.75),(3.2,.55),(3.5,.1),(4.8,.1),(5.05,.65),(5.4,.2),(6,0)); add('noseSneer',sn); add('cheekSquint',.5*sn); add('mouthFrown',cv(t,(0,.65),(.45,.4),(.95,.4),(1.2,.8),(1.35,.45),(1.95,.5),(2.2,.9),(2.35,.5),(3.15,.7),(3.32,1.0),(3.5,.45),(5.75,.5),(5.95,.95)))
    add('browCross',max(0,dn-.1)*.95); add('cornerDown',cv(t,(0,.7),(.45,.45),(.95,.45),(1.2,.9),(1.35,.5),(1.95,.6),(2.2,1.),(2.35,.55),(3.15,.85),(3.32,1.15),(3.5,.5),(5.75,.55),(5.95,1.1)))
    lk=(cv(t,(0,.30),(.3,.30),(.38,.24),(1.15,.24),(1.25,.32),(2.2,.32),(2.3,.27),(3.3,.27),(3.4,.05),(3.75,.05),(3.85,.30),(4.9,.30),(5.0,.18),(5.4,.18),(5.48,.30),(6,.30)),cv(t,(0,.20),(.3,.20),(.38,.30),(1.15,.30),(1.25,.06),(2.2,.06),(2.3,.20),(3.3,.20),(3.4,-.10),(3.75,-.10),(3.85,.12),(6,.10)))
    ey=.04*0+1.*bl(t,.30,1.16,3.32,5.44)+.16*sn-.09*up+.30*max(lk[1],0); add('eyeBlink',min(ey,1))
    head=(cv(t,(0,-10),(.35,-10),(.6,-14),(1.2,-12),(1.5,-6),(2.2,-8),(2.5,-13),(2.8,-8),(3.3,-10),(3.6,2),(4.1,-6),(4.6,-13),(5.05,-7),(5.6,-12),(6,-11)),cv(t,(0,2),(.45,1),(.62,-3),(1.2,0),(1.45,5),(2.0,2),(2.35,3),(2.78,-4),(3.2,-1),(3.6,3),(4.1,0),(4.4,3),(5.03,-4),(5.35,2),(6,0)))
    return w,lk,head

VIS['ay']=M_(jawOpen=.60,mouthStretch=.2,mouthUpperUp=.25,mouthLowerDown=.35); VIS['th']=M_(jawOpen=.14,mouthUpperUp=.3,mouthLowerDown=.35); VIS['er']=M_(jawOpen=.22,mouthPucker=.45,mouthFunnel=.35)
def speak(seq):
    """mouth curves for a list of (time, mouth shape), eased between keys, 30 ms ahead of the sound"""
    seq=[(0,'rest'),(max(.02,seq[0][0]-.09),'rest')]+seq+[(seq[-1][0]+.16,'rest'),(60,'rest')]; T_=np.array([a for a,_ in seq])-.03; K_=sorted({k for v in VIS.values() for k in v}); Y_=np.array([[VIS[n].get(k,0) for k in K_] for _,n in seq])
    def f(t):
        i=int(np.clip(np.searchsorted(T_,t)-1,0,len(T_)-2)); u=np.clip((t-T_[i])/(T_[i+1]-T_[i]),0,1); u=u*u*(3-2*u); return dict(zip(K_,Y_[i]*(1-u)+Y_[i+1]*u))
    return f
def perf(seq,blinks,**cur):
    """a whole shot: spoken line, blink times and curves for up, dn (brows), frown, smile, sneer, lids"""
    sp=speak(seq)
    def tr(t):
        w={}
        def add(k,x,l=1,r=1):
            for n,g in (((k,1),) if k in names else ((k+'_L',l),(k+'_R',r))): w[n]=w.get(n,0)+float(x)*g
        c=lambda k:cv(t,*cur[k]) if k in cur else 0.
        for k,x in sp(t).items(): add(k,x)
        up,dn,fr,sm,sn=c('up'),c('dn'),c('frown'),c('smile'),c('sneer'); add('browInnerUp',.8*up,.85,1); add('browOuterUp',.7*up,.6,1.1); add('browDown',dn,1,.85); add('browCross',max(0,dn-.1)*.95); add('mouthFrown',.6*fr); add('cornerDown',fr); add('mouthSmile',.7*sm); add('cheekSquint',.4*sm+.5*sn); add('noseSneer',sn); add('eyeBlink',min(1,bl(t,*blinks)+c('lids')+.14*sn-.07*up)); return w,(0,0),(0,0)
    return tr
SHOT=dict(n1=(0,6,perf([(1.27,'ay'),(1.36,'ih'),(1.44,'th'),(1.51,'ih'),(1.58,'k'),(1.66,'dh'),(1.73,'iy'),(1.82,'s'),(1.94,'th'),(2.05,'er'),(2.20,'s'),(2.30,'dh'),(2.42,'iy')],(.55,2.85,4.75),up=((0,.35),(1.1,.35),(1.5,.7),(2.5,.5),(3.4,.3),(6,.45)),dn=((0,.1),(6,.1)),frown=((0,.75),(1.1,.6),(1.3,.35),(2.4,.35),(2.8,.8),(4.2,.9),(6,.9)))),
 n2=(6,12,track_n2),
 n5=(26,33,perf([(5.89,'ow'),(6.02,'ow'),(6.15,'k'),(6.29,'uh'),(6.41,'m'),(6.52,'ao'),(6.64,'ao'),(6.78,'n')],(1.1,3.0,5.55),up=((0,.3),(2.6,.3),(3.2,.9),(4.2,.7),(5.7,.4),(6.0,1.),(7,.7)),dn=((0,.2),(3.1,.1),(3.7,.8),(5.6,.7),(5.9,.1),(6.5,.4),(7,.4)),frown=((0,.75),(3.3,.8),(3.8,1.1),(5.7,1.),(5.95,.5),(6.8,.6),(7,1.)),sneer=((0,0),(3.4,0),(3.8,.6),(5.0,.4),(5.8,0),(7,0)),lids=((0,0),(5.6,0),(5.8,.18),(7,.12)))),
 n7=(39,46,perf([(5.07,'w'),(5.22,'aa'),(5.36,'aa'),(5.50,'w'),(5.83,'n'),(5.93,'ay'),(6.04,'iy'),(6.13,'s'),(6.21,'w'),(6.30,'er'),(6.39,'k'),(6.46,'l'),(6.53,'iy'),(6.67,'ow'),(6.84,'ow')],(1.2,3.3,4.7),up=((0,.4),(1.0,.8),(2.6,.5),(4.8,.4),(5.2,1.),(5.7,.6),(7,.55)),dn=((0,.1),(7,0)),frown=((0,.6),(1.5,.45),(3.2,.3),(4.7,.2),(5.3,0),(7,0)),smile=((0,0),(4.6,.05),(5.5,.2),(5.9,.45),(6.5,.5),(6.95,.9),(7,.9)))))
track=track_n2
if __name__=='__main__':
    import sys; st=[float(x) for x in sys.argv[1:]]; tt=np.array(st) if st else np.arange(144)/24; R=[track(t) for t in tt]; pk=[(poke(face(r[0])),round(float(t),2),poke.where) for r,t in zip(R,tt)][::1 if st else 6]; print('worst poke',max(pk,key=lambda z:z[0][0])); pack('talk.npz',[r[0] for r in R],[r[1] for r in R]); np.save('talk_head.npy',np.array([r[2] for r in R]))
