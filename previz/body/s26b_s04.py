"""S4b: true arm length. The whole boy leans in; the creature comes to him."""
from s26_shots import *
from s26b_hit import *
def un(a): a=np.asarray(a,float); return a/np.linalg.norm(a)
P=dict(sh=64*D,cp=5*D,hb=17*D,hr=14*D,c=.55,reach=(.157,-.055,.02),poke=(0,-.238,.10),nod=.12)
ST4b=[(.32,0,.12),(.62,1,.23),(1.42,0,.36),(1.72,1,.46),(2.50,0,.555),(2.78,1,.625),(3.06,0,.65)]
S0b=np.array([1.31,0,-.075])
def leo4b(t,ik=True):
    c=P['c']*keys(t,(-.6,.35),(.65,1),(3.2,1),(4.4,.95),(5.2,1),(6.1,.97)); gl=ss(3.60,3.90,t)*(1-ss(5.25,5.6,t)); gig=np.sin(2*np.pi*3.3*t)*(ss(3.5,3.7,t)*(1-ss(4.3,4.6,t))+.7*ss(5.3,5.6,t)*(1-ss(5.7,5.95,t))); q=crouch(t,c); q['br']=0; k=ss(-.3,.75,t); sh=P['sh']*k*(1-.12*gl); jh=S0b+HD*.60+[0,.42,0]
    q.update(aL=arm(t,(-.4,dict(KNEE,up=(.6,-1,.2))),(.7,KNEE),(6,KNEE)),chest=(9*D*c+P['cp']*k+1.0*D*wob(t,.5)+keys(t,(1,0),(2.6,2*D),(3.5,1*D),(3.9,-5*D),(5.3,-4*D),(5.6,1*D)),sh-4*D,1.5*D*wob(t,.43)+1.0*D*gig+3*D*gl),
        head=(-10*D-sh-40*D*gl+3*D*wob(t,.35),-16*D*c-P['hb']*k+keys(t,(0,2*D),(.6,3*D),(.85,-3*D),(1.9,1*D),(2.45,2*D),(2.65,-4*D),(3.1,1*D),(3.6,1*D),(3.95,-2*D),(5.2,-2*D),(5.65,1*D),(6.2,0))+1.6*D*gig,keys(t,(0,-3*D),(.9,5*D),(2.0,2*D),(2.45,1*D),(2.75,-6*D),(3.2,-1*D),(3.55,3*D),(3.95,7*D),(5.2,5*D),(5.7,6*D),(6.2,3*D))+P['hr']*k),look=jh if not 3.55<t<5.3 else MIA+[0,1.0,.4],elim=12*D,shut=blinks(t,.40,2.25,3.62,5.32))
    q['aR']=arm(t,(-.3,dict(OUTR,up=(-.3,-1,.3),fore=(-.1,-.6,.9),hand=(0,-.5,1),tw=-40*D)),(.75,OUTR),(6,OUTR))
    o=leo_rig(dict(q,aR=dict(q['aR'],ik=None))); s=pt(o[1],[X0-.110,.472,0]); q['aR']['ik']=dict(k=ss(-.35,.70,t),wrist=s+np.array(P['reach'])+[0,.006*wob(t,.45)+.004*gig,0],along=(1,.12,.06),pole=(-.25,-1,.25),up=(0,1,.38),max=1.0); return q
def jet4b(t):
    w=jwalk(t,ST4b,S0b,YJ); sn=ss(3.25,3.5,t); hz=np.sin(2*np.pi*3.1*(t-3.3)); burst=sn*(.35+.65*(np.sin(2*np.pi*.75*(t-3.3)+.4)>-.25))*(1-ss(5.6,5.9,t)); near=keys(t,(2.7,0),(3.35,1),(3.70,1),(3.95,.25),(5.2,.30),(5.6,1),(6.1,1))
    roll=snap(t,(0,.05),(.95,.34),(1.22,-.05),(2.02,-.32),(2.32,.04),(4.05,.16),(4.65,-.16),(5.3,.05)); yaw=snap(t,(0,-.05),(.95,.18),(1.22,.0),(2.02,.26),(2.32,0),(4.65,.10),(5.2,-.02))
    return dict(at=w['at'],yaw=YJ,lift=.165+w['bob']-.02*near,sq=1+.010*wob(t,.9),pitch=.24+.12*near,roll=w['roll'],neck=(yaw,-.04+P.get('nod',.12)*near+.04*hz*burst,roll),poke=tuple(np.array((0,.02+.010*hz*burst,.05+w['headz']+.012*hz*burst))+near*np.array(P.get('poke',(0,-.2,.10)))),feet=w['feet'],look=(-.06,.05+.10*near),shut=blinks(t,.88,1.96,3.9,4.98),
        arm=(.35+.10*wob(t,1.3),-.42),tail=(-.70*ss(2.4,3.4,t)+.22*np.sin(2*np.pi*(1.0*t+.9*max(0,t-3.4)**1.05)),.10*wob(t,2)),ears=(keys(t,(0,-.55),(.95,-.1),(1.4,-.5),(2.0,0),(2.6,-.45),(3.4,-.5),(4.55,.1),(5.1,-.25),(6,-.2)),keys(t,(0,-.35),(.95,.4),(1.4,0),(2.0,.45),(2.6,.1),(3.4,.3),(4.55,.7),(5.1,.5),(6,.7))),sway=0,drool=(.05,.13))
def probe(ts=(0.9,2.9,3.4,3.7,4.0,4.6,5.2,5.45,5.7,5.958)):
    for t in ts:
        o=leo_rig(leo4b(t)); j=jet_pose(jet4b(t)); V=skin(o); dh=dist(j,V[HEADV]); dn=dist(j,V[HANDV]); db=dist(j,V[BODYV]); m=lambda d:(min(d,key=lambda k:d[k].min()),round(1000*min(x.min() for x in d.values())))
        print('%.2f'%t,'arm %.3f'%arm_ratio(o),'head-jet mm',m(dh),'hand',m(dn),'hand-head',round(1000*dn['head'].min()),'body',m(db),'palm',pt(o[12],[X0-.29,.421,-.034]).round(3),'tip',pt(o[31],L['fingers'][5][2]).round(3),'lip',pt(j[1],[0,.17,.45]).round(3),'chin',pt(j[1],[0,.05,.34]).round(3),'top',pt(j[1],[0,.645,0]).round(3)[1],'leoface',V[HEADV][:,0].max().round(3),'chinL',pt(o[2],[X0,.545,.09]).round(3))
