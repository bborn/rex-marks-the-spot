"""S2..S5 performances, loaded by s26_anim.py"""
from s26_rig import *
from s26_jet import JS,jet_pose,LIPZ
import __main__ as A
LEO,MIA,arm,marm,MD,DOWN=A.LEO,A.MIA,A.arm,A.marm,A.MD,A.DOWN
HOLD=.09
def snap(t,*k):
    """keys that snap late, the way a bird moves: (time it arrives, value)"""
    x=k[0][1]
    for (a,_),(b,y) in zip(k,k[1:]):
        if t>=b: x=y
        elif t>b-HOLD: return x+(y-x)*ss(b-HOLD,b,t)
    return x
# ================================================================ S2 Jetplane out of the ferns
J2a=np.array([1.58,0,-.32]); J2b=np.array([1.17,0,-.06])
def jet2(t):
    TO,LD=1.80,2.10; u=np.clip((t-TO)/(LD-TO),0,1); air=4*u*(1-u); at=J2a+(J2b-J2a)*(u*.85+.15*ss(0,1,u))+[0,.095*air,0]
    rise=keys(t,(.02,-.42),(.48,.02),(1.40,.0),(1.72,-.13),(1.82,.05),(2.10,.0),(2.19,-.12),(2.42,.03),(2.62,0)); sq=1+keys(t,(1.45,0),(1.72,-.09),(1.84,.09),(2.08,.03),(2.18,-.10),(2.42,.03),(2.65,0))+.010*wob(t,.9)
    roll=snap(t,(0,.10),(.72,.42),(1.12,-.36),(1.50,.03),(2.52,-.34),(2.84,.12)); yaw=snap(t,(0,.32),(.40,-.05),(.72,.10),(1.12,-.12),(1.5,0),(2.52,.12),(2.84,-.10)); nod=keys(t,(0,.12),(.45,-.06),(1.45,-.02),(1.72,.14),(1.86,-.14),(2.12,.10),(2.4,-.08))+.03*wob(t,1.1)
    side=keys(t,(.02,.16),(.52,0)); f=.40*air; w=.09*np.sin(2*np.pi*1.6*t)*ss(.4,.8,t)
    return dict(at=at+np.array([side,0,0]),yaw=-.72+.05*yaw,lift=.17+rise,sq=sq,pitch=.20+keys(t,(1.45,0),(1.72,.16),(1.9,-.10),(2.1,.10),(2.4,0)),roll=.25*w,neck=(yaw,nod,roll),poke=(0,0,keys(t,(0,-.02),(.5,.06),(1.72,0),(1.9,.08),(2.2,.04))),feet=((-.120,.02*air,-.012*u,-.25,f),(.120,.03*air,.018,.25,f)),
        look=(snap(t,(0,-.25),(.30,-.22),(1.12,-.08),(1.5,-.20),(2.84,-.10)),.02),shut=blinks(t,.90,1.96,2.60),arm=(keys(t,(.2,.35),(1.7,.55),(1.9,-.35),(2.2,.5),(2.7,.25))+.05*w,-.42),tail=(.30*np.sin(2*np.pi*1.5*t),.12*np.sin(2*np.pi*3*t)+.3*air),ears=(keys(t,(.1,-.95),(.55,.05),(1.2,-.35),(1.8,-.2),(2.3,.15),(3,-.15)),keys(t,(.1,-.9),(.5,.35),(1.1,.1),(1.8,.1),(2.3,.5),(3,.2))),sway=.10*np.sin(2*np.pi*1.3*t),drool=(.06,.12+.03*t))
