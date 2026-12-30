"""s26n_anim.py : Scene 26, the snack beat. Seven shots -> $S26OUT/*.bsk, track.bin. Props ride the hands; no arm is ever stretched."""
import os,sys
os.environ['PUPPY']='1'; os.environ.setdefault('S26OUT',os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work')),'bloodshot/target/s26n')); os.makedirs(os.environ['S26OUT'],exist_ok=True)
W_=os.path.dirname(os.path.abspath(__file__))+'/'; exec(open(W_+'s26b_anim.py').read().split('from s26_shots import *')[0])
from s26_shots import *
from s26b_hit import *
from s26b_more import mix
SHOTS.clear(); SHOTS.update(n1=(0,6),n2=(6,12),n3=(12,19),n4=(19,26),n5=(26,33),n6=(33,39),n7=(39,46)); NP=46*FPS+2; TT=np.arange(NP)/FPS
def shot(t):
    for k,(a,b) in SHOTS.items():
        if t<b-1e-6 or k=='n7': return k,t-a
un=lambda a:np.asarray(a,float)/np.linalg.norm(a); Y=np.array([0,1.,0])
LEO=np.array([.04,0,.08]); MIA=np.array([-.60,0,-.28]); JET=np.array([.83,0,-.02]); PACK=np.array([.02,0,.40]); YL=42*D
RB,RA,RC=.032,.036,.012          # bottle, apple, candy radii
FA=((.006,.045,4*D),(-.004,-.045,-10*D))
GRIP=[(48*D,62*D)]*4; BOWL=[(30*D,34*D)]*4; FLAT=[(12*D,16*D)]*4
def frame(q): return Tr(q['at'])@R('y',q['yaw'])@np.diag([LS,LS,LS,1])@Tr([-X0,0,-.02])
def hold(q,sg,p,along,thumb,k=1,palm=None):
    """wrist to a point in the boy's own frame (x to his left, y up, z forward, metres), directions in that frame too"""
    F=frame(q); Q=F[:3,:3]/LS; a=un(along); th=un(thumb); n=np.cross(th,a)*(1 if sg<0 else -1) if palm is None else np.asarray(palm,float)
    q['aR' if sg<0 else 'aL']['ik']=dict(k=k,wrist=pt(F,[X0+p[0],p[1],p[2]]),along=Q@a,up=Q@n,pole=Q@np.array([sg*.6,-1,-.1]),max=1.0)
RCH=(.157,-.050,.02)
def offer(q,w,reach=RCH,along=(1,.10,.06),thumb=(.3,1,0),palm=None,tw=60*D):
    """the right shoulder comes round and the hand goes out to him, world directions; w 0 keeps what hold() set"""
    c=q['chest']; h=q['head']; q['chest']=(c[0]+4*D*w,c[1]+tw*w,c[2]); q['head']=(h[0]-tw*w,h[1]-12*D*w,h[2]+8*D*w)
    i=q['aR']['ik']; s=pt(leo_rig(dict(q,aR=dict(q['aR'],ik=None)))[1],[X0-.110,.472,0]); a=un(along); n=np.cross(un(thumb),a) if palm is None else np.asarray(palm,float)
    q['aR']['ik']=dict(k=i['k'],wrist=i['wrist']*(1-w)+(s+np.array(reach))*w,along=un(un(i['along'])*(1-w)+a*w),up=un(un(i['up'])*(1-w)+un(n)*w),pole=un(un(i['pole'])*(1-w)+np.array([-.25,-1,.25])*w),max=1.0); return q
def inhand(o,sg,r,up=None):
    """centre and frame of a thing of radius r lying in the palm; its long axis runs to the thumb"""
    M=o[12 if sg<0 else 5]; c=pt(M,[X0+sg*.283,.421-.010-r/LS,-.034]); y=un(M[:3,2]) if up is None else un(up); x=un(sg*M[:3,0]); x=un(x-y*(x@y)); G=np.eye(4); G[:3,0]=x; G[:3,1]=y; G[:3,2]=np.cross(x,y); G[:3,3]=c; return G
HANG=lambda sg:dict(up=(sg*.50,-1,.16),fore=(sg*.16,-.8,.55),hand=(sg*.05,-.75,.6),curl=[(22*D,28*D)]*4)
FISTS=lambda sg:dict(up=(sg*.62,-.8,.35),fore=(sg*.10,.35,1),hand=(0,.5,1),curl=[(70*D,75*D)]*4)
def base(t,c=0,yaw=YL,**k):
    q=crouch(t,c); q.update(at=LEO,yaw=yaw,feet=FA,br=0,aL=dict(arm(t,(0,HANG(1)))),aR=dict(arm(t,(0,HANG(-1)))),elim=12*D,lid=-60*D); q.update(k); return q
JE=lambda t:JET+[-.14,.62,.08]; MF_=lambda t:MIA+[.03,.96,.12]
def jbase(t,at=JET,**k):
    q=dict(at=np.array(at,float),yaw=YJ,lift=.165,sq=1+.008*wob(t,.45),pitch=.22,roll=.02*wob(t,.7),neck=(0,-.05,0),poke=(0,0,.05),feet=((-.112,0,.012,-.22,0),(.112,0,-.012,.22,0)),look=(-.05,-.02),shut=0,arm=(.35+.10*wob(t,1.4),-.42),tail=(-.60+.20*np.sin(2*np.pi*1.3*t),.10*wob(t,2)),ears=(-.2,.3),sway=0,tongue=(0,-1,0)); q.update(k); return q
def lick_at(q,tgt,near):
    """slide the head so the tongue tip sits on a world point"""
    H=jet_pose(q)[1]; now=pt(H@tongue_bones(*q['tongue'])[-1],[0,-.02,TL*.84]); dp=np.linalg.inv(R('y',q['yaw'])[:3,:3]*JS)@(tgt-now); POKES.append(np.linalg.norm(dp)*JS*near); q['poke']=tuple(np.array(q['poke'])+near*dp); return q
POKES=[]
def lips_at(q,tgt,near):
    H=jet_pose(q)[1]; now=pt(H,[0,.165,.46]); dp=np.linalg.inv(R('y',q['yaw'])[:3,:3]*JS)@(tgt-now); q['poke']=tuple(np.array(q['poke'])+near*dp); return q
top=lambda G,h=.085:G[:3,3]+G[:3,1]*h
bump=lambda t,a,r=.10,h=.06,f=.12:ss(a-r,a,t)*(1-ss(a+h,a+h+f,t))
# ================================================================ N1  Mia "I think he's thirsty..." .9-2.3   Leo "I brought some chocolate milk!" 3.4-5.1
def leo1(t):
    dip=ss(2.30,2.72,t)*(1-ss(2.92,3.25,t)); up=ss(2.95,3.30,t); q=base(t,.10+.90*dip-.10*up,yaw=YL-34*D*ss(2.2,2.6,t)*(1-ss(2.95,3.3,t))-18*D*up)
    b=0.; q['lift']=.014*b; q['flift']=(max(0,.014*b-.006),)*2
    q['chest']=(9*D*dip+14*D*dip-5*D*up,-6*D*up+keys(t,(1.0,0),(1.4,-8*D),(2.2,-4*D)),1.5*D*wob(t,.4)); q['pitch']=18*D*dip
    q['head']=(keys(t,(.5,8*D),(1.0,-30*D),(1.9,-26*D),(2.3,4*D),(2.9,0),(3.25,-6*D),(3.7,-34*D),(4.6,-30*D),(5.1,14*D),(6,16*D)),keys(t,(0,4*D),(1.0,-6*D),(1.8,-2*D),(2.6,16*D),(2.9,14*D),(3.3,-12*D),(4.5,-7*D),(5.4,0))+1.5*D*b,keys(t,(0,-4*D),(1.1,6*D),(2.6,0),(3.4,8*D),(4.3,-5*D),(5.3,6*D)))
    q['look']=JE(t) if t<.75 or 2.05<t<2.3 or t>4.95 else (PACK+[0,.2,0] if 2.3<t<3.0 else MF_(t)); q['shut']=blinks(t,.72,2.28,3.02,4.92); q['face']=(0,0,0,.002+.006*up*(1-ss(4.6,5.4,t)),0)
    p0=np.array([-.13,.33,.13]); p1=np.array([-.165,.520,.100]); u=ss(2.92,3.32,t); p=p0+(p1-p0)*u+[0,.004*b,0]
    q['aL']=arm(t,(2.0,HANG(1)),(2.6,FISTS(1)),(3.0,FISTS(1)),(3.35,dict(FISTS(1),up=(.8,-.45,.35))),(5.4,HANG(1))); q['aR']=arm(t,(2.0,HANG(-1)),(2.6,dict(HANG(-1),curl=GRIP)),(6,dict(HANG(-1),curl=GRIP))); hold(q,-1,p,(-.05,.10+.2*u,1),(0,1,-.1),k=ss(2.2,2.65,t)); return q
def pant(t,q,a=1):
    s=np.sin(2*np.pi*3.0*t); q['tongue']=(.80*a,(-1.15+.18*s),.10*wob(t,.6)); y,n,r=q['neck']; q['neck']=(y,n+.008*np.sin(2*np.pi*3*t-.9)*a,r); q['sq']+=.006*s*a; return q
def jet1(t):
    q=jbase(t,at=JET+[.05+.06*ss(2.25,2.6,t),0,0],pitch=.27,neck=(snap(t,(0,.05),(1.3,.35),(2.6,.05),(3.3,.12)),.10-.12*ss(3.1,3.4,t),snap(t,(0,.10),(1.3,-.10),(2.7,.24),(3.3,-.15),(4.7,.20))),ears=(keys(t,(0,-.65),(3.0,-.65),(3.3,.35),(5,.1)),keys(t,(0,-.30),(3.0,-.30),(3.3,.75),(5,.5))),shut=min(1,.42*(1-ss(3.0,3.2,t))+blinks(t,1.25,2.65,4.4)),tail=(-.62+.12*wob(t,.6)+.18*np.sin(2*np.pi*1.9*t)*ss(3.2,3.6,t),-.25*(1-ss(3.1,3.5,t))))
    return pant(t,q,1-.35*ss(3.0,3.4,t))
def mia_b(t,at=MIA,yaw=24*D,lean=0,**k):
    q=mstand(t,yaw); q.update(at=np.array(at,float),shift=(.007*wob(t,.33),0),pitch=.3*lean,proll=1.1*D*wob(t,.33),chest=(.7*lean,4*D,1.5*D*wob(t,.27)),head=(0,0,0),aL=marm(t,(0,MD(1))),aR=marm(t,(0,MD(-1))),elim=12*D,shut=0,lid=-54*D); q.update(k); return q
def mia1(t):
    ln=keys(t,(.3,2*D),(.9,8*D),(2.4,7*D),(3.4,2*D),(3.9,-5*D),(5,-3*D))
    return mia_b(t,lean=ln,head=(keys(t,(.2,14*D),(1.2,20*D),(2.2,16*D),(3.0,6*D),(6,4*D))+1.2*D*wob(t,.5),keys(t,(0,4*D),(1.0,9*D),(2.6,6*D),(3.7,1*D),(5,8*D))-.4*ln,keys(t,(0,-3*D),(1.1,8*D),(2.4,5*D),(3.8,-6*D),(5.5,-9*D))),look=JE(t) if t<2.75 else LEO+[-.05,.66,.12],shut=blinks(t,.55,2.72,3.75,5.3),lid=keys(t,(0,-58*D),(3.6,-60*D),(3.95,-70*D),(4.9,-44*D)),aR=marm(t,(.5,MD(-1)),(1.1,MD(-1,up=(-.12,-1,.22),fore=(.15,-.25,.9),hand=(.25,-.1,.9))),(2.5,MD(-1,up=(-.12,-1,.22),fore=(.12,-.35,.9),hand=(.2,-.2,.9))),(3.3,MD(-1))))
# ================================================================ N2  Mia "Milk? .5-.9  Leo! 1.4-1.8  That's gross! 2.4-3.1  It's gonna be all warm and disgusting by now. 3.6-5.6"
def mia2(t):
    ln=keys(t,(0,-3*D),(.4,3*D),(1.0,2*D),(1.4,7*D),(2.1,5*D),(2.45,-7*D),(3.3,-4*D),(3.8,4*D),(5.6,-3*D)); P=MD(-1,up=(-.20,-1,.30),fore=(-.12,.35,.9),hand=(-.10,.8,.6),shrug=.014); Q=MD(-1,up=(-.35,-.85,.35),fore=(-.35,.25,.9),hand=(-.6,.5,.5),shrug=.010); S=MD(1,up=(.35,-.9,.25),fore=(.45,-.15,.85),hand=(.7,.1,.6),shrug=.018)
    sh=np.sin(2*np.pi*2.2*(t-2.4))*ss(2.4,2.6,t)*(1-ss(3.0,3.3,t))
    return mia_b(t,yaw=30*D,lean=ln,head=(keys(t,(0,8*D),(.5,11*D),(1.4,14*D),(2.3,10*D),(2.6,-10*D),(3.3,-6*D),(3.8,12*D),(4.7,6*D),(5.3,10*D),(6,12*D))+5*D*sh,keys(t,(0,4*D),(.5,-3*D),(1.0,2*D),(1.5,-6*D),(2.2,0),(2.6,-7*D),(3.4,0),(4.2,6*D),(5.4,-1*D),(6,4*D))-.3*ln,keys(t,(0,-6*D),(.5,7*D),(1.5,-7*D),(2.6,6*D),(3.7,-5*D),(4.6,8*D),(5.6,-8*D))),
        look=LEO+[.14,.66,.02] if not 2.42<t<3.35 else MIA+[.9,.55,1.6],shut=max(blinks(t,.95,2.34,3.36,5.75),.55*ss(2.45,2.6,t)*(1-ss(3.05,3.2,t))),lid=keys(t,(0,-66*D),(.9,-62*D),(1.4,-70*D),(2.2,-60*D),(2.6,-36*D),(3.5,-44*D),(5,-46*D)),aR=marm(t,(1.9,MD(-1)),(2.35,P),(3.2,P),(3.7,Q),(4.4,dict(Q,fore=(-.25,.35,.9))),(5.1,Q),(6,MD(-1,up=(-.12,-1,.2),fore=(-.1,-.5,.8)))),aL=marm(t,(3.3,MD(1)),(3.8,S),(4.5,dict(S,fore=(.40,-.02,.85))),(5.2,S),(6,MD(1))))
# ================================================================ N3  Leo "Well... .5-.9  I don't care. 1.5-2.3"  opens 2.6  sniffs 3.3  recoils 3.7  "it's... 5.0-5.3  fine. 6.0-6.4"
def leo3(t):
    sn=ss(3.0,3.35,t)*(1-ss(3.62,3.74,t)); rec=ss(3.64,3.80,t)*(1-ss(4.5,4.95,t)); tw=ss(2.35,2.5,t)*(1-ss(2.72,2.8,t)); op=ss(2.74,2.95,t); cough=np.sin(2*np.pi*4.2*(t-3.8))*rec*(1-ss(4.1,4.5,t))
    q=base(t,.06,yaw=14*D); q['chest']=(5*D*sn-11*D*rec+1.2*D*cough,keys(t,(0,3*D),(1.6,-3*D),(2.4,1*D),(3.7,1*D),(3.9,-9*D),(5,0)),1.4*D*wob(t,.4)+3*D*rec); q['shift']=(.006*wob(t,.35),-.014*rec)
    q['head']=(keys(t,(0,-16*D),(.8,-20*D),(1.4,-4*D),(2.2,-14*D),(2.5,-2*D),(3.6,-3*D),(3.80,-34*D),(4.5,-28*D),(4.95,-6*D),(5.5,-22*D),(6.6,-26*D)),keys(t,(0,-2*D),(.6,3*D),(1.0,6*D),(1.5,-7*D),(2.2,-5*D),(2.55,11*D),(3.0,12*D),(3.35,17*D),(3.62,18*D),(3.80,-15*D),(4.4,-9*D),(5.0,4*D),(5.8,-3*D),(6.1,-7*D),(6.6,-5*D))+2.0*D*cough,keys(t,(0,5*D),(1.0,-5*D),(1.6,7*D),(2.4,0),(3.6,0),(3.85,-12*D),(4.7,-6*D),(5.2,6*D),(6.1,-6*D),(7,-3*D)))
    mia=np.array([-.75,1.0,.55]); btl=LEO+[.02,.42,.25]; q['look']=mia if t<1.0 or 1.40<t<2.3 or 5.45<t else (btl if not 3.75<t<4.9 else np.array([-.5,1.1,1.5])); q['shut']=min(1,blinks(t,.98,2.28,4.92,5.7)+.96*ss(3.64,3.72,t)*(1-ss(4.35,4.6,t))); q['lid']=keys(t,(0,-60*D),(4.4,-60*D),(4.8,-50*D),(5.9,-66*D),(6.2,-72*D)); q['face']=vkeys(t,(3.5,(0,0,0,.002,0)),(3.75,(.010,-.002,.006,-.005,0)),(4.6,(.009,0,.003,.004,.003)),(5.8,(.004,.002,0,.006,.0)),(6.1,(-.004,.006,-.002,.009,0)))
    p=np.array([-.058,.420,.125])+np.array([0,.040,.012])*sn+np.array([-.030,-.040,.0])*rec*(1-ss(4.4,4.9,t)); q['aR']=arm(t,(0,dict(HANG(-1),curl=GRIP))); hold(q,-1,p,(.62,.16,.80),(0,1,-.10+.15*sn))
    L1=np.array([.050,.505,.125]); L2=np.array([.150,.395,.10]); w=ss(1.95,2.3,t); q['aL']=arm(t,(0,HANG(1)),(1.4,HANG(1)),(1.9,dict(HANG(1),fore=(.35,-.35,.9))),(2.3,dict(HANG(1),curl=[(45*D,50*D)]*4)),(7,dict(HANG(1),curl=[(45*D,50*D)]*4))); a=np.array([-.75,-.12,.55])*(1-op)+np.array([.2,-.1,1])*op; a=R('y',35*D*np.sin(2*np.pi*2*(t-2.35))*tw)[:3,:3]@a; hold(q,1,L1*(1-op)+L2*op,a,(0,1,0),k=w,palm=(0,-1,0) if op<.02 else un(np.array([0,-1,0])*(1-op)+np.array([-1,-.1,.1])*op)); return q
# ================================================================ N4  Jet laps.  Leo "See!" 4.0-4.4   Mia, off screen "Ugh! Gross." 5.0-6.0
ROLL=-.55
LAP=[1.45,1.80]+[2.95+.29*i for i in range(14)]
def leo4(t):
    q=base(t,.35,yaw=62*D); gl=ss(3.65,3.9,t)*(1-ss(4.9,5.2,t)); g=0.; q['pitch']=8*D; q['chest']=(11*D-4*D*gl,0,1.2*D*wob(t,.4)+1.2*D*g*ss(4,4.3,t)); q['head']=(-14*D-42*D*gl+3*D*wob(t,.33),-9*D+keys(t,(0,4*D),(1.4,6*D),(2.1,-2*D),(2.8,4*D),(3.9,-7*D),(5.2,2*D))+1.4*D*g,keys(t,(0,6*D),(1.5,10*D),(2.2,-4*D),(3.2,6*D),(3.95,9*D),(5.3,-3*D),(7,4*D)))
    q['look']=JE(t)-[.05,.03,0] if not 3.7<t<5.0 else MF_(t)+[0,0,.4]; q['shut']=blinks(t,.8,3.66,5.1); q['face']=(0,.006*ss(3.0,3.3,t),-.003*ss(3.0,3.3,t),.003+.009*ss(3.0,3.3,t),0); q['lid']=-60*D-14*D*ss(2.3,2.5,t)
    k=ss(-.2,.75,t); q['aR']=arm(t,(0,dict(HANG(-1),curl=GRIP))); hold(q,-1,(-.105,.375,.135),(.30,.10,1),(0,1,.1)); offer(q,k,reach=np.array(RCH)+[0,.004*g,0],thumb=(.62+.30*ss(1.0,1.5,t),1,0)); q['aL']=arm(t,(0,HANG(1)),(3.0,HANG(1)),(3.5,FISTS(1)),(5.4,HANG(1))); return q
def bottle(q,k=1): return inhand(leo_rig(q),-1,RB)
def jet4(t):
    greedy=ss(2.75,3.0,t); near=max(ss(1.10,1.45,t)*(1-ss(1.88,2.25,t))*.999,greedy); lap=max([bump(t,a,.10,.03,.12) for a in LAP]+[0]); st=max([ss(a-.03,a+.09,t)*(1-ss(a+.09,a+.17,t)) for a in LAP]+[0])
    q=jbase(t,at=JET-[.105+.036*ss(-.2,1.3,t),0,0],pitch=.30,neck=(snap(t,(0,.05),(.9,.02),(2.35,.10),(2.75,0)),.10*near-.04*(1-near),snap(t,(0,.20),(.9,.02),(2.35,.36),(2.75,.02))*(1-greedy)),ears=(keys(t,(0,-.1),(1.3,-.45),(2.2,-.4),(2.4,.45),(3,.1),(5,.35)),keys(t,(0,.4),(1.3,0),(2.2,0),(2.4,.9),(3,.5),(5,.7))),lid=-1.06-.24*ss(2.3,2.45,t),shut=min(1,blinks(t,.85,2.02,2.62,4.6)+.05*lap),tail=(-.60+(.10+.30*greedy)*np.sin(2*np.pi*(1.2*t+1.1*max(0,t-2.7))),.12*wob(t,2)),tongue=(.12*(1-greedy)*0+(.30*greedy+(.62-.30*greedy)*lap),-1.5+.8*st,0,ROLL))
    if near>0: G=bottle(leo4(t)); tg=q['tongue']; q['tongue']=(.62,-1.1,0,ROLL); q=lick_at(q,top(G,.074)+[.006,.002,0],near); q['tongue']=tg
    return q
# ================================================================ N5  Leo "You hungry, buddy? .5-1.4  Here, try this. 2.0-2.8"  bite 3.4  "Oh, come on." Mia 6.0-6.6
BITE=82/24.
def leo5(t):
    q=base(t,.20,yaw=50*D); off=ss(.95,1.75,t); fl=ss(4.02,4.20,t)*(1-ss(5.1,5.7,t)); q['pitch']=5*D; bk=ss(2.8,3.15,t)*(1-ss(3.6,3.9,t)); q['chest']=(6*D*off-15*D*fl-7*D*bk,0,1.3*D*wob(t,.4)+3*D*fl); q['head']=(keys(t,(0,-6*D),(1.0,-10*D),(1.4,-4*D),(2.4,-16*D),(4.0,-14*D),(4.2,-24*D),(5.6,-14*D),(6.1,-60*D),(7,-56*D)),keys(t,(0,8*D),(.5,0),(1.3,3*D),(2.1,-4*D),(3.3,4*D),(4.2,-9*D),(5.4,2*D),(6.3,-3*D))-5*D*bk+2*D*fl*np.sin(2*np.pi*3*t),4*D*bk+keys(t,(0,8*D),(1.0,-5*D),(2.1,7*D),(3.2,-3*D),(4.2,10*D),(5.6,3*D),(6.3,-8*D)))
    q['look']=JE(t) if t<5.85 else MF_(t); q['shut']=min(1,blinks(t,.35,1.6,3.0,5.82)+.8*bump(t,4.18,.08,.05,.15)); q['lid']=keys(t,(3.9,-60*D),(4.3,-76*D),(5.8,-62*D)); q['face']=vkeys(t,(0,(0,.002,0,.004,0)),(3.9,(0,.002,0,.004,0)),(4.15,(.008,-.002,-.006,.008,0)),(7,(.006,0,0,.003,.003)))
    q['aR']=arm(t,(0,dict(HANG(-1),curl=BOWL))); hold(q,-1,(-.10,.36,.13),(.05,.04,1),(-1,.0,0),palm=(0,1,.12)); offer(q,off*(1-.75*fl)*(1-ss(5.5,6.05,t)),palm=(-.05,1,.12)); q['aL']=arm(t,(0,HANG(1)),(7,HANG(1))); return q
def apple(q): return inhand(leo_rig(q),-1,RA,up=(.1,1,.1))
HACK=[4.05,4.50,4.92,5.30]
def jet5(t):
    sn=ss(-.1,.02,t)*(1-ss(.75,1.0,t)); near=ss(2.95,3.20,t)*(1-ss(3.50,3.72,t)); bit=ss(BITE-.12,BITE,t)*(1-ss(BITE,BITE+.12,t)); h=max(bump(t,a,.10,.04,.16) for a in HACK); fit=ss(3.92,4.05,t)*(1-ss(5.4,5.7,t)); frz=ss(3.72,3.80,t)*(1-ss(3.92,4.0,t)); back=keys(t,(3.95,0),(4.35,.10),(5.0,.15)); chew=np.sin(2*np.pi*4.5*t)*ss(3.52,3.6,t)*(1-ss(3.74,3.8,t))
    h1=np.clip((t-2.50)/.30,0,1); h2=np.clip((t-3.74)/.24,0,1); inn=.15*(ss(0,1,h1)-ss(0,1,h2)); hopy=0.
    q=jbase(t,at=JET+[back-inn+.07*(1-ss(0,1,h1)),hopy,0],fwd=.12*near,pitch=.24+.10*near+.20*sn+.09*h-.10*frz,neck=(snap(t,(0,.55),(1.05,.05),(1.9,.12),(2.6,.0),(4.0,.0),(5.75,.30))+.10*np.sin(2*np.pi*2.0*t)*fit*(1-h),.42*sn+.05*near+.17*h-.18*frz-.12*fit*(1-h)+.05*chew,snap(t,(0,.15),(1.05,.0),(1.9,.34),(2.6,-.05),(3.7,.0),(5.75,-.24))+.08*np.sin(2*np.pi*1.6*t)*fit),poke=(0,-.20*sn-.04*h,.05+.10*sn+.05*h),perk=1-ss(3.7,4.0,t),ears=(keys(t,(0,1.42),(1.2,1.30),(2.4,1.45),(3.6,1.45),(3.85,.95),(4.05,-.7),(5.6,-.6),(7,-.4)),keys(t,(0,1.0),(1.2,1.25),(2.4,1.1),(3.6,1.2),(3.8,1.1),(4.05,-.3),(5.6,-.3),(7,0))),shut=min(1,blinks(t,1.02,2.55,6.2)+.98*h+.45*fit*(1-h)+.3*ss(5.5,5.9,t)),lid=-1.06-.22*frz,tongue=(max(.95*fit*(.55+.45*h),.35*ss(5.5,5.8,t)),-1.2+.5*h,.3*np.sin(2*np.pi*2.4*t)*fit),tail=(-.55+.2*wob(t,1.3)-.2*frz,.35*h-.2*fit))
    q['lift']+=-.008*h+.010*frz; q['sq']+=-.03*h+.02*frz; q['look']=(-.05,.18*sn)
    if near>0: q=lips_at(q,apple(leo5(min(t,3.55)))[:3,3]+[.040-.014*bit,.004,0],near)
    return q
def mia5(t):
    sl=ss(5.6,5.95,t)*(1-ss(6.7,7.2,t)); ln=keys(t,(0,3*D),(2.5,7*D),(3.9,6*D),(4.2,-7*D),(5.4,-3*D),(6,2*D))
    return mia_b(t,lean=ln,head=(keys(t,(0,15*D),(2,18*D),(4.2,10*D),(5.5,14*D),(6.2,8*D),(7,4*D)),keys(t,(0,9*D),(3.0,10*D),(4.2,3*D),(5.6,4*D),(5.95,-11*D),(6.5,-8*D),(7,2*D))-.35*ln,keys(t,(0,-4*D),(1.8,4*D),(3.2,-3*D),(4.2,8*D),(6.0,-9*D),(7,-6*D))),look=JE(t) if t<5.75 else (MIA+[.7,1.75,1.4] if t<6.45 else LEO+[0,.7,.1]),shut=blinks(t,1.1,2.9,4.12,5.72,6.45),lid=keys(t,(0,-54*D),(4.0,-54*D),(4.2,-72*D),(5.5,-58*D),(6.0,-48*D)),
        aL=marm(t,(4.0,MD(1)),(4.25,MD(1,fore=(.18,-.75,.6),shrug=.016)),(5.5,MD(1)),(5.9,MD(1,up=(.32,-.95,.12),fore=(.42,-.45,.75),hand=(.6,.0,.7),shrug=.020)),(6.7,MD(1))),aR=marm(t,(4.0,MD(-1)),(4.25,MD(-1,fore=(-.18,-.75,.6),shrug=.016)),(5.5,MD(-1)),(5.9,MD(-1,up=(-.32,-.95,.12),fore=(-.42,-.45,.75),hand=(-.6,.0,.7),shrug=.020)),(6.7,MD(-1))))
# ================================================================ N6  Leo "Um... .5-.8  sour patch kids? 1.4-2.3   Here you go, buddy. 3.0-3.8  Try a blue one. 4.2-4.9"  tongue takes it 5.4
TAKE=130/24.; PICK=58/24.
def leo6(t):
    q=base(t,.12,yaw=40*D); dig=ss(1.95,2.2,t)*(1-ss(2.42,2.6,t)); off=ss(2.60,3.30,t); joy=ss(TAKE+.04,TAKE+.2,t); q['pitch']=4*D; q['chest']=(6*D*dig+7*D*off-8*D*joy,-4*D,1.3*D*wob(t,.4)); q['head']=(keys(t,(0,2*D),(.6,-8*D),(1.0,-2*D),(1.5,14*D),(2.0,2*D),(2.4,0),(3.0,-6*D),(5.4,-10*D),(5.7,-16*D)),keys(t,(0,12*D),(.6,11*D),(1.1,12*D),(1.45,-5*D),(1.95,2*D),(2.2,14*D),(2.5,12*D),(3.0,-5*D),(4.0,1*D),(4.4,-5*D),(5.4,3*D),(5.6,-9*D)),keys(t,(0,-5*D),(.9,6*D),(1.5,10*D),(2.2,0),(3.0,8*D),(4.1,-6*D),(4.8,5*D),(5.6,-4*D)))
    bag=LEO+[.10,.40,.24]; q['look']=bag if t<1.25 or 1.9<t<2.55 else JE(t); q['shut']=blinks(t,.4,1.22,1.88,2.54,4.0,5.6); q['face']=(0,.006*joy,-.004*joy,.004+.004*ss(1.3,1.5,t)+.002*joy,0); q['lid']=-60*D-14*D*joy
    q['aL']=arm(t,(0,dict(HANG(1),curl=GRIP))); hold(q,1,np.array([.075,.400,.115])+np.array([.03,-.03,-.02])*off,(-.45,.15,.9),(.0,1,-.12))
    p0=np.array([-.10,.40,.095]); p1=np.array([-.020,.468,.128]); p2=np.array([-.035,.452,.133]); a=ss(1.85,2.15,t); p=(p0*(1-a)+p1*a)*(1-ss(0,.5,off))+p0*ss(0,.5,off); q['aR']=arm(t,(0,dict(HANG(-1),curl=BOWL)),(2.3,dict(HANG(-1),curl=BOWL)),(2.6,dict(HANG(-1),curl=FLAT))); o2=ss(0,.6,off); pal=un(np.array([.5,-.6,.3])*(1-o2)+np.array([0,1,.1])*o2+[.0,.0,.25*o2*(1-o2)*4]); hold(q,-1,p,un(np.array([.6,-.1,.8])*(1-o2)+np.array([.06,.06,1])*o2),(0,1,0),palm=pal); offer(q,off,palm=(-.05,1,.12)); return q
def candy(q): return inhand(leo_rig(q),-1,RC)
def jet6(t):
    near=ss(TAKE-.18,TAKE-.03,t)*(1-ss(TAKE+.05,TAKE+.22,t)); ln=ss(TAKE-.30,TAKE-.04,t)*(1-ss(TAKE+.05,TAKE+.40,t)); sni=ss(3.4,3.7,t)*(1-ss(4.6,4.9,t)); hz=np.sin(2*np.pi*3.2*t)*sni; gulp=bump(t,TAKE+.36,.06,.02,.10)
    q=jbase(t,at=JET+[.02-.045*ln,0,0],fwd=.25*ln,pitch=.20+.08*sni+.12*ln,neck=(snap(t,(0,.20),(1.55,.05),(2.7,.10),(5.0,0)),.02+.06*sni+.05*hz+.06*near-.20*gulp,snap(t,(0,-.20),(1.55,.30),(2.7,-.10),(4.2,.18),(5.0,.02))),poke=(0,-.05*sni+.012*hz,.05+.07*sni),ears=(keys(t,(0,-.5),(1.4,-.4),(1.6,.2),(3.4,-.2),(5.0,-.1),(5.9,.6)),keys(t,(0,-.1),(1.4,0),(1.6,.7),(3.4,.3),(5.0,.4),(5.9,1.0))),shut=min(1,blinks(t,.8,2.68,3.9)+.25*near+.9*gulp),tongue=(.66*near,-.9+.5*ss(TAKE,TAKE+.1,t),0,ROLL*.6),tail=(-.60+.2*np.sin(2*np.pi*1.4*t),.1*wob(t,2)),lid=-1.06-.25*ss(TAKE+.42,TAKE+.50,t))
    if near>0: q=lick_at(q,candy(leo6(min(t,TAKE)))[:3,3]+[0,.012,0],near)
    return q
# ================================================================ N7  he goes wild.  Leo "He likes it! .7-1.4  You like it! 1.8-2.5  How about a red? 3.3-4.2"   Mia "Wow. 5.0-5.3  Nice work, Leo. 5.6-6.5"
HOPS=[(.30,.48,.14,1),(1.95,.34,.045,0)]
def jet7(t):
    air=0; spin=0; cr=0; up=0
    for a,d,h,s in HOPS:
        u=np.clip((t-a)/d,0,1); air+=h*4*u*(1-u); spin+=s*2*np.pi*ss(.02,.98,u); m_=min(1,h/.14); cr=max(cr,m_*ss(a-.16,a-.03,t)*(1-ss(a,a+.05,t)),.6*m_*ss(a+d,a+d+.05,t)*(1-ss(a+d+.06,a+d+.26,t))); up=max(up,m_*ss(0,.2,u)*(1-ss(.75,1,u)))
    beg=ss(3.3,3.5,t)*(1-ss(4.2,4.35,t)); x=.05+.03*np.sin(2*np.pi*.36*t)*(1-ss(2.9,3.3,t))*ss(.2,.9,t); buzz=.2*np.sin(2*np.pi*9*t)*(1-.5*beg)
    q=jbase(t,at=JET+[x,air,0],yaw=YJ-spin,pitch=.18-.10*up+.06*beg,neck=(.13*np.sin(2*np.pi*.8*t)*(1-beg)+.012*buzz,-.10-.12*up+.16*cr,.16*np.sin(2*np.pi*.6*t+.5)*(1-beg)+snap(t,(3.0,0),(3.4,.28),(3.9,-.22),(4.3,0))),ears=(-.1+.9*up-.5*cr+.35*beg,.4+.8*up-.5*cr+.35*beg),shut=min(1,blinks(t,1.5,3.2,5.2)+.5*cr),lid=-1.26,tongue=(.55*(1-beg)*ss(.1,.4,t)*(.6+.4*up),-.7-.4*cr+.6*up,.2*np.sin(2*np.pi*.8*t)),tail=(-.45+.38*np.sin(2*np.pi*2.9*t),.35*up),arm=(.35-.9*up+.15*buzz,-.42),feet=((-.112,.012*up,.012,-.22,.5*up),(.112,.020*up,-.012,.22,.35*up)))
    q['lift']+=-.075*cr+.02*up; q['sq']+=-.09*cr+.07*up; q['roll']=.10*np.sin(2*np.pi*1.7*t)*up; return q
def leo7(t):
    b=0.; off=ss(2.95,3.4,t); m=ss(4.95,5.2,t); q=base(t,.04+.06*off,yaw=36*D); q['lift']=.030*b; q['flift']=(max(0,.030*b-.008),)*2; q['chest']=(-6*D+13*D*off*(1-m),-3*D,1.5*D*wob(t,.4)); q['head']=(keys(t,(0,-6*D),(.6,-10*D),(.9,-52*D),(1.45,-46*D),(1.8,-4*D),(3.2,-8*D),(4.6,-8*D),(5.2,-58*D),(7,-54*D)),keys(t,(0,-7*D),(1.0,-9*D),(1.8,-4*D),(3.0,2*D),(3.5,-3*D),(4.6,2*D),(5.3,-7*D),(6.6,-9*D))+2*D*b,keys(t,(0,5*D),(.9,8*D),(1.9,-6*D),(3.3,8*D),(4.3,-4*D),(5.3,9*D),(6.6,4*D)))
    J=jet7(t)['at']; q['look']=MF_(t) if .75<t<1.6 or t>5.05 else J+[-.14,.62,.08]; q['shut']=blinks(t,.72,1.62,3.0,5.02,6.3); q['face']=(0,.006,-.004*(1-off),.008-.003*off,0); q['lid']=-70*D
    U=lambda sg:dict(up=(sg*.60,-.10,.85),fore=(-sg*.05,1,.45),hand=(0,1,.25),curl=OPEN,spread=8*D); q['aL']=arm(t,(0,dict(HANG(1),curl=GRIP))); hold(q,1,np.array([.105,.37,.095])+[0,.05*b*(1-off),0],(-.15,.1,1),(0,1,-.12))
    q['aR']=arm(t,(0,dict(HANG(-1),curl=FLAT)),(.45,U(-1)),(2.4,U(-1)),(2.8,dict(FISTS(-1),curl=BOWL)),(3.1,dict(HANG(-1),curl=FLAT))); r=off*(1-ss(4.9,5.4,t))
    if off>0: hold(q,-1,(-.10,.42,.095),(.06,.06,1),(0,1,0),k=off,palm=(0,1,.1)); offer(q,off*(1-ss(4.9,5.4,t)),palm=(-.05,1,.12),tw=45*D)
    return q
def mia7(t):
    a=ss(.2,.5,t); ln=keys(t,(0,-4*D),(.4,-8*D),(2.6,-3*D),(4.6,0),(5.6,4*D)); J=jet7(t)['at']; yy=6*D*np.sin(2*np.pi*.36*t-.4)*(1-ss(2.9,3.3,t))
    return mia_b(t,lean=ln,head=(keys(t,(0,12*D),(3,14*D),(4.5,16*D),(4.9,15*D),(5.5,2*D),(7,3*D))+yy,keys(t,(0,0),(.5,-4*D),(2.8,4*D),(4.9,-4*D),(5.3,3*D),(5.7,7*D),(6.6,5*D))-.35*ln,keys(t,(0,4*D),(1.3,-6*D),(2.6,6*D),(4.0,-4*D),(5.0,5*D),(5.7,-9*D),(7,-5*D))),look=J+[-.14,.62,.08] if t<5.45 else LEO+[0,.72,.1],shut=blinks(t,1.9,3.4,5.42,6.5),lid=keys(t,(0,-60*D),(.35,-76*D),(3.0,-70*D),(5.2,-66*D),(5.8,-54*D)),aL=marm(t,(0,MD(1)),(.45,MD(1,up=(.28,-.95,.25),fore=(.12,-.2,.95),hand=(.15,.4,.9),shrug=.016)),(2.4,MD(1,up=(.2,-1,.15),fore=(.10,-.5,.85))),(3.4,MD(1))),aR=marm(t,(0,MD(-1)),(.45,MD(-1,up=(-.28,-.95,.25),fore=(-.12,-.2,.95),hand=(-.15,.4,.9),shrug=.016)),(2.4,MD(-1,up=(-.2,-1,.15),fore=(-.10,-.5,.85))),(3.4,MD(-1))))
def still_leo(t): q=base(t,.06,yaw=14*D); q['aR']=arm(t,(0,dict(HANG(-1),curl=GRIP))); hold(q,-1,(-.058,.42,.125),(.62,.16,.80),(0,1,-.1)); q['look']=MF_(t); q['head']=(-30*D,-4*D,4*D); return q
def leo2(t):
    """proud, then his face falls at 'gross', he checks the bottle, looks back up at her"""
    d=ss(2.45,2.85,t); chk=ss(3.75,4.05,t)*(1-ss(4.85,5.15,t)); b=0.
    q=base(t,.06,yaw=(2+12*ss(4.8,5.8,t))*D); q['at']=LEO+[.17,0,-.13]; q['chest']=(-4*D+8*D*d+3*D*chk,-6*D+4*D*d,1.4*D*wob(t,.4)); q['lift']=.008*b; q['flift']=(max(0,.008*b-.006),)*2
    q['head']=(keys(t,(0,-34*D),(1.3,-36*D),(2.3,-33*D),(2.7,-38*D),(3.6,-32*D),(4.05,-4*D),(4.8,-6*D),(5.2,-26*D),(6,-24*D)),keys(t,(0,-9*D),(.6,-6*D),(1.4,-11*D),(2.4,-8*D),(2.75,1*D),(3.6,-3*D),(4.05,14*D),(4.8,13*D),(5.2,-4*D),(6,-2*D)),keys(t,(0,5*D),(1.4,-5*D),(2.5,6*D),(2.9,-7*D),(4.0,3*D),(5.2,-5*D),(6,4*D)))
    q['look']=MF_(t) if not 3.78<t<4.9 else q['at']+[.02,.42,.25]; q['shut']=blinks(t,.7,2.44,3.76,4.92); q['face']=(.004*d,.006*(1-d),.004*d-.003*(1-d),.006*(1-d)-.003*d,0); q['lid']=-64*D+6*D*d
    q['aL']=arm(t,(0,HANG(1)),(6,HANG(1))); q['aR']=arm(t,(0,dict(HANG(-1),curl=GRIP))); hold(q,-1,np.array([-.075,.455,.135])+np.array([.017,-.035,-.010])*d,(.55,.16,.80),(0,1,-.1)); return q
LF=dict(n1=leo1,n2=leo2,n3=leo3,n4=leo4,n5=leo5,n6=leo6,n7=leo7); MF=dict(n1=mia1,n2=mia2,n5=mia5,n7=mia7); JF=dict(n1=jet1,n4=jet4,n5=jet5,n6=jet6,n7=jet7)
NP_=8; HID=Tr([0,-20,0])
def props(k,u,o):
    """bottle, cap, apple, bitten apple, blue, red, bag, pack"""
    r=[HID]*7+[Tr(PACK)@R('y',12*D)]
    if k in('n1','n2','n3','n4') and not(k=='n1' and u<2.86):
        G=inhand(o,-1,RB); r[0]=G
        if k in('n1','n2') or (k=='n3' and u<2.72): r[1]=G@Tr([0,.075,0])
        elif k=='n3': c=inhand(o,1,.016); w=ss(2.72,2.90,u); C=c.copy(); C[:3,3]=(G@Tr([0,.075,0]))[:3,3]*(1-w)+c[:3,3]*w; r[1]=C
    if k=='n5': r[2 if u<BITE-1e-4 else 3]=inhand(o,-1,RA,up=(.1,1,.1))
    if k in('n6','n7'): r[6]=inhand(o,1,.020)@Tr([0,.018,0])@R('y',90*D)
    if k=='n6' and u>=PICK-1e-4:
        G=inhand(o,-1,RC)
        if u>TAKE+.02:
            j=jet6(u); H=jet_pose(j)[1]; G=Tr(pt(H@tongue_bones(*j['tongue'])[-1],[0,.030,TL*.80])) if j['tongue'][0]>.16 else HID
        r[4]=G
    if k=='n7' and u>=2.9: r[5]=inhand(o,-1,RC)
    return r
def go(TT):
    Lz=[];trk=[];
    for t in TT:
        k,u=shot(t); q=LF[k](u); Lz.append(leo_rig(q))
    return Lz
def reachcheck():
    """how far each held wrist misses its mark, mm (an arm that is too short shows here), and boy-creature clearance"""
    for k,f in LF.items():
        a,b=SHOTS[k]; w=[]; g=[]; POKES.clear()
        if k in JF:
            z=[(np.linalg.norm(np.array(jq.get('poke',(0,0,0))))*JS*1000,round(u,2)) for u in np.arange(0,b-a,1/24) for jq in [JF[k](u)]]; print(k,'head off neck mm',max(z))
        for u in np.arange(0,b-a,1/12):
            q=f(u); o=leo_rig(q)
            for s_,n,sg in ((12,'aR',-1),(5,'aL',1)):
                i=q[n].get('ik')
                if i and i['k']>.99: w.append((np.linalg.norm(pt(o[s_],[X0+sg*.260,.434,-.018])-i['wrist'])*1000,round(u,2),n))
            if k in JF:
                j=jet_pose(JF[k](u)); d=dist(j,skin(o),('head','body','arm')); m={x:y.min()*1000 for x,y in d.items()}; e=min(m,key=m.get); g.append((round(m[e]),e,round(u,2)))
        print(k,'worst miss',max(w) if w else None,'closest',sorted(g)[:3])
if __name__=='__main__':
    if 'check' in os.environ: reachcheck(); print('longest head slide m',max(POKES)); sys.exit()
    OVER.clear(); Lz=go(TT); print('leo overreach mm %.1f'%max(OVER)); OVER.clear(); Mz=[None]*NP
    for k,(a,b) in SHOTS.items():
        ii=[i for i,t in enumerate(TT) if shot(t)[0]==k]; f=MF.get(k,lambda t:dict(mia_b(0),at=np.array([0,-30,0]),look=np.array([0,-29,5.])))
        for i,m in zip(ii,mia_track(f,0,b-a+.1,[TT[i]-a for i in ii])): Mz[i]=m
    print('mia overreach mm %.1f'%max(OVER)); nb=len(MJ)
    write_bsk(OUT+'/leo.bsk',*L['body'],Lz); write_bsk(OUT+'/leo_eyes.bsk',*L['eyes'],[q[15:17] for q in Lz]); write_bsk(OUT+'/mia.bsk',*M_['body'],Mz); write_bsk(OUT+'/mia_eyes.bsk',*M_['eyes'],[q[nb+1:nb+3] for q in Mz])
    jt=jet_all(TT,shot,JF,OUT); trk=[]
    for i,t in enumerate(TT): k,u=shot(t); Q=np.eye(4); Q[0]=[k in JF,k in MF,True,0]; trk.append(jt[i]+[np.eye(4),Q]+props(k,u,Lz[i]))
    A=np.array(trk)[:,:,:3,:].astype('<f4'); assert np.isfinite(A).all(); open(OUT+'/track.bin','wb').write(struct.pack('<2I',A.shape[1],A.shape[0])+A.tobytes()); print('track',A.shape)
    E=lambda e,pz:np.array([[(m[:3,:3]@e.c+m[:3,3]) for m in q] for q in pz]).mean(1)
    ey=[np.array([(pt(q[15],L['eL'].c)+pt(q[16],L['eR'].c))/2 for q in Lz]),np.array([(pt(q[nb+1],M_['eL'].c)+pt(q[nb+2],M_['eR'].c))/2 for q in Mz]),(A[:,4,:,3]+A[:,5,:,3])/2]; np.save(OUT+'/eyes.npy',np.stack(ey))
