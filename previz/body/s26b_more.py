"""S5 in two readings: A thinks it over, B tumbles it out. Same opening pose, same ending."""
from s26_shots import *
from s26b_hit import *
import s26b_s04 as S4
from s26_jet import tongue_bones,TL
T4=143/24.
def mix(a,b,u):
    if u<=0: return a
    if u>=1: return b
    if a is None or b is None: return b if a is None else a
    if isinstance(a,dict): return {k:(mix(a[k],b[k],u) if k in a and k in b else a.get(k,b.get(k))) for k in {**a,**b}}
    if isinstance(a,(tuple,list)): return type(a)(mix(x,y,u) for x,y in zip(a,b))
    return a*(1-u)+b*u
VA=dict(end=8.0,Le=1.30,LP=[.30,.66,1.02],J=4.60,blk=[1.42,2.30,3.18,4.08],n='A')
VB=dict(end=161/24.,Le=1.45,LP=[.36,.76,1.16],J=3.10,blk=[1.58,2.26,2.80],n='B')
def licks(V,t): return sum(ss(a-.14,a,t)*(1-ss(a+.12,a+.25,t)) for a in V['LP'])
LOOKJ=np.array([.62,.56,.05]); SMILE=(0,0,0,0)
def leo5(V,t):
    J=V['J']; u=t-J; A_=V['n']=='A'; K=lambda *pre:(lambda *post:keys(t,*pre,*[(J+a,x) for a,x in post])); VK=lambda *pre:(lambda *post:vkeys(t,*pre,*[(J+a,x) for a,x in post]))
    up=ss(0,.22,u); j=np.clip((u-.04)/.36,0,1); b=np.abs(np.sin(np.pi*2.2*(u-.40)))**1.3*ss(.40,.46,u); hop=.040*4*j*(1-j)+b*(.024*(1-ss(1.0,1.6,u))+.008); lk=ss(1.75,2.10,u)
    bn=0 if A_ else np.sin(2*np.pi*3.0*(t-1.65))*ss(1.6,1.75,t)*(1-ss(2.75,2.9,t))
    if A_:
        c=K((1.3,.45),(1.8,.22),(2.4,.26),(3.2,.24),(4.05,.22),(4.28,.0),(4.44,.02))((-.01,.62),(.22,-.02),(4,0))
        cx=K((1.4,3*D),(1.9,2*D),(2.4,-4*D),(3.1,-4*D),(3.8,3*D),(4.05,3*D),(4.28,-5*D),(4.44,-5*D))((-.01,8*D),(.22,-8*D),(1.4,-4*D),(3.5,-4*D)); cz=K((1.5,0),(2.0,-2*D),(2.6,4*D),(3.15,-3*D),(3.8,2*D),(4.28,0))((.3,1*D),(2.1,3*D),(3.5,0))
        hy=K((1.4,2*D),(2.05,3*D),(2.45,-20*D),(2.85,-28*D),(3.2,-22*D),(3.85,0),(4.1,4*D),(4.3,-2*D))((0,-2*D),(.3,-14*D),(1.55,-8*D),(2.05,-42*D),(3.0,-40*D),(3.5,-34*D))
        hx=K((1.4,1*D),(1.75,4*D),(2.05,1*D),(2.5,-12*D),(3.1,-13*D),(3.8,2*D),(4.1,3*D),(4.3,-6*D))((-.01,7*D),(.26,-9*D),(1.5,-5*D),(2.1,-12*D),(3.5,-9*D)); hz=K((1.4,6*D),(1.8,3*D),(2.1,3*D),(2.55,13*D),(3.05,9*D),(3.5,-5*D),(4.05,-7*D),(4.3,0))((.5,4*D),(1.1,-4*D),(2.1,-8*D),(2.8,-3*D),(3.5,-8*D))
        look=vkeys(t,(2.0,LOOKJ),(2.40,np.array([.75,1.35,1.6])),(2.75,np.array([.10,1.45,1.8])),(3.25,np.array([.05,1.35,1.8])),(3.75,LOOKJ))
        face=VK((1.4,(0,0,0,0)),(2.1,(0,0,0,.001)),(2.5,(.003,.011,.014,.004)),(3.15,(.003,.011,.014,.005)),(3.4,(.004,.008,.006,.003)),(4.05,(.005,.010,.010,.001)),(4.28,(.004,.013,.002,.009)))((-.02,(.004,.012,.004,.009)),(.15,(-.001,0,-.007,.008)),(1.0,(0,0,0,.003)),(3.5,(0,0,0,.002)))
        lid=K((2.0,-58*D),(2.5,-60*D),(4.08,-54*D),(4.24,-78*D))((.9,-76*D),(1.3,-60*D),(3.5,-60*D)); wide=4.12
    else:
        c=K((1.45,.45),(1.75,.25),(2.25,.05),(2.40,.30),(2.8,.02),(2.9,-.02))((-.01,.62),(.22,-.02),(4,0))+.10*bn
        cx=K((1.4,3*D),(1.8,3*D),(2.2,4*D),(2.32,-5*D),(2.45,3*D),(2.8,-2*D),(2.92,-6*D))((-.01,8*D),(.22,-8*D),(1.4,-4*D),(3.5,-4*D)); cz=K((1.6,0),(2.0,3*D),(2.5,-3*D),(2.85,0))((.3,1*D),(2.1,3*D),(3.5,0))
        hy=K((1.4,2*D),(2.15,3*D),(2.32,-12*D),(2.55,-2*D),(2.8,2*D),(2.95,-3*D))((0,-2*D),(.3,-14*D),(1.55,-8*D),(2.05,-42*D),(3.0,-40*D),(3.5,-34*D))
        hx=K((1.4,1*D),(2.15,2*D),(2.32,-8*D),(2.5,2*D),(2.8,-3*D),(2.93,-7*D))((-.01,7*D),(.26,-9*D),(1.5,-5*D),(2.1,-12*D),(3.5,-9*D))+2.5*D*bn; hz=K((1.4,6*D),(1.9,-6*D),(2.3,3*D),(2.6,6*D),(2.9,0))((.5,4*D),(1.1,-4*D),(2.1,-8*D),(2.8,-3*D),(3.5,-8*D))
        look=vkeys(t,(2.18,LOOKJ),(2.30,np.array([.45,1.2,1.7])),(2.42,LOOKJ)); face=VK((1.4,(0,0,0,0)),(2.2,(0,0,0,.002)),(2.3,(.004,.010,.002,.005)),(2.45,(0,0,0,.003)),(2.8,(0,0,0,.004)),(2.9,(.004,.013,.002,.009)))((-.02,(.004,.012,.004,.009)),(.15,(-.001,0,-.007,.008)),(1.0,(0,0,0,.003)),(3.5,(0,0,0,.002)))
        lid=K((2.0,-60*D),(2.80,-60*D),(2.92,-78*D))((.9,-76*D),(1.3,-60*D),(3.5,-60*D)); wide=2.84
    if u>-.02: look=A.CAMT if u<1.78 else MIA+[-.05,1.0,.05]
    q=crouch(t,c); q['br']=0
    U=lambda sg,o=0:dict(up=(sg*1.0,.80+o,.22),fore=(sg*.50,1,.12),hand=(sg*.36,1,.06),curl=OPEN,spread=9*D,tw=0); DP=lambda sg:dict(up=(sg*.55,-.8,.45),fore=(sg*.05,.25,1),hand=(0,.4,1),curl=[(70*D,75*D)]*4); SHOW=dict(up=(.95,-.30,.35),fore=(1,.30,.25),hand=(1,.25,.10),curl=OPEN,spread=7*D,tw=-60*D); CH=dict(up=(-.55,-.85,.40),fore=(.35,.25,.95),hand=(.55,.35,.8),curl=[(50*D,55*D)]*4)
    REL=lambda sg:dict(up=(sg*.50,-1,.22),fore=(sg*.12,-.62,.75),hand=(0,-.55,.85),curl=[(24*D,30*D)]*4); FID=lambda sg:dict(up=(sg*.50,-1,.35),fore=(-sg*.55,-.10,.85),hand=(-sg*.70,-.12,.6),curl=[(40*D,48*D)]*4); FST=lambda sg:dict(up=(sg*.62,-.9,.30),fore=(sg*.05,.20,1),hand=(0,.30,1),curl=[(72*D,78*D)]*4)
    if A_: pre=lambda sg:[(1.35,REL(sg) if sg<0 else KNEE),(1.95,REL(sg)),(2.6,FID(sg)),(3.3,FID(sg)),(4.05,REL(sg)),(4.32,FST(sg))]
    else: pre=lambda sg:[(1.45,FST(sg) if sg<0 else KNEE),(1.80,FST(sg)),(2.2,REL(sg)),(2.42,FST(sg)),(2.92,FST(sg))]
    post=lambda sg:[(J-.01,DP(sg)),(J+.22,U(sg)),(J+1.05,U(sg,.08)),(J+1.75,CH if sg<0 else SHOW),(J+2.8,CH if sg<0 else SHOW),(J+3.6,dict(CH,fore=(.30,.40,.95)) if sg<0 else dict(SHOW,up=(.95,-.18,.35)))]
    aR=arm(t,*pre(-1),*post(-1)); aL=arm(t,*pre(1),*post(1))
    for a_ in (aR,aL): a_['up']=a_['up']+np.array([0,.10*(b-.4)*up+.10*bn,0]); a_['fore']=a_['fore']+np.array([0,.16*bn,0])
    q.update(at=LEO+np.array([.04,0,0])*ss(0,1,j),yaw=50*D-24*D*ss(V['Le'],V['Le']+.7,t),lift=hop,flift=(max(0,hop-.010),max(0,hop-.010)),aR=aR,aL=aL,shift=(.006*wob(t,.4)+(.010*np.sin(2*np.pi*.62*(t-2.2))*ss(2.2,2.5,t)*(1-ss(3.4,3.7,t)) if A_ else 0),-.02*max(c,0)),chest=(9*D*max(c,0)+cx+.8*D*wob(t,.5),-10*D*lk,cz+3*D*np.sin(np.pi*2.2*u)*up*(1-.6*ss(1.5,2.2,u))),
        head=(18*D*(1-ss(0,.3,u))+hy,-10*D*max(c,0)+hx+1.0*D*wob(t,.6)+2*D*(b-.4)*up,hz),look=look,elim=12*D,face=tuple(face)+((.004*ss(2.3,2.6,t)*(1-ss(3.3,3.6,t))) if A_ else 0,),lid=lid,shut=blinks(t,*V['blk'],J+1.72,J+2.95))
    if t<V['Le']+.6:
        p=S4.leo4b(T4+t); p['face']=(0,0,0,.002,0); p['shut']=0; g=np.sin(2*np.pi*3.4*t)*ss(.35,.5,t)*(1-ss(V['Le']-.2,V['Le'],t)); h=p['head']; p['head']=(h[0],h[1]+1.5*D*g,h[2]); p['look']=LOOKJ*.6+np.array([.32,.42,.2])*.4; w=ss(V['Le']-.02,V['Le']+.50,t); q=mix(p,q,w); q['aR']['ik']=dict(p['aR']['ik'],k=1-w); q['shut']=blinks(t,*V['blk'])
    return q
