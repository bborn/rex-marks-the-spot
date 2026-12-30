"""Contact tests in numpy: the creature's sculpt as distance fields, Leo as posed vertices."""
from s26_rig import *
from s26_jet import *
def ell(p,c,r): q=(p-np.array(c))/np.array(r); a=np.linalg.norm(q,axis=1); b=np.linalg.norm(q/np.array(r),axis=1); return a*(a-1)/np.maximum(b,1e-6)
def cone(p,a,b,ra,rb): a=np.array(a,float); b=np.array(b,float); ba=b-a; h=np.clip((p-a)@ba/(ba@ba),0,1); return np.linalg.norm(p-a-h[:,None]*ba,axis=1)-(ra+(rb-ra)*h)
def d_head(p):
    d=np.minimum(ell(p,(0,.345,0),(.345,.300,.315)),ell(p,(0,.235,.190),(.320,.172,.225))); d=np.minimum(d,ell(p,(0,.105,.135),(.275,.122,.225)))
    for s in (-1,1): d=np.minimum(d,np.linalg.norm(p-ell_eye(s),axis=1)-.167)
    return d-.012
def d_body(p):
    d=np.minimum(ell(p,(0,.405,.02),(.425,.405,.39)),ell(p,(0,.735,0),(.27,.26,.24)))
    for s in (-1,1): d=np.minimum(d,ell(p,(.265*s,.215,.03),(.185,.225,.235)))
    e=(-.4,.52,.17); h=(-.19,.48,.37); d=np.minimum(d,cone(p,(-.265,.705,.075),e,.098,.09)); d=np.minimum(d,cone(p,e,h,.09,.072)); return np.minimum(d,ell(p,(0,.88,.02),(.30,.10,.29)))-.015
def d_arm(p): return np.minimum(cone(p,(0,0,0),(.02,-.035,.17),.1,.088),cone(p,(.02,-.035,.17),(0,-.015,.42),.088,.06))-.012
KN=[(0,0,0),(-.13,-.035,-.20),(-.37,-.06,-.31),(-.62,.03,-.29),(-.74,.20,-.22),(-.77,.39,-.17)]; KR=[.17,.135,.108,.085,.064,.045]
def d_tail(p): return np.minimum(np.min([cone(p,KN[i],KN[i+1],KR[i],KR[i+1]) for i in range(5)],0),np.linalg.norm((p-np.array([-.85,.50,-.17]))/np.array([1.,1,1]),axis=1)-.17)-.01
def d_foot(p): return np.minimum(ell(p,(0,.07,.07),(.135,.095,.23)),cone(p,(0,.08,0),(0,.14,0),.1,.1))-.01
def d_shin(p): return cone(p,(0,0,0),(0,-.3,0),.135,.092)-.01
PARTS=dict(body=(0,d_body),head=(1,d_head),arm=(2,d_arm),tail=(3,d_tail),shinL=(10,d_shin),shinR=(11,d_shin),footL=(12,d_foot),footR=(13,d_foot))
def dist(o,pts,which=None):
    """metres, from posed creature parts to world points"""
    r={}
    for k,(i,f) in PARTS.items():
        if which and k not in which: continue
        M=o[i]; r[k]=f((np.c_[pts,np.ones(len(pts))]@np.linalg.inv(M).T)[:,:3])*JS
    return r
_p,_n,_u,_j,_w,_i=L['body']; SUB=np.arange(0,len(_p),7); P4=np.c_[_p[SUB],np.ones(len(SUB))]; J4=_j[SUB].astype(int); W4=_w[SUB]
def skin(o): O=np.array(o); return np.einsum('vk,vkij,vj->vi',W4,O[J4],P4)[:,:3]
dom=np.take_along_axis(J4,W4.argmax(1)[:,None],1)[:,0]; HEADV=(dom==2)|(dom==17)|(dom==18)|(dom>=35); HANDV=(dom==12)|(dom>=27)&(dom<35); BODYV=~HEADV&~HANDV
def arm_ratio(o,sg=-1):
    a,b,c=((3,4,5) if sg>0 else (6,7,12)); S=np.array([X0+sg*.110,.472,-.018]); E=np.array([X0+sg*.198,.453,-.018]); W_=np.array([X0+sg*.260,.434,-.018]); s=pt(o[a],S); e=pt(o[a],E); w=pt(o[c],W_); return (np.linalg.norm(e-s)+np.linalg.norm(w-e))/((np.linalg.norm(E-S)+np.linalg.norm(W_-E))*LS)
