"""Jetplane on two legs. Sculpt units inside, JS metres outside."""
import os
from s26_rig import *
JS=.48; ARM=[.265,.705,.075]
def ell_eye(s): return np.array([.215*s,.475,.185])
def mouth_y(x): return .172-.95*x*x+.010*np.sin(15*x+.8)
HIP=lambda s:np.array([.235*s,.235,.02])
def jet_pose(q):
    """at (feet centre, m), yaw, lift (body height over ankles, units), pitch, squash, bodyroll, neck(yaw,nod,roll) in world terms, feet[(x,y,z,yaw,pitch)] in body frame m, look dir (x,y), shut, arm(raise,out), tail(yaw,pitch), tongue"""
    S=np.diag([JS,JS,JS,1]); base=Tr(q['at'])@R('y',q['yaw'])@S; s=q.get('sq',1); w=1-.5*(s-1); body=base@Tr([0,q['lift'],q.get('fwd',0)])@about([0,.24,.02],R('x',q['pitch'])@R('z',q.get('roll',0)))@about([0,.02,0],np.diag([w,s,w,1]))
    nk=pt(np.linalg.inv(base)@body,[0,.875,.035]); y,n,r=q['neck']; head=base@Tr(nk+np.array(q.get('poke',(0,0,0))))@R('y',y)@R('x',n)@R('z',r)
    out=[body,head]; ra,ou=q.get('arm',(.4,-.42)); out.append(body@Tr(ARM)@R('y',ou)@R('x',ra)); ty,tp=q.get('tail',(0,0)); out.append(body@Tr([-.05,.185,-.240])@R('y',-.10+ty)@R('x',tp))
    lx,ly=q.get('look',(0,0))
    for sd in (-1,1): out.append(head@Tr(ell_eye(sd))@R('y',lx+.09*sd)@R('x',ly-.04*sd))
    for sd in (-1,1): out.append(head@Tr(ell_eye(sd))@R('y',.40*sd)@R('z',-.10*sd)@R('x',q.get('lid',-1.06)*(1-q['shut'])+.95*q['shut']))
    for x,ln in ((-.175,q.get('drool',(.10,.16))[0]),(.085,q.get('drool',(.10,.16))[1])):
        p=pt(head,[x,mouth_y(x)-.012,LIPZ[x]]); sw=q.get('sway',0); out.append(Tr([0,-9,0]))   # no drool: at this size it reads as metal pins
    F=[]
    for sd,(fx,fy,fz,fw,fp) in zip((-1,1),q['feet']): F.append(Tr(q['at'])@R('y',q['yaw'])@Tr([fx,fy,fz])@R('y',fw)@S@about([0,.0,.10],R('x',fp)))
    for sd,f in zip((-1,1),F):
        a=pt(body,HIP(sd)); b=pt(f,[0,.13,0]); d=a-b; l=np.linalg.norm(d); u=d/l; M=np.eye(4); M[:3,:3]=rot_to(np.array([0,1.,0]),u)@R('y',q['yaw'])[:3,:3]@np.diag([JS,l/.30,JS]); M[:3,3]=a; out.append(M)
    return out+F
LIPZ={-.175:.352,.085:.388}
# ---- tongue: 6 bones along +z, in head space
NT=6; PUPPY=bool(os.environ.get('PUPPY')); TL=.25 if PUPPY else .34
def tongue_mesh():
    P=[];N=[];U=[];I=[];J=[];W=[]; nu,nv=30,20
    for i in range(nu+1):
        u=i/nu; hw=.082*np.sqrt(max(1-max(0,(u-.72)/.28)**2,0))*(1-.10*u)+1e-4; th=.036*np.sqrt(max(1-max(0,(u-.80)/.20)**2,0))+1e-4
        if PUPPY: hw=(.085+.035*np.sin(np.pi*min(u/.95,1)**1.3))*np.sqrt(max(1-max(0,(u-.62)/.38)**2,0))+1e-4; th=.015*np.sqrt(max(1-max(0,(u-.85)/.15)**2,0))+1e-4
        for k in range(nv):
            b=2*np.pi*k/nv; c,s=np.cos(b),np.sin(b); P.append([hw*c,th*s-(.012*(1-c*c)*(s>0))+(.030*c*c*u-.010*np.exp(-(c/.16)**2)*(s>0) if PUPPY else 0),TL*u]); N.append([c/hw*.05,s/th*.02,.0]); U.append([.5,.5]); q=min(u*(NT-1),NT-1-1e-6); a=int(q); J.append([a,a+1,0,0]); W.append([1-(q-a),q-a,0,0])
    for i in range(nu):
        for k in range(nv): A=i*nv+k;B=i*nv+(k+1)%nv; I+=[[A,B,A+nv],[B,B+nv,A+nv]]
    return [np.array(x) for x in (P,N,U,J,W,I)]