def cam2(t): u=ss(-.5,3.5,t); return dict(eye=(.60,.50,2.42-.10*u),aim=(1.17-.03*u,.45,-.12),focus=(1.42-.1*u,.5,.02),focal=.595,stop=16)
# ================================================================ S3 "I don't think that's a puppy."
def mia3(t):
    # quiet to .75, line .75-2.55, quiet after. She draws back, chin in, shoulders up, hands gathered, and keeps an eye on it.
    q=A.mstand(t,14*D); sh=ss(.85,1.05,t)*(1-ss(2.35,2.7,t))+.45*ss(3.25,3.45,t)*(1-ss(3.9,4.2,t)); s=np.sin(2*np.pi*1.5*(t-.85)); w=keys(t,(.05,0),(.75,1),(2.5,.82),(3.1,1.12),(4.2,1.0)); back=5*D-18*D*w
    q.update(shift=(-.022*w+.004*wob(t,.33),-.035*w),pitch=.25*back,proll=-1.5*D*w+.8*D*wob(t,.33),pyaw=2*D*sh*s,chest=(.8*back,(8-10*w)*D+2.0*D*sh*s,3*D*w),
        head=(14*D+9*D*w+9.5*D*sh*s,14*D+4*D*w-.35*back+1.2*D*wob(t,.7),-2*D-7*D*w+keys(t,(2.7,0),(3.3,5*D),(4.2,2*D))),
        aL=marm(t,(.05,MD(1)),(.8,MD(1,up=(.10,-1,.25),fore=(-.55,-.10,.80),hand=(-.8,.0,.45),shrug=.016)),(4.2,MD(1,up=(.08,-1,.28),fore=(-.58,-.05,.78),hand=(-.8,.05,.42),shrug=.020))),aR=marm(t,(.12,MD(-1)),(.9,MD(-1,up=(-.10,-1,.25),fore=(.40,.50,.80),hand=(.55,.50,.5),shrug=.016)),(4.2,MD(-1,up=(-.08,-1,.28),fore=(.43,.56,.78),hand=(.55,.55,.48),shrug=.020))),
        look=np.array([1.0,.35,.25]) if t<2.85 or t>3.35 else np.array([.25,.62,.55]),elim=13*D,shut=blinks(t,.10,2.80),lid=keys(t,(.2,-60*D),(.7,-36*D),(4,-34*D))); return q
def cam3(t): u=ss(-.5,4.5,t); return dict(eye=(.02,.96,2.02-.10*u),aim=(-.375,.93,-.28),focus=(-.42,.93,-.10),focal=.88,stop=16)
# ================================================================ crouch shared by S4 and S5
FEET=((.006,.055,4*D),(-.004,-.060,-10*D))
WR=dict(up=(.72,-.32,.36),fore=(1,.20,.06),hand=(1,.14,-.02))
def reach(a,w,b=0):
    a['world']=w; a['stretch']=1+.62*w
    for k,v_ in WR.items(): a[k+'W']=np.array(v_)+[0,b,0]
    return a
OUTR=dict(up=(-.12,-.42,.9),fore=(.10,.10,1),hand=(.16,.16,1),tw=-165*D,curl=CUP,spread=5*D); KNEE=dict(up=(.55,-.8,.45),fore=(-.10,-.65,.8),hand=(-.10,-.75,.7),curl=[(38*D,42*D)]*4)
def crouch(t,c,**k):
    """c 0 standing .. 1 down"""
    br=wob(t,.5); return dict(dict(at=LEO,yaw=50*D,drop=.010+.085*c+.0015*br,shift=(.004*wob(t,.4),-.020*c),lift=0,pitch=18*D*c,pyaw=0,feet=FEET,heel=(0,38*D*c),chest=(9*D*c+.8*D*br,0,1.2*D*wob(t,.43)),br=br,head=(0,-16*D*c,0),shut=0),**k)
# ================================================================ S4 "It's a dinosaur puppy! Chicken. I think he likes me!"
ST4=[(.32,0,.10),(.62,1,.19),(1.42,0,.31),(1.72,1,.40),(2.50,0,.51),(2.78,1,.59),(3.06,0,.615)]
S0=np.array([1.375,0,.0]); YJ=-74*D; HD=np.array([np.sin(YJ),0,np.cos(YJ)])
def walk(t,steps,s0=(0,.02)):
    s=list(s0); y=[0,0]; pi=[0,0]
    for tl,f,x in steps:
        a=tl-.20
        if t>=tl: s[f]=x
        elif t>a: u=(t-a)/.20; e=ss(0,1,u); s[f]+=(x-s[f])*e; y[f]=.055*np.sin(np.pi*u); pi[f]=.55*np.sin(np.pi*min(1,u*1.3))*(1-u)
    return s,y,pi