def palm(q): o=leo_rig(q); return pt(o[12],[X0-.282,.421,-.034]),pt(o[31],L['fingers'][5][2])
BASE=S4.S0b+HD*.6375
def jet5(V,t):
    J=V['J']; Le=V['Le']; u=t-J; A_=V['n']=='A'; ST=[(Le+.45,0,-.11),(Le+.68,1,-.11),(J+.40,0,-.20),(J+.58,1,-.20)]; w=jwalk(t,ST,BASE,YJ,(.0125,-.0125)); hops=[(J+1.05,1.),(J+2.45,.8)]; air=sum(k*4*x*(1-x) for a,k in hops for x in [np.clip((t-a)/.28,0,1)]); cr=max(max(ss(a-.14,a-.02,t)*(1-ss(a,a+.08,t)),ss(a+.28,a+.33,t)*(1-ss(a+.38,a+.60,t))) for a,_ in hops); r=ss(.06,.20,u)*(1-ss(.60,1.0,u))
    tl=[(0,.05),(Le+.2,-.05)]+([(2.15,.26),(2.95,-.28),(3.75,.18),(4.32,-.04)] if A_ else [(1.95,.26),(2.45,-.24),(2.95,.05)])+[(J+.22,-.06),(J+.80,.22),(J+1.45,-.18),(J+1.85,.24),(J+2.35,-.24),(J+2.90,.14),(J+3.25,-.20)]; roll=snap(t,*tl)
    yw=[(0,-.02),(Le+.25,.05)]+([(2.15,.15),(2.95,.26),(3.75,.06)] if A_ else [(1.95,.14),(2.45,.24),(2.95,.05)])+[(J+.22,.05),(J+.80,.30),(J+1.85,.20),(J+2.35,.42),(J+3.25,.28)]; yaw=snap(t,*yw)
    o=dict(at=w['at']+np.array([0,.080*air,0]),yaw=YJ,lift=.165+w['bob']-.09*cr+.03*r,sq=1+.012*wob(t,1.0)-.07*cr+.05*air+.03*r,pitch=.23-.15*r,roll=w['roll']+.03*wob(t,1.6),neck=(yaw,-.05-.12*r-.05*ss(-.4,0,u)+.03*wob(t,1.3),roll),poke=(0,0,.05+w['headz']-.08*r),feet=[(x,y+.02*air,z,a_,p_+.4*air) for x,y,z,a_,p_ in w['feet']],look=(-.04,-.06),shut=min(1,blinks(t,Le+.12,(2.9 if A_ else 2.38),J+.06,J+1.42,J+2.88)),arm=(.35+.10*wob(t,1.4)-.5*air-.4*r,-.42),
        tail=(-.68+.26*np.sin(2*np.pi*1.8*t),.12*wob(t,2.4)+.25*air),ears=(keys(t,(Le,-.2),(Le+.5,.05),(J-.1,-.3),(J+.18,.65),(J+1.0,.1),(J+1.4,.35),(J+2.4,0),(J+2.8,.4),(J+3.5,.1)),keys(t,(Le,.55),(Le+.5,.45),(J-.1,.30),(J+.18,.95),(J+1.0,.45),(J+1.4,.65),(J+2.4,.3),(J+2.8,.7),(J+3.5,.4))),sway=0,drool=(.05,.12),tongue=(0,-1.0,0))
    if t>=Le+.55: return o
    q=S4.jet4b(T4+t); q['shut']=blinks(t,Le+.12); q['tail']=mix(q['tail'],o['tail'],ss(0,.6,t)); q['tongue']=(0,-1.0,0); LP_=V['LP']; l=licks(V,t); near=sum(ss(a-.14,a-.02,t)*(1-ss(a+.14,a+.25,t)) for a in LP_); st=sum(ss(a-.02,a+.15,t)*(1-ss(a+.16,a+.25,t)) for a in LP_)
    if near>0:
        # dip the head only: tongue to the heel of the hand, then a stroke out to the fingertips
        y,n,r_=q['neck']; q['neck']=(y,n+.13*near-.08*st,r_*(1-.5*near)); q['tongue']=(l,-.55*(1-st)-.20*st,0); q['shut']=max(q['shut'],.30*l)
        c,tip=palm(leo5(V,t)); tgt=c*(1-st)+(c*.4+tip*.6)*st+[0,.009+.02*max(0,st-.6),0]; H=jet_pose(q)[1]; now=pt(H@tongue_bones(1,q['tongue'][1],0)[-1],[0,-.02,TL*.84]); M=(R('y',YJ)[:3,:3])*JS; dp=np.linalg.inv(M)@(tgt-now); q['poke']=tuple(np.array(q['poke'])+near*dp)
    return mix(q,o,ss(Le-.02,Le+.50,t))
