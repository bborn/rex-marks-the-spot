"""talk.py : Leo's performance, all seven snack shots. track(i) = shape weights for pose i (48 a second). Blinks and lid height come from the body bake (body.npy); word times from w.py on the voices-only recording."""
from poses import *
BODY=np.load('body.npy'); M_=lambda **k:k
VIS=dict(rest={},m=M_(mouthPress=.5,mouthRollLower=.2,mouthRollUpper=.15),b=M_(mouthPress=.5,mouthRollLower=.25,mouthRollUpper=.2),p=M_(mouthPress=.55,mouthRollLower=.25,mouthRollUpper=.2),
 ih=M_(jawOpen=.34,mouthStretch=.2,mouthUpperUp=.25,mouthLowerDown=.3),iy=M_(jawOpen=.22,mouthStretch=.4,mouthUpperUp=.3,mouthLowerDown=.35),ey=M_(jawOpen=.42,mouthStretch=.35,mouthUpperUp=.3,mouthLowerDown=.3),
 l=M_(jawOpen=.30,mouthUpperUp=.2,mouthLowerDown=.2),k=M_(jawOpen=.20,mouthLowerDown=.2,mouthUpperUp=.15),t=M_(jawOpen=.12,mouthUpperUp=.25,mouthLowerDown=.3),n=M_(jawOpen=.18,mouthUpperUp=.15,mouthLowerDown=.2),s=M_(jawOpen=.08,mouthStretch=.3,mouthUpperUp=.35,mouthLowerDown=.4),
 ch=M_(jawOpen=.14,mouthFunnel=.55,mouthPucker=.25,mouthUpperUp=.15),f=M_(jawOpen=.06,mouthRollLower=.5,mouthUpperUp=.35),dh=M_(jawOpen=.18,mouthUpperUp=.25,mouthLowerDown=.3),
 ow=M_(jawOpen=.46,mouthFunnel=.65,mouthPucker=.35),ao=M_(jawOpen=.62,mouthFunnel=.5),aa=M_(jawOpen=.78,mouthLowerDown=.3,mouthUpperUp=.2),ae=M_(jawOpen=.66,mouthStretch=.3,mouthUpperUp=.3,mouthLowerDown=.3),ay=M_(jawOpen=.72,mouthStretch=.2,mouthUpperUp=.25,mouthLowerDown=.3),eh=M_(jawOpen=.52,mouthStretch=.25,mouthUpperUp=.25,mouthLowerDown=.3),uh=M_(jawOpen=.46,mouthLowerDown=.25,mouthUpperUp=.15),
 r=M_(jawOpen=.20,mouthPucker=.5,mouthFunnel=.35),er=M_(jawOpen=.28,mouthPucker=.45,mouthFunnel=.35),w=M_(jawOpen=.12,mouthPucker=.95,mouthFunnel=.25),uw=M_(jawOpen=.22,mouthPucker=.9,mouthFunnel=.35),h=M_(jawOpen=.35))
KN=sorted({k for x in VIS.values() for k in x})
def cv(t,a): a=np.array(a,float); i=int(np.clip(np.searchsorted(a[:,0],t)-1,0,len(a)-2)); u=np.clip((t-a[i,0])/(a[i+1,0]-a[i,0]),0,1); u=u*u*(3-2*u); return a[i,1]*(1-u)+a[i+1,1]*u
def say(s):
    """'0.68 w, .80 eh' -> mouth curves, 30 ms ahead of the sound; '/' = mouth back to rest"""
    q=[(float(a),b) for a,b in (x.split() for x in s.split(','))]; S_=[]; new=True
    for i,(t,n) in enumerate(q):
        if new: S_.append((t-.10,'rest'))
        if n=='/': S_.append((t,'rest')); new=True; continue
        S_.append((t,n)); new=False
    S_=[(-1,'rest')]+S_+[(99,'rest')]; T_=np.array([a for a,_ in S_])-.03; Y_=np.array([[VIS[n].get(k,0) for k in KN] for _,n in S_]); talk=np.array([0. if n=='rest' else 1. for _,n in S_])
    def f(t):
        i=int(np.clip(np.searchsorted(T_,t)-1,0,len(T_)-2)); u=np.clip((t-T_[i])/max(T_[i+1]-T_[i],1e-3),0,1); u=u*u*(3-2*u); return dict(zip(KN,Y_[i]*(1-u)+Y_[i+1]*u)),talk[i]*(1-u)+talk[i+1]*u
    return f