def tongue_bones(out,curl,side=0,roll=0):
    """out 0..1 how far it slides; curl radians total, + curls up"""
    G=Tr([.02,.158,.43-TL*1.20+TL*1.10*out])@R('x',.05)@R('z',roll); L_=[G]
    for k in range(1,NT): z=TL*(k-.5)/(NT-1); L_.append(L_[-1]@about([0,0,z],R('x',-curl/(NT-1)*(k/2.5))@R('y',side/(NT-1))))
    return L_
def jet_all(TT,shot,JF,OUT):
    P=[];E=[[],[]];TB=[]; ear=MESH['ear']; Pe,ne,Ue,JJ,WW,Ie,NB,LEN=ear
    idle=dict(at=np.array([0,-20,0]),yaw=0,lift=.17,pitch=0,neck=(0,0,0),feet=((-.12,0,0,0,0),(.12,0,0,0,0)),shut=0)
    lastk=None; h=1/240
    for t in TT:
        k,u=shot(t); q=JF[k](u) if k in JF else idle; P.append(jet_pose(q)); TB.append(tongue_bones(*q.get('tongue',(0,0,0))))
    for si,side in enumerate((-1,1)):
        for k in SHOTS:
            ii=[i for i,t in enumerate(TT) if shot(t)[0]==k]; 
            f=JF.get(k); tt=np.arange(-1,(ii[-1]-ii[0])/FPS+.15,h)
            qs=[f(max(x,0)) if f else idle for x in tt[::4]]; ix=np.arange(len(tt)); base=np.interp(ix,ix[::4],[q.get('ears',(-.4,-.4))[si] for q in qs]); hy=np.interp(ix,ix[::4],[q['neck'][0] for q in qs]); pk=np.interp(ix,ix[::4],[q.get('perk',0) for q in qs]); hv=gaussian_filter1d(np.gradient(hy,h),6); vz=np.interp(ix,ix[::4],[q['lift']*JS+q['at'][1] for q in qs]); va=gaussian_filter1d(np.gradient(np.gradient(gaussian_filter1d(vz,5),h),h),4)
            st=np.zeros(NB); v=np.zeros(NB); hang=np.array([0,-.10,-.17,-.22,-.24,-.22,-.16])*(1 if side>0 else 1.15); st[:]=hang; st[0]=base[0]; ang=np.zeros((len(tt),NB)); fr=np.array([5,3.6,3.2,2.9,2.6,2.4,2.2])
            for n in range(len(tt)):
                tg=hang.copy(); tg[0]=base[n]; tg[1:]*=(1+.55*np.clip(base[n]+.2,-.5,1.2))*(1-1.05*pk[n]); ac=(2*np.pi*fr)**2*(tg-st)-.66*2*np.pi*fr*v+np.r_[0,-.35*np.full(NB-1,(base[min(n+1,len(tt)-1)]-2*base[n]+base[max(n-1,0)])/h/h)]-np.clip(va[n],-25,25)*np.r_[2.2,np.full(NB-1,3.2)]; v+=h*ac; st=st+h*v; ang[n]=st
            ang=np.clip(ang,-1.5,1.5)
            for i in ii:
                n=int(round((TT[i]-TT[ii[0]]+1)/h)); a=ang[n]; sw=-.030*hv[n]*side; G=Tr([.285*side,.415,-.060])@(np.eye(4) if side>0 else np.diag([-1,1,1,1.]))@R('y',-.45); T_=G@R('z',a[0]); Ls=[T_]
                for m in range(1,NB): x=LEN*m/(NB-1); T_=T_@about([x-LEN/(NB-1),0,0],R('z',a[m])@R('y',sw*.35-.05)); Ls.append(T_)
                E[si].append(Ls)
    write_bsk(OUT+'/ear_l.bsk',Pe,ne,Ue,JJ,WW,Ie[:,::-1],E[0]); write_bsk(OUT+'/ear_r.bsk',Pe,ne,Ue,JJ,WW,Ie,E[1]); write_bsk(OUT+'/tongue.bsk',*tongue_mesh(),TB); return P