def mia5(V,t):
    J=V['J']; u=t-J; q=A.mstand(t,22*D); rc=ss(0,.24,u)*(1-.55*ss(1.2,1.7,u)); K=lambda *pre:(lambda *post:keys(t,*pre,*[(J+a,x) for a,x in post])); q['at']=MIA+[-.095,0,-.02]
    lean=K((0,5*D),(J*.5,6*D),(J-.1,4*D))((.24,-7*D),(1.2,-2*D),(1.8,5*D),(2.4,4*D),(3.6,-1*D)); sh=np.sin(2*np.pi*1.3*(u-2.5))*ss(2.45,2.7,u)*(1-ss(3.2,3.5,u))
    q.update(shift=(.007*wob(t,.33)-.022*rc,-.020*rc),pitch=.3*lean,proll=1.2*D*wob(t,.33)+2*D*rc,chest=(.7*lean,4*D,K((0,-3*D),(J*.45,1*D))((.25,5*D),(1.8,-2*D),(2.8,3*D),(3.6,1*D))),
        head=(K((0,16*D),(V['Le'],15*D),(V['Le']+.5,7*D),(J-.1,7*D))((.3,3*D),(1.2,6*D),(1.6,19*D),(2.40,18*D),(2.75,5*D),(3.6,3*D))+1.5*D*wob(t,.5)+4*D*sh,K((0,10*D),(J-.1,9*D))((.3,5*D),(1.6,11*D),(2.8,12*D),(3.6,14*D))-.4*lean+1.2*D*wob(t,.7),K((0,-4*D),(J*.35,4*D),(J*.75,-4*D))((.25,7*D),(1.1,2*D),(1.7,-7*D),(2.35,-5*D),(2.9,8*D),(3.6,11*D))),
        aL=marm(t,(0,MD(1)),(J-.02,MD(1)),(J+.3,MD(1,fore=(.15,-.9,.55),shrug=.012)),(J+1.6,MD(1)),(J+3.6,MD(1,fore=(.12,-1,.42)))),aR=marm(t,(0,MD(-1)),(J-.02,MD(-1)),(J+.3,MD(-1,fore=(-.15,-.9,.55),shrug=.012)),(J+1.6,MD(-1)),(J+3.6,MD(-1))),
        look=np.array([.62,.55,.1]) if t<V['Le']+.3 or 1.38<u<2.55 else LEO+[.08,.75,.1],elim=11*D,shut=blinks(t,.75,V['Le']+.28,J+.02,J+1.36,J+2.53),lid=K((0,-46*D),(J,-46*D))((.25,-62*D),(1.2,-50*D),(1.8,-42*D),(3.6,-40*D))); return q