def shot(a,line,**c):
    """curves: grin (0..1), open (lips apart in a smile), up, sad (inner brows), dn, down (corners), sneer, press, squint, lids, puff, one (one mouth corner up)"""
    sp=say(line)
    def f(t,i):
        w={}; g=lambda k:cv(t,c[k]) if k in c else 0.
        def add(k,x,l=1,r=1):
            for n,z in (((k,1),) if k in names else ((k+'_L',l),(k+'_R',r))): w[n]=w.get(n,0)+float(x)*z
        m,tk=sp(t)
        for k,x in m.items(): add(k,x)
        gr,op,up,sad,dn,do,sn,pr,sq,li,one=[g(k) for k in ('grin','open','up','sad','dn','down','sneer','press','squint','lids','one')]
        keep_=1-.45*tk; add('grin',gr*keep_); add('mouthSmile',.45*gr*keep_); add('jawOpen',op*(1-tk)); add('mouthUpperUp',.2*op*(1-tk)); add('cheekSquint',.30*gr+.5*sn+.6*sq)
        add('grin',.7*one,1,0); add('mouthFrown',.6*do*(1-.3*tk)); add('cornerDown',do*(1-.3*tk)); add('mouthPress',pr*(1-tk)); add('noseSneer',sn); add('mouthUpperUp',.45*sn*(1-.5*tk)); add('mouthStretch',.35*sn)
        add('browInnerUp',.75*up+1.0*sad,.9,1); add('browOuterUp',.75*up-.25*sad,1,.8); add('browDown',dn,.9,1); add('browCross',max(0,dn-.1)*.8)
        sh,ld=BODY[i,0],BODY[i,1]; pit=BODY[i,[8,10]].mean(); e=sh+(1-sh)*(.012*(ld+62)+.35*sq+.12*gr*(op>.05)+li-.55*max(pit,0)*.3+.55*max(-pit,0)); add('eyeBlink',float(np.clip(e,-.12,1))); return w
    return a,f
