"""s26_anim.py : pose Scene 26 -> target/s26/*.bsk, track.bin"""
import sys,os; sys.argv=['x','','',os.environ['S26OUT']]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s26_rig import *
from s26_jet import *
OUT=sys.argv[3]; SHOTS.clear(); SHOTS.update(s01=(0,4),s02=(4,7),s03=(7,11),s04=(11,17),s05a=(17,25),s05b=(25,31.75)); NP=int(31.75*FPS)+2; TT=np.arange(NP)/FPS
import json
if os.path.exists(HERE+'/nudge.json'):
    for f_,d_ in json.load(open(HERE+'/nudge.json')).items(): TT[2*int(f_):2*int(f_)+2]+=d_     # poses that hang the Linux GPU driver, moved a few ms
def shot(t):
    for k,(a,b) in SHOTS.items():
        if t<b-1e-6 or k=='s05b': return k,t-a
LEO=np.array([.02,0,.08]); MIA=np.array([-.47,0,-.30])
DOWN=lambda sg:dict(up=(sg*.42,-1,.06),fore=(sg*.22,-1,.28),hand=(sg*.10,-1,.25),curl=REST)
def arm(t,*k):
    """keys of arm dicts"""
    out={n:vkeys(t,*[(a,x.get(n,x['fore'] if n=='hand' else None)) for a,x in k]) for n in ('up','fore','hand')}; out['tw']=keys(t,*[(a,x.get('tw',0)) for a,x in k]); out['spread']=keys(t,*[(a,x.get('spread',0)) for a,x in k])
    c=vkeys(t,*[(a,np.ravel(x['curl'])) for a,x in k]); out['curl']=c.reshape(4,2); return out
# ================================================================ S1 "Hey! Look, Mia! It's a puppy!"
PUP=np.array([1.75,.45,-.15])
def leo1(t):
    br=wob(t,.5); b=wob(t,2.3,-1.2); jump=max(0,b)*(.014*ss(.55,.8,t)*(1-ss(1.35,1.6,t))+.016*ss(2.3,2.6,t)*(1-.35*ss(3.4,3.9,t)))
    look=keys(t,(.06,-6*D),(.40,20*D),(1.28,18*D),(1.66,-46*D),(2.18,-42*D),(2.55,19*D),(3.3,14*D),(4.1,20*D))
    lean=keys(t,(.25,0),(.75,10*D),(1.3,9*D),(1.7,3*D),(2.2,3*D),(2.65,13*D),(3.3,9*D),(4.1,12*D))
    P=dict(up=(1,.16,.30),fore=(1,.12,.22),hand=(1,.06,.18),curl=POINT); J=dict(up=(1,.30,.20),fore=(1,.30,.12),hand=(1,.22,.10),curl=POINT); W=dict(up=(.55,-.55,.65),fore=(.7,.55,.5),hand=(.7,.5,.4),curl=REST)
    aL=arm(t,(.18,DOWN(1)),(.42,W),(.72,P),(1.30,P),(1.62,J),(1.90,P),(2.15,J),(2.48,P),(2.9,J),(3.3,P),(3.75,J),(4.1,P))
    R1=dict(up=(-.75,-.75,.25),fore=(-.10,-.15,1),hand=(.05,.10,1),curl=[(50*D,55*D)]*4); aR=arm(t,(.25,DOWN(-1)),(.65,R1),(1.35,R1),(1.75,dict(DOWN(-1),up=(-.7,-.8,.1))),(2.35,DOWN(-1)),(2.7,R1),(4.1,dict(R1,fore=(-.1,.1,1))))
    aR['fore']=aR['fore']+np.array([0,.16*b*ss(2.4,2.7,t),0]); tgt=PUP*1.0 if not 1.30<t<2.28 else MIA+[0,.95,0]
    return dict(at=LEO,yaw=24*D,drop=.010+.018*keys(t,(.25,0),(.7,1),(1.4,.5),(2.2,.4),(2.6,1.2),(4.1,.9))-0.0,shift=(.004*wob(t,.37)+keys(t,(.25,0),(.7,.022),(1.4,.018),(1.7,-.006),(2.2,-.004),(2.6,.026),(4.1,.022)),0),lift=jump,pitch=.35*lean,proll=0,pyaw=keys(t,(.2,0),(.6,6*D),(1.3,6*D),(1.7,-8*D),(2.2,-7*D),(2.6,7*D),(4.1,5*D)),
        chest=(.65*lean+.8*D*br,.22*look,1.5*D*wob(t,.41,.6)-keys(t,(.3,0),(.7,4*D),(1.4,3*D),(1.8,-3*D),(2.2,-2*D),(2.7,5*D),(4.1,4*D))),br=br,head=(.78*look,keys(t,(.1,0),(.5,-4*D),(1.3,-2*D),(1.7,-10*D),(2.2,-8*D),(2.6,0),(4.1,-2*D))-.3*lean+2.2*D*b*ss(2.4,2.7,t),keys(t,(.3,0),(.8,6*D),(1.4,2*D),(1.8,-7*D),(2.25,-4*D),(2.8,8*D),(3.5,2*D),(4.2,8*D))),
        aL=aL,aR=aR,look=tgt,shut=blinks(t,.16,1.36,2.22,3.36))