def cam5b(V,t): u=ss(-.5,V['end']+.5,t); return dict(eye=(.27-.02*u,.68,3.42-.18*u),aim=(.235-.02*u,.665,-.05),focus=(.08,.7,.02),focal=.70,stop=16)
def jet2b(t):
    # starts further right, crouched behind the front fern with only his head over it, sidles out, then the old hop from the clear spot
    q=jet2(t); x=keys(t,(.12,.46),(.70,0)); old=keys(t,(.02,.16),(.52,0)); q['at']=q['at']+np.array([x-old,0,0]); q['lift']=max(q['lift'],.165-.150*(1-ss(.05,.60,t))) if t<1 else q['lift']; stp=np.abs(np.sin(np.pi*2*np.clip((t-.10)/.60,0,1))); q['lift']+=.03*stp; return q
def SET(LEO_S,MIA_S,JET_S,CAM_S):
    for V,k in ((VA,'s05a'),(VB,'s05b')):
        LEO_S[k]=lambda t,V=V:leo5(V,t); MIA_S[k]=lambda t,V=V:mia5(V,t); JET_S[k]=lambda t,V=V:jet5(V,t); CAM_S[k]=lambda t,V=V:cam5b(V,t)
    JET_S['s02']=jet2b
    CAM_S['s04']=lambda t:dict(cam4(t),aim=(.44-.02*ss(-.5,6.5,t),.485,0),focal=.565)