SH=dict(
 # I brought some chocolate milk! 3.90-5.30 : listens, looks down for the bag, then up beaming
 n1=shot(0,"3.90 ay,4.00 ay,4.08 b,4.14 r,4.22 ao,4.29 t,4.36 s,4.43 uh,4.49 m,4.54 ch,4.62 ao,4.70 k,4.75 l,4.82 ih,4.87 t,4.92 m,5.00 ih,5.10 l,5.20 k,5.32 /",
  grin=((0,.25),(.6,.2),(1.2,.0),(2.2,.05),(2.6,.35),(3.2,.6),(3.8,.7),(5.2,.95),(6,.9)),open=((0,0),(3.0,.0),(3.35,.32),(3.75,.25),(5.35,.5),(6,.45)),up=((0,.15),(1.1,.55),(2.2,.45),(2.6,.1),(3.0,.3),(3.5,.9),(4.6,.75),(5.5,.7),(6,.6)),sad=((0,0),(1.0,.0),(1.4,.35),(2.2,.3),(2.6,0),(6,0)),press=((0,0),(2.3,0),(2.6,.5),(2.95,0),(6,0))),
 # proud, then his face falls at "gross" (2.45), a check of the bottle, a small guilty look up
 n2=shot(6,"99 rest,99.5 /",
  grin=((0,.95),(.5,.85),(1.3,.8),(1.9,.95),(2.35,.9),(2.72,.0),(3.6,0),(6,0)),open=((0,.03),(2.4,.03),(2.65,.42),(2.95,.22),(3.5,.0),(6,0)),up=((0,.65),(1.3,.5),(1.8,.8),(2.35,.7),(2.7,.45),(3.6,.1),(6,0)),sad=((0,0),(2.4,0),(2.85,.75),(3.7,.6),(4.0,.25),(4.8,.35),(5.2,.95),(6,1.0)),down=((0,0),(2.5,0),(3.0,.45),(3.7,.65),(4.1,.35),(4.9,.5),(5.3,.85),(6,.8)),dn=((0,0),(3.75,0),(4.1,.55),(4.75,.5),(5.1,0),(6,0)),press=((0,0),(3.6,0),(4.2,.35),(4.9,.2),(5.4,.45),(6,.4))),
 # Well... I don't care. / opens, sniffs, RECOILS / it's... fine.
 n3=shot(12,".66 w,.76 eh,.88 eh,.98 l,1.10 /,1.75 ay,1.84 ay,1.89 t,1.95 ow,2.02 n,2.09 t,2.15 k,2.26 eh,2.38 er,2.50 r,2.60 /,3.93 ih,4.02 ih,4.12 t,4.20 s,4.32 /,5.18 s,5.26 s,5.40 /,6.12 f,6.20 ay,6.32 ay,6.42 iy,6.50 n,6.62 /",
  grin=((0,0),(1.4,.05),(2.0,.2),(2.6,.1),(2.95,.45),(3.3,.35),(3.62,.2),(3.7,0),(4.9,0),(5.6,.0),(6.0,.35),(6.6,.95),(7,1.0)),open=((0,0),(2.8,0),(2.95,.15),(3.2,0),(3.62,0),(3.74,.45),(3.9,.25),(4.35,.35),(4.7,.12),(5.0,0),(6.6,.05),(6.8,.20),(7,.20)),
  up=((0,.35),(.7,.7),(1.2,.3),(1.8,.65),(2.4,.45),(2.7,.2),(2.95,.6),(3.3,.75),(3.6,.6),(3.72,0),(4.8,.2),(5.8,.3),(6.2,.8),(7,.85)),sad=((0,.35),(.9,.4),(1.4,.1),(2.4,.1),(3.6,0),(4.3,.4),(4.8,.95),(5.6,.9),(6.1,.6),(7,.75)),dn=((0,0),(3.62,0),(3.76,1.1),(4.35,.9),(4.75,.1),(7,0)),down=((0,.4),(.7,.25),(1.3,.5),(1.9,.25),(2.6,.1),(3.6,.05),(3.8,.8),(4.6,.75),(5.1,.6),(5.7,.8),(6.05,.2),(6.4,0),(7,0)),sneer=((0,0),(3.6,.05),(3.75,1.05),(4.3,.85),(4.8,.25),(5.4,.15),(6,.05),(7,0)),press=((0,.1),(2.5,.45),(2.8,0),(3.3,.35),(3.6,0),(5.45,.15),(5.8,.55),(6.05,0),(7,0)),squint=((0,0),(3.6,0),(3.8,.35),(4.6,.1),(6.3,0),(6.8,.35),(7,.4))),
 # watches the lapping, delighted.  See! 4.2-4.55
 n4=shot(19,"4.18 s,4.27 iy,4.36 ey,4.48 iy,4.62 /",
  grin=((0,.35),(1.2,.35),(1.7,.6),(2.3,.35),(2.9,.6),(3.4,.95),(5.0,1.0),(5.5,.75),(6.2,.8),(7,.9)),open=((0,.12),(.9,.0),(1.5,.2),(2.0,.05),(2.6,.1),(3.2,.42),(3.8,.38),(4.12,.08),(4.62,.12),(4.85,.5),(5.3,.25),(6,.3),(7,.35)),up=((0,.25),(1.3,.6),(2.0,.35),(2.8,.5),(3.2,.95),(4.7,.95),(5.4,.5),(7,.55)),sad=((0,.2),(1.4,.3),(2.2,.1),(7,0)),press=((0,0),(2.1,0),(2.4,.3),(2.7,0),(7,0))),
 # You hungry, buddy? Here, try this.  He gags: wince.  Guilty look up at Mia
 n5=shot(26,".79 uw,.88 uw,.99 h,1.06 uh,1.15 n,1.21 k,1.30 iy,1.38 iy,1.43 b,1.50 uh,1.58 t,1.65 iy,1.73 iy,1.80 /,2.43 h,2.50 ih,2.60 er,2.70 /,2.89 t,2.96 r,3.04 ay,3.12 ay,3.17 dh,3.25 ih,3.35 s,3.50 s,3.60 /",
  grin=((0,.4),(.7,.45),(1.9,.7),(2.5,.55),(3.6,.6),(3.95,.5),(4.12,.0),(6,0),(6.4,.15),(7,.25)),open=((0,0),(1.9,.25),(2.3,.2),(3.6,.15),(3.85,.3),(4.1,.3),(4.3,.18),(5.0,.12),(5.5,.0),(7,.0)),up=((0,.3),(.9,.75),(1.7,.6),(2.4,.7),(3.3,.7),(3.9,.9),(4.1,.1),(5.5,.1),(7,.15)),sad=((0,.1),(1.4,.35),(2.2,.1),(3.9,.1),(4.25,.8),(5.2,.75),(5.8,.9),(6.2,1.05),(7,1.0)),dn=((0,0),(4.0,0),(4.18,.75),(4.6,.45),(5.2,.1),(7,0)),down=((0,0),(4.0,0),(4.25,.8),(5.2,.7),(5.8,.8),(6.3,.55),(7,.45)),sneer=((0,0),(4.0,0),(4.18,.75),(4.7,.45),(5.3,.1),(7,0)),press=((0,0),(5.3,0),(5.8,.5),(7,.5)),squint=((0,0),(4.0,0),(4.18,.6),(4.7,.25),(5.3,0),(7,0))),
 # Um... sour patch kids? Here you go, buddy. Try a blue one.
 n6=shot(33,".73 uh,.90 uh,1.05 m,1.18 m,1.28 /,1.47 s,1.56 ow,1.66 er,1.74 r,1.80 p,1.89 ae,1.97 ch,2.06 k,2.15 ih,2.24 t,2.32 s,2.48 /,3.10 h,3.18 ih,3.28 r,3.34 iy,3.41 uw,3.48 k,3.54 ow,3.59 b,3.65 uh,3.72 t,3.78 iy,3.88 /,4.25 t,4.31 r,4.38 ay,4.48 ay,4.55 uh,4.60 b,4.66 l,4.73 uw,4.79 w,4.86 uh,4.96 n,5.08 /",
  grin=((0,.05),(.6,.0),(1.3,.15),(1.6,.45),(2.4,.5),(2.9,.35),(3.9,.6),(5.2,.55),(5.45,.7),(5.7,1.0),(6,1.0)),open=((0,0),(2.4,.15),(2.7,0),(3.9,.2),(4.2,.1),(5.1,.15),(5.4,.35),(5.65,.6),(6,.5)),up=((0,.1),(.7,.3),(1.4,.75),(2.0,.8),(2.6,.3),(3.2,.6),(4.4,.75),(5.3,.6),(5.65,1.05),(6,.9)),sad=((0,.3),(.9,.4),(1.4,.1),(3,.1),(6,0)),dn=((0,.35),(.5,.3),(1.2,.2),(1.45,0),(1.95,0),(2.2,.3),(2.5,.2),(2.8,0),(6,0)),press=((0,.35),(.6,.1),(2.0,0),(2.55,.35),(2.85,0),(6,0)),one=((0,.0),(1.0,.0),(1.4,.5),(1.7,.2),(2.5,0),(6,0))),
 # real joy.  He likes it! You like it! How about a red?
 n7=shot(39,"1.02 h,1.10 iy,1.20 l,1.27 ay,1.37 ay,1.44 k,1.50 s,1.60 ih,1.68 ih,1.77 t,1.86 /,2.09 iy,2.17 uw,2.26 l,2.33 ay,2.42 k,2.50 ih,2.58 ih,2.68 t,2.76 /,3.45 h,3.53 aa,3.62 uw,3.72 b,3.79 aa,3.88 uw,3.95 t,4.02 r,4.10 r,4.17 eh,4.27 eh,4.36 t,4.44 /",
  grin=((0,.95),(.5,1.05),(2.8,1.05),(3.2,.8),(4.5,.85),(5.0,.75),(5.4,.9),(6.3,1.1),(7,1.1)),open=((0,.45),(.35,.75),(.8,.6),(1.0,.12),(1.75,.15),(1.9,.35),(2.08,.12),(2.7,.2),(2.9,.65),(3.25,.3),(4.5,.45),(5.1,.2),(5.6,.3),(6.2,.6),(6.6,.55),(7,.5)),up=((0,.6),(.4,1.1),(1.2,.9),(1.9,1.0),(2.7,.8),(3.3,.6),(3.7,.9),(4.6,.6),(5.2,.5),(6.2,.9),(7,.7)),sad=((0,0),(4.9,0),(5.3,.35),(6.0,.25),(6.5,0),(7,0)),squint=((0,.15),(.4,.35),(1.0,.2),(2.7,.3),(3.3,0),(6.0,.1),(6.5,.45),(7,.45))))
def track(i):
    t=i/48; k=[k for k in SH if SH[k][0]<=t+1e-6][-1]; return SH[k][1](t-SH[k][0],i)
def look(i): b=BODY[i]; return ((b[7]+b[9])/2,-(b[8]+b[10])/2)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='check':
        import multiprocessing as mp
        def g(i): p,n=poke(face(track(i))); return p,i/48,poke.where
        with mp.get_context('fork').Pool(12) as P: o=P.map(g,range(0,2208,6)); 
        o.sort(key=lambda z:-z[0]); print('worst teeth/gum poke cm',[(a,round(b,2)) for a,b,_ in o[:6]],o[0][2])
    else: I_=[int(round(float(x)*48)) for x in sys.argv[2:]]; pack(sys.argv[1],[track(i) for i in I_],[look(i) for i in I_])