def jwalk(t,steps,base,yaw,s0=(0,.02)):
    g=np.arange(-12,13)/48.; k=np.exp(-(g/.10)**2); k/=k.sum(); sb=sum(w*np.mean(walk(t+d,steps,s0)[0]) for w,d in zip(k,g)); s,y,pi=walk(t,steps,s0)
    hs=sb; land=[x for tl,_,x in steps if tl<=t+.03]; h0=sum(w*np.mean(walk(t+d+.05,steps,s0)[0]) for w,d in zip(k[8:17]/k[8:17].sum(),g[8:17]*.6)); HD=np.array([np.sin(yaw),0,np.cos(yaw)])
    mv=1-ss(steps[-1][0],steps[-1][0]+.3,t); return dict(at=base+HD*sb,feet=((-.112,y[0],s[0]-sb,-.22,pi[0]),(.112,y[1],s[1]-sb,.22,pi[1])),bob=.022*(y[0]+y[1])/.055*mv,roll=.10*(y[0]-y[1])/.055,headz=(h0-sb)/JS)
def jet4(t):
    w=jwalk(t,ST4,S0,YJ); sn=ss(3.25,3.5,t); hz=np.sin(2*np.pi*3.1*(t-3.3)); burst=sn*(.35+.65*(np.sin(2*np.pi*.75*(t-3.3)+.4)>-.25)); near=keys(t,(2.7,0),(3.35,1),(3.75,1),(4.05,.35),(4.9,.45),(5.4,.95),(6.1,1))
    roll=snap(t,(0,.05),(.95,.34),(1.22,-.05),(2.02,-.32),(2.32,.04),(3.95,.20),(4.55,-.22),(5.2,.06),(5.75,.22)); yaw=snap(t,(0,-.05),(.95,.18),(1.22,.0),(2.02,.26),(2.32,0),(4.55,.16),(5.0,-.02)); dn=keys(t,(2.7,0),(3.35,.22),(3.75,.22),(4.05,.02),(4.9,.04),(5.4,.20),(6.1,.18))
    return dict(at=w['at'],yaw=YJ,lift=.165+w['bob']-.02*near,sq=1+.010*wob(t,.9),pitch=.24+.12*near,roll=w['roll'],neck=(yaw,-.04+dn+.055*hz*burst,roll),poke=(0,-.22*near+.012*hz*burst,.05+w['headz']+.10*near+.020*hz*burst),feet=w['feet'],look=(-.06,.05+.10*near),shut=blinks(t,.88,1.96,3.9,4.98),
        arm=(.35+.10*wob(t,1.3),-.42),tail=(.22*np.sin(2*np.pi*(1.0*t+.9*max(0,t-3.4)**1.05)),.10*wob(t,2)),ears=(keys(t,(0,-.55),(.95,-.1),(1.4,-.5),(2.0,0),(2.6,-.45),(3.4,-.6),(4.55,.1),(5.1,-.35),(6,-.2)),keys(t,(0,-.35),(.95,.3),(1.4,-.1),(2.0,.35),(2.6,-.05),(3.4,-.25),(4.55,.5),(5.1,.1),(6,.35))),sway=.08*wob(t,1.2),drool=(.05,.13))
def leo4(t):
    c=keys(t,(-.6,.35),(.65,1),(3.2,1),(4.4,.93),(5.2,1),(6.1,.94)); gl=ss(3.60,3.90,t)*(1-ss(5.25,5.6,t)); g1=ss(.15,.45,t)*0; gig=np.sin(2*np.pi*3.3*t)*(ss(3.5,3.7,t)*(1-ss(4.3,4.6,t))+.7*ss(5.3,5.6,t)); q=crouch(t,c); jh=S0+HD*.58+[0,.42,0]
    aR=arm(t,(-.3,dict(OUTR,up=(-.3,-1,.3),fore=(-.1,-.6,.9),hand=(0,-.5,1),tw=-40*D)),(.75,OUTR),(2.2,dict(OUTR,fore=(.10,.05,1))),(3.3,dict(OUTR,fore=(.10,.12,1))),(4.8,dict(OUTR,fore=(.10,.03,1))),(6.1,dict(OUTR,fore=(.10,.10,1))))
    reach(aR,ss(-.4,.7,t),.05*wob(t,.45)+.03*gig)
    q.update(aR=aR,aL=arm(t,(-.4,dict(KNEE,up=(.6,-1,.2))),(.7,KNEE),(6,KNEE)),chest=(9*D*c+1.0*D*wob(t,.5)+keys(t,(1,0),(2.6,3*D),(3.5,1*D),(3.9,-3*D),(5.5,1*D)),-12*D*gl-4*D,1.5*D*wob(t,.43)+1.0*D*gig),head=(-10*D-52*D*gl+3*D*wob(t,.35),-16*D*c+keys(t,(0,2*D),(.6,3*D),(.85,-5*D),(1.9,1*D),(2.45,2*D),(2.65,-5*D),(3.1,3*D),(3.6,4*D),(3.95,-5*D),(5.2,-4*D),(5.65,4*D),(6.2,2*D))+1.6*D*gig,keys(t,(0,-3*D),(.9,6*D),(2.0,2*D),(2.45,1*D),(2.75,-8*D),(3.2,-3*D),(3.55,3*D),(3.95,-8*D),(5.2,-5*D),(5.7,7*D),(6.2,2*D))),look=jh if not 3.55<t<5.3 else MIA+[0,1.0,.4],elim=12*D,shut=blinks(t,.40,2.25,3.62,5.32)); return q