def probe5():
    for V in (VA,VB):
        print(V['n'],'start diff leo',np.abs(np.array(leo_rig(leo5(V,0)))[:15]-np.array(leo_rig(S4.leo4b(T4)))[:15]).max().round(5),'jet',max(np.abs(x-y).max() for x,y in zip(jet_pose(jet5(V,0)),jet_pose(S4.jet4b(T4)))).round(4))
        rows=[]
        for f in range(0,int(round(V['end']*24)),2):
            t=f/24; o=leo_rig(leo5(V,t)); j=jet_pose(jet5(V,t)); v=skin(o); d=dist(j,v,('head','body','arm')); m=min(x.min() for x in d.values()); lick=np.nan
            if licks(V,t)>.9: c,ti=palm(leo5(V,t)); H=j[1]; tt=pt(H@tongue_bones(*jet5(V,t)['tongue'])[-1],[0,-.02,TL*.84]); lick=np.linalg.norm(tt-c)
            rows.append((t,arm_ratio(o,-1),arm_ratio(o,1),m*1000,lick*1000))
        r=np.array(rows); print('arm ratio',r[:,1:3].min().round(4),r[:,1:3].max().round(4),'min gap leo-jet mm',r[:,3].min().round(),'at',r[r[:,3].argmin(),0].round(2),'under 15mm at',r[r[:,3]<15,0].round(2),'tongue-palm mm',r[~np.isnan(r[:,4])][:,[0,4]].round(1).tolist())
