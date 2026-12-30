"""Bake both kids' performance to skinned meshes + bone tracks. bake.py mia.glb leo.glb OUTDIR [look]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import io
from skel import *
from bsk import write_bsk
from PIL import Image
OUT=sys.argv[3] if len(sys.argv)>3 else '/tmp/previz_bake'; os.makedirs(OUT,exist_ok=True); FPS=48; DUR=float(os.environ.get('DUR','4.5')); NP=int(DUR*FPS)+2; TT=np.arange(NP)/FPS
def R(ax,a):
    c,s=np.cos(a),np.sin(a); M=np.eye(4)
    i,j={'x':(1,2),'y':(2,0),'z':(0,1)}[ax]; M[i,i]=M[j,j]=c; M[i,j]=-s; M[j,i]=s; return M
def Tr(v): M=np.eye(4); M[:3,3]=v; return M
def about(p,M): return Tr(p)@M@Tr(-np.asarray(p))
def ss(a,b,x): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
def keys(t,*k):
    if t<=k[0][0]: return k[0][1]
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<b: return x+(y-x)*ss(a,b,t)
    return k[-1][1]
def blink(t,*at): return max([ss(a,a+.07,t)*(1-ss(a+.10,a+.24,t)) for a in at]+[0])
D=np.pi/180
CAM=np.array([.10,.98,5.05])
# ------------------------------------------------------------ staging
HEAD=30*D; END=np.array([-.36,0,.40]); LEO_AT=np.array([.60,0,.06]); LEO_YAW=-26*D

class Eye:
    def __init__(s,c,r,lo,hi): s.c=np.array(c); s.r=r; s.lo=np.array(lo); s.hi=np.array(hi)
def sink_eyes(p,eyes):
    p=p.copy()
    for e in eyes:
        m=(e.lo+e.hi)/2; h=(e.hi-e.lo)/2; q=np.hypot((p[:,0]-m[0])/h[0],(p[:,1]-m[1])/h[1]); d=p-e.c; l=np.linalg.norm(d,axis=1)
        w=(1-ss(.90,1.08,q))*(l>e.r*.8)*(l<e.r*1.12)*(p[:,2]>e.c[2]); p-=d/np.maximum(l,1e-6)[:,None]*(.006*w)[:,None]
    return p
def ball(e,bone,grow,nr=40,ns=64,amax=1.9):
    P=[];U=[];I=[]
    for i in range(nr+1):
        a=amax*i/nr
        for k in range(ns):
            b=2*np.pi*k/ns; n=np.array([np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.cos(a)]); P.append(n); U.append([.5+.5*a/amax*np.cos(b),.5-.5*a/amax*np.sin(b)])
    for i in range(nr):
        for k in range(ns):
            A=i*ns+k;B=i*ns+(k+1)%ns; I+=[[A,A+ns,B],[B,A+ns,B+ns]]
    n=np.array(P); return n*(e.r+grow)+e.c,n,np.array(U),np.array(I),np.full(len(n),bone)
def lid(e,bone,grow,uv_skin,uv_lash,tilt,nr=24,ns=48):
    # dome about +Y; its rim is the lid edge. Rotation about X opens it back into the skull.
    P=[];U=[];I=[]
    for i in range(nr+3):
        a=.5*np.pi*min(i,nr)/nr; r=e.r+grow-(0,.0012,.003)[max(0,i-nr)]
        for k in range(ns):
            b=2*np.pi*k/ns; P.append(np.array([np.sin(a)*np.cos(b),np.cos(a),np.sin(a)*np.sin(b)])*r); U.append(uv_lash if i>=nr-1 else uv_skin)
    for i in range(nr+2):
        for k in range(ns):
            A=i*ns+k;B=i*ns+(k+1)%ns; I+=[[A,B,A+ns],[B,B+ns,A+ns]]
    P=np.array(P)@R('z',tilt)[:3,:3].T; n=P/np.linalg.norm(P,axis=1)[:,None]; return P+e.c,n,np.array(U),np.array(I),np.full(len(P),bone)
def join(base,parts):
    p,n,uv,j,w,idx=base; p,n,uv,j,w,idx=[p],[n],[uv],[j],[w],[idx.reshape(-1,3)]; o=len(p[0])
    for a in parts:
        k=len(a[0]); p.append(a[0]);n.append(a[1]);uv.append(a[2]);idx.append(a[3]+o);j.append(np.c_[a[4],np.zeros((k,3))]);w.append(np.tile([1,0,0,0],(k,1))); o+=k
    return [np.concatenate(x) for x in (p,n,uv,j,w,idx)]
def gaze(H,e,target,lim=22*D):
    """bone for an eye: rides head-skin matrix H, aims rest +z at a world target"""
    q=(np.linalg.inv(H)@np.r_[target,1])[:3]-e.c; y=np.clip(np.arctan2(q[0],q[2]),-lim,lim); x=np.clip(np.arctan2(-q[1],np.hypot(q[0],q[2])),-14*D,14*D)
    return H@about(e.c,R('y',y)@R('x',x))
def lidbone(H,e,shut,open_): return H@about(e.c,R('x',open_+(6*D-open_)*shut))
def eye_tex(path,iris,rim,pupil_deg,iris_deg,amax=1.9,N=1024):
    y,x=np.mgrid[0:N,0:N]; u=(x+.5)/N*2-1; v=1-(y+.5)/N*2; a=np.hypot(u,v)*amax/D; b=np.arctan2(v,u); rng=np.random.default_rng(3)
    ph=rng.uniform(0,6.28,12); fr=rng.integers(9,70,12); fib=sum(np.sin(b*f+q) for f,q in zip(fr,ph))/5
    s=lambda lo,hi: ss(lo,hi,a)[...,None]
    c=np.zeros((N,N,3))+np.array([244,238,232.])
    c=c*(1-.18*ss(40,75,a)[...,None]*np.array([.3,.9,1.]))
    r=np.clip((a-pupil_deg)/(iris_deg-pupil_deg),0,1)[...,None]
    I=np.array(iris,float)*(.80+.45*np.clip(-v*amax/D/iris_deg,-.6,1)[...,None]+.13*fib[...,None]*(1-r)+.12)
    I=I*(1-ss(.62,1,r))+np.array(rim,float)*ss(.62,1,r)
    c=np.where(a[...,None]<iris_deg+3,I*(1-s(iris_deg-.6,iris_deg+1.2))+c*s(iris_deg-.6,iris_deg+1.2),c)
    c=np.array([10,8,8.])*(1-s(pupil_deg-.7,pupil_deg+.9))+c*s(pupil_deg-.7,pupil_deg+.9)
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(path)

# ------------------------------------------------------------ Mia
def mia():
    g=Glb(sys.argv[1]); s=Skel(g); pr=g.j['meshes'][0]['primitives'][0]; A=lambda k:g.acc(pr['attributes'][k])
    p,n,uv,J,W,idx=[np.array(A(k)) for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]+[g.acc(pr['indices'])]
    W=W.astype('f8'); W/=W.sum(1,keepdims=True); im=np.asarray(Image.open(io.BytesIO(g.img(0))).convert('RGB')).astype(float); open(OUT+'/mia.png','wb').write(g.img(0))
    col=im[np.clip((uv[:,1]*2048).astype(int),0,2047),np.clip((uv[:,0]*2048).astype(int),0,2047)]
    nb=len(s.joints); jn={s.N[j]['name']:i for i,j in enumerate(s.joints)}
    # soles: find contact over one cycle
    foot=np.isin(np.take_along_axis(J,W.argmax(1)[:,None],1)[:,0],[jn[k] for k in ('LeftFoot','LeftToeBase','RightFoot','RightToeBase')])&(p[:,1]<.03)
    fi=np.where(foot)[0][::7]; side=np.where(p[fi,0]>0,0,1)
    M=480; ph=np.concatenate([p[fi],np.ones((len(fi),1))],1); dt=s.T/M; tt=np.arange(M)*dt
    toe=np.zeros((M,2,3)); low=np.zeros((M,2))
    for k in range(M):
        G=s.globals(tt[k]); m=s.mats(G); q=np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',W[fi],m[J[fi]]),ph)[:,:3]
        for f,nm in enumerate(('LeftToeBase','RightToeBase')): toe[k,f]=G[s.name[nm]][:3,3]; low[k,f]=q[side==f][:,1].min()
    ker=np.exp(-(np.arange(-40,41)/16.)**2); ker/=ker.sum(); sm=lambda a:np.convolve(np.r_[a[-40:],a,a[:40]],ker,'valid')
    vz=(np.roll(toe[:,:,2],-1,0)-np.roll(toe[:,:,2],1,0))/(2*dt)
    core=(vz<-.5)&(toe[:,:,1]<.038); SP=-np.median(vz[core]); fix=np.zeros((M,2,3))
    for f in (0,1):
        st=core[:,f]; i0=np.where(st&~np.roll(st,1))[0]; assert len(i0)==1,(f,i0); i=(i0[0]+np.arange(st.sum()))%M
        r=(np.arange(M)-i0[0])%M; r=np.where(r>M*.8,r-M,r)*dt; z=toe[:,f,2]+SP*r; x=toe[:,f,0]; w_=sm(st.astype(float)); w_=ss(.05,.95,w_)
        fix[:,f,2]=np.clip(-(z-z[i].mean()),-.05,.05)*w_; fix[:,f,0]=np.clip(-(x-x[i].mean()),-.05,.05)*w_
        fix[:,f,1]=sm(np.where(st,-low[:,f],np.maximum(0,-low[:,f])+0*r)); print(' foot',f,'stance %.2f of cycle, slip fixed cm %.1f..%.1f, raw low %.3f..%.3f'%(st.mean(),fix[:,f,2].min()*100,fix[:,f,2].max()*100,low[i,f].min(),low[i,f].max()))
    drop=float(np.median(fix[:,:,1][core])); print('mia cycle',s.T,'walk speed',SP,'body offset',drop)
    def root(t): return np.array([0,drop,SP*t])
    def rot_to(u,v):
        u=u/np.linalg.norm(u); v=v/np.linalg.norm(v); c=np.cross(u,v); K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); M_=np.eye(4); M_[:3,:3]=np.eye(3)+K+K@K/(1+u@v); return M_
    def plant(G,t):
        x=(t%s.T)/dt; i=int(x)%M; u=x-int(x); F=fix[i]*(1-u)+fix[(i+1)%M]*u
        for f,sd in enumerate(('Left','Right')):
            U,L,A,B_=[s.name[sd+q] for q in ('UpLeg','Leg','Foot','ToeBase')]; d=F[f]-[0,drop,0]; a_,b_,c_=G[U][:3,3].copy(),G[L][:3,3].copy(),G[A][:3,3].copy(); T_=c_+d
            l1=np.linalg.norm(b_-a_); l2=np.linalg.norm(c_-b_); D_=np.linalg.norm(T_-a_); mx=(l1+l2)*.9995
            if D_>mx: T_=a_+(T_-a_)*mx/D_; D_=mx
            e=(T_-a_)/D_; h_=b_-a_; h_=h_-e*(h_@e); h_/=np.linalg.norm(h_); ca=(l1*l1+D_*D_-l2*l2)/(2*l1*D_); b2=a_+e*l1*ca+h_*l1*np.sqrt(max(0,1-ca*ca))
            G[U]=about(a_,rot_to(b_-a_,b2-a_))@G[U]; R2=rot_to(c_-b_,T_-b2); G[L]=Tr(b2)@R2@Tr(-b_)@G[L]; G[A]=Tr(T_-c_)@G[A]; G[B_]=Tr(T_-c_)@G[B_]
        return G
    # hair bones: dark, hangs behind/below the tie
    dark=(col.max(1)<95)&(col.max(1)-col.min(1)<40)&(p[:,1]>.66)&((p[:,2]<.02)|((abs(p[:,0])>.095)&(p[:,1]<.90)&(p[:,2]<.09)))
    hw=dark*(1-ss(.72,1.06,p[:,1]))*(1-ss(-.02,.08,p[:,2])*.4)
    # keep neighbours together: smooth over a coarse grid
    from collections import defaultdict
    key=np.floor(p/.012).astype(int); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); cnt=np.bincount(inv); hw=(np.bincount(inv,hw)/cnt)[inv]*dark+0*hw
    o=np.argsort(-W,1); J=np.take_along_axis(J,o,1).astype(int); W=np.take_along_axis(W,o,1); W[:,3]=0; W/=W.sum(1,keepdims=True); W=W*(1-hw[:,None]); J[:,3]=nb; W[:,3]=hw
    HAIR,EL,ER,LL,LR=nb,nb+1,nb+2,nb+3,nb+4
    eL=Eye([.058,.9172,.1602],.0477,[.0403,.8972,.18],[.1002,.945,.205]); eR=Eye([-.0576,.9174,.1592],.0487,[-.0978,.8968,.18],[-.0407,.9477,.205])
    def texel(rgb,box):
        m=np.where((abs(p-np.array(box))<.02).all(1))[0]; return uv[m[np.argmin(np.abs(col[m]-rgb).sum(1))]]
    skin=texel([222,160,122],[.0,.955,.205]); lash=texel([40,26,20],[.058,.95,.195]); print('lid',skin,lash)
    p=sink_eyes(p,(eL,eR))
    body=join((p,n,uv,J,W,idx),[lid(eL,LL,.0022,skin,lash,-.10),lid(eR,LR,.0022,skin,lash,.10)])
    eyes=[ball(eL,0,.0003),ball(eR,1,.0003)]
    eb=[np.concatenate([a[0] for a in eyes]),np.concatenate([a[1] for a in eyes]),np.concatenate([a[2] for a in eyes]),np.concatenate([np.c_[a[4],np.zeros((len(a[4]),3))] for a in eyes]),np.tile([1,0,0,0],(2*len(eyes[0][0]),1)),np.concatenate([eyes[0][3],eyes[1][3]+len(eyes[0][0])])]
    end=root(DUR); W0=lambda t: Tr(END)@R('y',HEAD)@Tr(root(t)-np.array([0,0,end[2]]))
    leo_face=LEO_AT+[0,.68,0]; lens=CAM+[-.25,.15,0]
    def target(t): return leo_face*(1-ss(2.95,3.15,t))+lens*ss(2.95,3.15,t)
    def solve(t,hair=(0,0)):
        B=W0(t)
        yaw=keys(t,(0,-4*D),(.6,0),(1.1,15*D),(2.95,20*D),(3.45,-19*D),(4.5,-22*D)); nod=keys(t,(0,2*D),(1.0,2*D),(1.35,8*D),(2.95,9*D),(3.4,-3*D),(4.5,-2*D)); roll=keys(t,(.7,0),(1.4,-6*D),(2.9,-5*D),(3.6,3*D),(4.5,4*D))
        ex=lambda f:(lambda G:about(G[:3,3],R('y',f*yaw)@R('x',f*nod)@R('z',f*roll))@G)
        G=s.globals(t+.18,{s.name['neck']:ex(.35),s.name['Head']:ex(.55),s.name['Spine']:ex(.10)}); G=plant(G,t+.18); m=s.mats(G); H=B@m[jn['Head']]
        hair_b=H@about([0,1.07,-.11],R('x',hair[0])@R('z',hair[1]))
        shut=blink(t,.55,2.98,4.05); op=-58*D
        return [B@x for x in m]+[hair_b,gaze(H,eL,target(t)),gaze(H,eR,target(t)),lidbone(H,eL,shut,op),lidbone(H,eR,shut,op)],H
    # curls: a damped pendulum driven by the head
    h=1/240; pos=[]; ang=[]
    for t in np.arange(-1,DUR+.1,h):
        H=solve(max(t,0))[1]; pos.append((H@[0,.95,-.12,1])[:3]); ang.append(H[:3,:3])
    pos=np.array(pos); acc=np.gradient(np.gradient(pos,axis=0),axis=0)/h/h; k5=np.hanning(49); k5/=k5.sum(); acc=np.stack([np.convolve(acc[:,i],k5,'same') for i in range(3)],1); acc[:250]=0
    th=np.zeros(2); w=np.zeros(2); H_=[]
    for a,Rm in zip(acc,ang):
        loc=Rm.T@(a+[0,9.8,0]); f=np.array([-loc[2],loc[0]])/.30*.45; # tilt of hanging hair
        hang=np.array([np.arctan2(-loc[2],9.8),np.arctan2(loc[0],9.8)])*.32; w+=h*(-(2*np.pi*1.9)**2*(th-hang)-2*.28*(2*np.pi*1.9)*w); th=th+h*w; H_.append(np.clip(th,-11*D,11*D))
    H_=np.array(H_); print('hair deg range',H_.min(0)/D,H_.max(0)/D)
    Pz=[solve(t,H_[int(round((t+1)/h))])[0] for t in TT]
    write_bsk(OUT+'/mia.bsk',*body,Pz); write_bsk(OUT+'/mia_eyes.bsk',*eb,[[q[EL],q[ER]] for q in Pz])
    eye_tex(OUT+'/mia_eye.png',[124,70,30],[48,24,12],13.5,23)
    # residual slide while a sole point is within 4 mm of the ground
    Pz=np.array(Pz); w=np.einsum('vk,tvkij->tvij',W[fi],Pz[:,J[fi]]); Q=np.einsum('tvij,vj->tvi',w,ph)[...,:3]; d=np.linalg.norm(np.diff(Q[...,[0,2]],axis=0),axis=2)*FPS; near=(Q[1:,:,1]<.004)
    print('contact slip m/s median',np.median(d[near]),'lowest sole',Q[...,1].min(1).min(),Q[...,1].min(1).max())
    for f,nm in enumerate(('LeftToeBase','RightToeBase')):
        i=jn[nm]; o=np.linalg.inv(s.ibm[i])[:3,3]; b=np.array([(P_@np.r_[o,1])[:3] for P_ in Pz[:,i]]); st=np.array([core[int(((t+.18)%s.T)/dt)%M,f] for t in TT]); run=np.split(np.where(st)[0],np.where(np.diff(np.where(st)[0])>1)[0]+1)
        print(' ball of foot',f,'drift per planted step, mm',[round(1000*float(np.ptp(b[r_][:,[0,2]],0).max()),1) for r_ in run if len(r_)>3])

# ------------------------------------------------------------ Leo (no skeleton: weights by region)
def leo():
    S=.475; g=Glb(sys.argv[2]); pr=g.j['meshes'][0]['primitives'][0]; A=lambda k:np.array(g.acc(pr['attributes'][k]))
    p=A('POSITION')*S+[0,S,0]; n=A('NORMAL'); uv=A('TEXCOORD_0'); idx=g.acc(pr['indices']); p=p.astype('f8')
    for i,k in enumerate(('leo','leo_mr','leo_n')): open(f'{OUT}/{k}.jpg','wb').write(g.img(i))
    im=np.asarray(Image.open(io.BytesIO(g.img(0))).convert('RGB')).astype(float); col=im[np.clip((uv[:,1]*2048).astype(int),0,2047),np.clip((uv[:,0]*2048).astype(int),0,2047)]
    X0=-.022; dx=(p[:,0]-X0); d=abs(dx); y=p[:,1]
    head=ss(.503,.548,y)
    band=ss(.385,.40,y)*(1-head); arm=ss(.095,.150,d+.25*(y-.47))*band; fore=ss(.185,.225,d)*arm
    hips=ss(.09,.23,y); chest=ss(.27,.42,y)
    # chain: 0 root 1 hips 2 chest 3 head 4 armL 5 foreL 6 armR 7 foreR | 8 9 eyes 10 11 lids
    w=np.zeros((len(p),8)); w[:,0]=1-hips; w[:,1]=hips-chest*hips; rest=chest*hips; w[:,3]=rest*head; r=rest*(1-head); L=dx>0
    w[:,2]=r*(1-arm); a=r*(arm-fore); f=r*fore
    # arm region overrides the vertical chain
    k=arm; w*= (1-0*k[:,None]); w[:,4]=a*L; w[:,5]=f*L; w[:,6]=a*~L; w[:,7]=f*~L
    # relax the weight field so shoulders bend instead of shear
    from scipy.sparse import coo_matrix,diags
    _,inv=np.unique(np.round(p,6),axis=0,return_inverse=True); inv=inv.ravel(); t=inv[idx.reshape(-1,3)]; N=inv.max()+1; e=np.concatenate([t[:,:2],t[:,1:],t[:,[2,0]]]); e=np.concatenate([e,e[:,::-1]]); M=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(N,N)).tocsr(); M=diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M
    u=np.zeros((N,8)); u[inv]=w
    for _ in range(60): u=.5*u+.5*(M@u)
    w=u[inv]; o=np.argsort(-w,1)[:,:4]; W=np.take_along_axis(w,o,1); W/=W.sum(1,keepdims=True)
    eL=Eye([.0335,.7011,.1008],.0411,[.0126,.6733,.11],[.0704,.7268,.14]); eR=Eye([-.075,.7008,.1014],.0405,[-.1121,.6731,.11],[-.0561,.7266,.14])
    skin=np.array([.0647,.6974]); q=np.where((abs(p-[-.075,.745,.15])<.03).all(1))[0]; lash=uv[q[np.argmin(col[q].sum(1))]]
    p=sink_eyes(p,(eL,eR))
    body=join((p,n,uv,o,W,idx),[lid(eL,10,.0024,skin,lash,-.08),lid(eR,11,.0024,skin,lash,.08)])
    es=[ball(eL,0,.0012),ball(eR,1,.0012)]
    eb=[np.concatenate([a[0] for a in es]),np.concatenate([a[1] for a in es]),np.concatenate([a[2] for a in es]),np.concatenate([np.c_[a[4],np.zeros((len(a[4]),3))] for a in es]),np.tile([1,0,0,0],(2*len(es[0][0]),1)),np.concatenate([es[0][3],es[1][3]+len(es[0][0])])]
    root0=lambda t: END-np.array([np.sin(HEAD),0,np.cos(HEAD)])*(.72*(DUR-t)); lens=CAM+[-.25,.15,0]
    def pose(t):
        B=Tr(LEO_AT)@R('y',LEO_YAW)@Tr([-X0,0,-.02])
        wave=keys(t,(.75,0),(1.15,1),(2.55,1),(3.0,0)); hop=.012*np.sin(2*np.pi*2.2*(t-.9))*ss(.9,1.2,t)*(1-ss(2.2,2.6,t)); br=np.sin(2*np.pi*.45*t)
        sway=2.0*D*np.sin(2*np.pi*.33*t+.5)+keys(t,(.8,0),(1.3,3*D),(2.6,3*D),(3.1,-1*D),(4.5,0))
        hipsM=B@Tr([.010*np.sin(2*np.pi*.33*t+.5),hop-.006*wave,0])@about([X0,.12,0],R('z',.5*sway))
        ch=hipsM@about([X0,.30,0],R('z',.6*sway)@R('y',keys(t,(0,-10*D),(.8,-14*D),(2.8,-12*D),(3.4,4*D),(4.5,5*D)))@R('x',.8*D*br+keys(t,(2.9,0),(3.5,2*D),(4.5,3*D))))@about([X0,.42,.02],np.diag([1+.006*br,1,1+.012*br,1]))
        yaw=keys(t,(0,-13*D),(2.9,-8*D),(3.4,20*D),(4.5,22*D)); nod=keys(t,(0,0),(.9,-4*D),(2.8,-5*D),(3.4,-6*D),(4.5,-5*D))+2*D*np.sin(2*np.pi*2.2*(t-.95))*wave*(t<2.6); roll=keys(t,(.7,0),(1.2,6*D),(2.7,5*D),(3.5,-5*D),(4.5,-7*D))
        H=ch@about([X0,.525,-.005],R('y',yaw)@R('x',nod)@R('z',roll))
        down=36*D; sw=3*D*np.sin(2*np.pi*.45*t+1)
        wg=20*D*np.sin(2*np.pi*2.2*(t-1.0))*wave; aL=ch@about([X0+.118,.472,-.018],R('z',-(down+sw)*(1-wave)+52*D*wave)@R('y',-10*D*wave)); fL=aL@about([.180,.452,-.018],R('y',-18*D*(1-wave))@R('z',-8*D*(1-wave)+18*D*wave+wg))
        aR=ch@about([X0-.118,.472,-.018],R('z',down+sw))
        fR=aR@about([-.222,.452,-.018],R('z',8*D)@R('y',18*D))
        mia=root0(t)+[0,.92,0]; tg=mia*(1-ss(2.78,2.95,t))+lens*ss(2.78,2.95,t); shut=blink(t,.35,1.75,2.82,3.9); op=-52*D
        return [B,hipsM,ch,H,aL,fL,aR,fR,gaze(H,eL,tg),gaze(H,eR,tg),lidbone(H,eL,shut,op),lidbone(H,eR,shut,op)]
    Pz=[pose(t) for t in TT]
    write_bsk(OUT+'/leo.bsk',*body,Pz); write_bsk(OUT+'/leo_eyes.bsk',*eb,[[q[8],q[9]] for q in Pz])
    eye_tex(OUT+'/leo_eye.png',[52,124,168],[14,44,76],16,29)
if __name__=='__main__': mia(); leo()