def cam4(t): u=ss(-.5,6.5,t); return dict(eye=(.46-.03*u,.25,2.50-.16*u),aim=(.44-.02*u,.455,0),focus=(.35,.5,.12),focal=.60,stop=16)
# ================================================================ S5 "His name is... his name is... JETPLANE!"  "Jetplane?"
UPA=3.62
def leo5(t):
    up=ss(UPA,UPA+.26,t); dip=ss(3.25,3.5,t)*(1-ss(UPA,UPA+.2,t)); c=keys(t,(0,1),(1.55,.95),(2.3,.62),(3.2,.60),(3.52,.86),(UPA+.24,-.02),(7.6,.0)); q=crouch(t,c); b=np.abs(np.sin(np.pi*2.2*(t-UPA-.2)))**1.3*ss(UPA+.2,UPA+.4,t); hop=b*(.030*(1-ss(4.7,5.3,t))+.009); gig=np.sin(2*np.pi*3.4*t)*ss(.45,.6,t)*(1-ss(1.35,1.6,t)); lk=ss(5.35,5.75,t)
    U=lambda sg,o=0:dict(up=(sg*.90,.95+o,.12),fore=(sg*.34,1,.14),hand=(sg*.22,1,.08),curl=OPEN,spread=9*D,tw=0); T=dict(up=(-.35,-.55,.75),fore=(.35,.75,.75),hand=(.25,.9,.45),curl=POINT); LO=lambda sg:dict(up=(sg*.95,-.05,.30),fore=(sg*.55,.9,.35),hand=(sg*.45,.9,.25),curl=OPEN,spread=8*D,tw=0); DP=lambda sg:dict(up=(sg*.6,-.8,.35),fore=(sg*.10,.25,1),hand=(0,.4,1),curl=[(70*D,75*D)]*4)
    aR=arm(t,(0,OUTR),(1.45,OUTR),(1.95,T),(2.5,dict(T,fore=(.30,.65,.85))),(2.9,T),(3.5,DP(-1)),(UPA+.24,U(-1)),(4.7,U(-1,.08)),(5.55,LO(-1)),(6.4,LO(-1)),(7.6,dict(LO(-1),up=(-.95,.08,.3)))); aL=arm(t,(0,KNEE),(3.0,KNEE),(3.5,DP(1)),(UPA+.26,U(1)),(4.7,U(1,.08)),(5.65,LO(1)),(6.5,LO(1)),(7.6,dict(LO(1),up=(.95,.08,.3))))
    reach(aR,1-ss(1.45,1.9,t),.05*wob(t,.45)+.04*gig)
    for a_ in (aR,aL): a_['stretch']=a_.get('stretch',1)+.42*up*(1-.4*ss(5.1,5.7,t)); a_['up']=a_['up']+np.array([0,.10*(b-.4)*up,0])
    fr=keys(t,(1.4,0),(2.2,1),(7.5,1)); jh=np.array([.80,.45,.08]); mh=MIA+[0,1.0,0]
    q.update(yaw=50*D-24*D*ss(1.7,2.4,t),lift=hop,flift=(max(0,hop-.012),max(0,hop-.012)),aR=aR,aL=aL,chest=(q['chest'][0]-7*D*up+4*D*dip,-6*D*(1-up)-10*D*lk,1.2*D*wob(t,.43)+3*D*np.sin(np.pi*2.2*(t-UPA))*up*(1-.5*lk)),
        head=(keys(t,(0,-8*D),(1.5,-14*D),(2.05,-20*D),(2.65,-2*D),(3.1,-8*D),(3.5,0),(3.9,-14*D),(5.2,-10*D),(5.75,-46*D),(7.6,-42*D)),q['head'][1]+keys(t,(0,5*D),(1.5,0),(2.05,-9*D),(2.6,-4*D),(3.0,-8*D),(3.5,10*D),(3.86,-8*D),(5.2,-5*D),(5.75,-11*D),(7.6,-9*D))+1.8*D*gig+2*D*(b-.4)*up,keys(t,(0,7*D),(1.0,-4*D),(2.05,9*D),(2.65,-7*D),(3.1,6*D),(3.6,0),(4.2,5*D),(4.8,-4*D),(5.7,-8*D),(6.5,-3*D),(7.6,-7*D))),
        look=jh if t<1.62 or 2.35<t<2.9 else (np.array([.1,1.5,2.0]) if t<3.5 else (A.CAMT if t<5.3 else mh)),elim=11*D,shut=blinks(t,.62,1.60,2.36,3.50,5.30,6.55)); return q