def mstand(t,yaw=20*D): return dict(at=MIA,yaw=yaw,drop=.008,feet=((.012,.02,8*D),(-.012,-.02,-8*D)),br=wob(t,.42))
MD=lambda sg,**k:dict(dict(up=(sg*.17,-1,.02),fore=(sg*.12,-1,.32),hand=(sg*.05,-1,.30),tw=0),**k)
def marm(t,*k): return {n:(vkeys(t,*[(a,x[n]) for a,x in k]) if n not in('tw','shrug') else keys(t,*[(a,x.get(n,0)) for a,x in k])) for n in ('up','fore','hand','tw','shrug')}
def mia1(t):
    look=keys(t,(0,-18*D),(.35,-14*D),(.85,14*D),(1.45,12*D),(1.8,20*D),(2.2,20*D),(2.65,30*D),(4.1,24*D)); lean=keys(t,(.4,0),(.9,2*D),(2.2,3*D),(2.9,9*D),(4.1,7*D)); q=mstand(t)
    q.update(shift=(.010*wob(t,.31)+keys(t,(2.2,0),(2.9,.030),(4.1,.024)),.0),pitch=.3*lean,proll=1.2*D*wob(t,.31),pyaw=.10*look,chest=(.7*lean,.25*look,-keys(t,(2.2,0),(2.9,5*D),(4.2,3*D))),head=(.62*look,keys(t,(.4,-2*D),(.9,5*D),(1.8,8*D),(2.8,3*D),(4.1,5*D))+1.0*D*wob(t,.6),keys(t,(.4,0),(1.0,-4*D),(2.2,-3*D),(3.0,6*D),(4.2,2*D))),
        aL=marm(t,(1.8,MD(1)),(2.6,MD(1,up=(.22,-1,.16),fore=(.0,-.62,.8),hand=(-.05,-.5,.8))),(4.1,MD(1,up=(.22,-1,.20),fore=(-.05,-.45,.8),hand=(-.05,-.3,.8)))),aR=marm(t,(0,MD(-1)),(2,MD(-1,fore=(-.12,-1,.40))),(4.1,MD(-1))),
        look=(LEO+[0,.72,0] if t<2.28 else PUP),shut=blinks(t,.42,2.30)); return q
def cam1(t): u=ss(-.5,4.5,t); return dict(eye=(.28-.03*u,.80,3.24-.14*u),aim=(.03+.02*u,.715,-.05),focus=(-.05,.75,.02),focal=.74,stop=16)
CAMT=np.array([.2,.75,3.2])
from s26_shots import *
from s26b_s04 import *
LEO_S['s04'],JET_S['s04']=leo4b,jet4b
try:
    from s26b_more import SET,probe5
    SET(LEO_S,MIA_S,JET_S,CAM_S)
except ImportError as e: print('partial',e)
LF=dict(s01=leo1,**LEO_S); MF=dict(s01=mia1,**MIA_S); CF=dict(s01=cam1,**CAM_S)
if __name__=='__main__':
    OVER.clear()
    Lz=[];Mz=[None]*NP;trk=[]; last=None
    LP=dict(at=np.array([0,-30,0]),yaw=0,drop=0,pitch=0,chest=(0,0,0),head=(0,0,0),aL=DOWN(1),aR=DOWN(-1),look=np.array([0,0,5.]),shut=0)
    for t in TT: k,u=shot(t); Lz.append(leo_rig(LF[k](u) if k in LF else LP))
    print('leo overreach mm %.1f'%max(OVER)); OVER.clear()
    for k,(a,b) in SHOTS.items():
        ii=[i for i,t in enumerate(TT) if shot(t)[0]==k]; f=MF.get(k,lambda t:dict(mia1(0),at=np.array([0,-30,0]))); 
        for i,m in zip(ii,mia_track(f,0,b-a+.1,[TT[i]-a for i in ii])): Mz[i]=m
    print('mia overreach mm %.1f'%max(OVER))
    write_bsk(OUT+'/leo.bsk',*L['body'],Lz); write_bsk(OUT+'/leo_eyes.bsk',*L['eyes'],[q[15:17] for q in Lz]); nb=len(MJ)
    write_bsk(OUT+'/mia.bsk',*M_['body'],Mz); write_bsk(OUT+'/mia_eyes.bsk',*M_['eyes'],[q[nb+1:nb+3] for q in Mz])
    jt=jet_all(TT,shot,JET_S,OUT)
    for i,t in enumerate(TT):
        k,u=shot(t); c=CF[k](u) if k in CF else cam1(u); e,a,f=[np.array(c[x],float) for x in ('eye','aim','focus')]; d=(f-e)@(a-e)/np.linalg.norm(a-e); C=np.eye(4); C[0]=[*e,d]; C[1]=[*a,c['focal']]; C[2,0]=c['stop']; Q=np.eye(4); Q[0]=[k in JET_S,k in MF,k in LF,0]
        trk.append(jt[i]+[C,Q])
    A=np.array(trk)[:,:,:3,:].astype('<f4'); assert np.isfinite(A).all(); open(OUT+'/track.bin','wb').write(struct.pack('<2I',A.shape[1],A.shape[0])+A.tobytes()); print('track',A.shape)