ST5=[(1.75,0,-.045),(1.98,1,-.045),(4.02,0,-.10),(4.2,1,-.10)]
def jet5(t):
    base=S0+HD*.605; w=jwalk(t,ST5,base,YJ+4*D,(0.01,-.01)); lp=[.42,.80,1.18]; lick=sum(ss(a-.14,a,t)*(1-ss(a+.10,a+.26,t)) for a in lp); near=1-ss(1.4,1.8,t); j=ss(3.72,3.86,t)*(1-ss(4.35,4.8,t)); hh=np.clip((t-4.75)/.30,0,1); h2=np.clip((t-5.45)/.30,0,1); air=4*hh*(1-hh)+.8*4*h2*(1-h2); cr=max(ss(4.6,4.74,t)*(1-ss(4.75,4.85,t)),ss(5.05,5.10,t)*(1-ss(5.15,5.4,t)),ss(5.76,5.80,t)*(1-ss(5.85,6.05,t)))
    roll=snap(t,(0,.06),(1.5,-.08),(2.15,.30),(2.75,-.28),(3.3,.10),(3.85,-.05),(4.55,.22),(5.15,-.20),(5.95,.24),(6.5,-.26),(6.85,.10),(7.2,-.18)); yaw=snap(t,(0,-.02),(2.15,.12),(2.75,.30),(3.3,.10),(3.85,.05),(4.55,.35),(5.95,.22),(6.5,.45)); q=dict(w); f=.4*air
    lk=near*lick; feet=[(x,y+.02*air,z,a_,p+f) for x,y,z,a_,p in w['feet']]
    return dict(at=w['at']+np.array([0,.085*air,0]),yaw=YJ+4*D,lift=.145+.02*(1-near)+w['bob']-.10*cr+.03*j,sq=1+.012*wob(t,1.0)-.08*cr+.05*air+.03*j,pitch=.36*near+.22*(1-near)-.16*j,roll=w['roll']+.03*wob(t,1.6),neck=(yaw,.24*near-.04*(1-near)-.18*lk+.12*near*(1-lick)-.12*j-.10*ss(3.6,4,t)+.03*wob(t,1.3),roll),poke=(0,-.30*near+.045*lk,.05+w['headz']+.13*near+.03*lk-.10*j),feet=feet,look=(-.04,.10*near-.08*(1-near)),shut=min(1,blinks(t,1.52,2.7,3.74,5.1,6.45)+.55*lk),
        arm=(.35+.10*wob(t,1.4)-.5*air-.4*j,-.42),tail=(.30*np.sin(2*np.pi*1.9*t),.12*wob(t,2.4)+.25*air),ears=(keys(t,(0,-.35),(1.5,-.5),(2.15,0),(2.75,-.4),(3.6,-.3),(3.88,.65),(4.6,.1),(5.1,.3),(6,-.1),(7.5,.2)),keys(t,(0,.0),(1.5,-.2),(2.15,.4),(2.75,0),(3.6,.05),(3.88,.9),(4.6,.4),(5.1,.6),(6,.2),(7.5,.5))),sway=.09*wob(t,1.2),drool=(.05,.12),tongue=(max(0,lk),-1.0+1.5*near*sum(ss(a-.04,a+.16,t)*(1-ss(a+.16,a+.26,t)) for a in lp),.1*wob(t,2)))
def mia5(t):
    q=A.mstand(t,22*D); q['at']=MIA+[-.06,0,0]; lean=keys(t,(0,6*D),(1.5,7*D),(3.4,5*D),(3.95,-5*D),(5.0,1*D),(5.8,8*D),(7.6,7*D)); ln=ss(5.0,5.7,t)
    q.update(shift=(.009*wob(t,.33)+.012*ln,0),pitch=.3*lean,proll=1.2*D*wob(t,.33),chest=(.7*lean,4*D,keys(t,(0,-3*D),(2,1*D),(3.9,-3*D),(5.7,4*D),(7.6,-2*D))),head=(keys(t,(0,16*D),(1.8,14*D),(2.2,6*D),(3.6,6*D),(4.0,2*D),(4.9,4*D),(5.4,18*D),(6.3,16*D),(6.7,4*D),(7.6,5*D))+1.5*D*wob(t,.5),keys(t,(0,9*D),(3.6,8*D),(3.95,2*D),(5.4,9*D),(7.6,9*D))-.4*lean+1.2*D*wob(t,.7),keys(t,(0,-4*D),(1.4,4*D),(2.8,-4*D),(3.9,2*D),(5.1,-2*D),(5.7,9*D),(6.6,5*D),(7.7,-5*D))),
        aL=marm(t,(0,MD(1)),(3.7,MD(1)),(4.0,MD(1,fore=(.15,-.9,.55))),(5.3,MD(1)),(7.5,MD(1,fore=(.12,-1,.42)))),aR=marm(t,(0,MD(-1)),(3.7,MD(-1)),(4.0,MD(-1,fore=(-.15,-.9,.55))),(5.4,MD(-1)),(7.5,MD(-1))),look=np.array([.85,.45,.1]) if t<2.1 or 5.2<t<6.45 else LEO+[.05,.75,.1],elim=11*D,shut=blinks(t,.85,2.12,3.78,5.22,6.44),lid=keys(t,(3.7,-58*D),(3.95,-66*D),(5.2,-60*D),(5.8,-50*D))); return q
def cam5(t): u=ss(-.5,7.5,t); return dict(eye=(.24-.02*u,.68,3.42-.20*u),aim=(.20-.03*u,.665,-.05),focus=(.05,.7,.02),focal=.70,stop=16)
# S5 runs 8 s: "His name is..." 1.8-2.5 | "his name is..." 3.0-3.7 | "JETPLANE!" 4.25-5.1 | Mia "Jetplane?" 6.0-6.7 | quiet
def slow(f):
    T_=[-1,0,1.5,4.22,8.5]; return lambda t:f(float(np.interp(t,T_,[-1,0,1.5,3.62,7.9])))
jet5,leo5,mia5,cam5=[slow(f) for f in (jet5,leo5,mia5,cam5)]
JET_S=dict(s02=jet2,s04=jet4,s05=jet5); LEO_S=dict(s04=leo4,s05=leo5); MIA_S=dict(s03=mia3,s05=mia5); CAM_S=dict(s02=cam2,s03=cam3,s04=cam4,s05=cam5)
def report():
    for nm,lf,jf,ts in (('s04',leo4,jet4,(3.4,4.8,5.8)),('s05',leo5,jet5,(.42,.8,1.3))):
        for t in ts: o=leo_rig(lf(t)); j=jet_pose(jf(t)); print(nm,t,'fingertip',pt(o[31],L['fingers'][5][2]).round(3),'palm',pt(o[12],[X0-.285,.43,-.03]).round(3),'lip',pt(j[1],[0,.17,.45]).round(3),'jet top',pt(j[1],[0,.645,0]).round(3)[1],'leo chin',pt(o[2],[X0,.545,.09]).round(3))
