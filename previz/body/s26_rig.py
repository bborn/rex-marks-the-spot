"""Scene 26 rigs. Everything is posed on absolute film time, 48 poses a second."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bake import R,Tr,about,ss,keys,Eye,gaze,lidbone,eye_tex,D,write_bsk
import numpy as np,pickle,struct
from scipy.ndimage import gaussian_filter1d
sys.modules['__main__'].Eye=Eye
HERE=os.path.dirname(os.path.abspath(__file__)); MESH=pickle.load(open(os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work')),'mesh.pkl'),'rb'))
FPS=48
SHOTS={'s01':(0,4),'s02':(4,7),'s03':(7,11),'s04':(11,17),'s05':(17,25)}
def rot_to(u,v):
    u=u/np.linalg.norm(u); v=v/np.linalg.norm(v); c=np.cross(u,v); K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); return np.eye(3)+K+K@K/max(1+u@v,1e-4)
def axis(a,t):
    a=np.asarray(a,float)/np.linalg.norm(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def seg(Rm,frm,to): M=np.eye(4); M[:3,:3]=Rm; M[:3,3]=np.asarray(to)-Rm@np.asarray(frm); return M
def pt(M,p): return M[:3,:3]@np.asarray(p,float)+M[:3,3]
def vkeys(t,*k): return np.array([keys(t,*[(a,x[i]) for a,x in k]) for i in range(len(k[0][1]))])
def wob(t,f,ph=0): return np.sin(2*np.pi*f*t+ph)
def blinks(t,*at): return max([ss(a,a+.055,t)*(1-ss(a+.075,a+.165,t)) for a in at]+[0])
def ik(a,t,l1,l2,pole):
    d=np.linalg.norm(t-a); mx=(l1+l2)*.998; over=max(0,d-mx)
    if d>mx: t=a+(t-a)*mx/d; d=mx
    e=(t-a)/d; po=pole-e*(pole@e); po/=np.linalg.norm(po); ca=np.clip((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1); return a+e*l1*ca+po*l1*np.sqrt(max(0,1-ca*ca)),t,over

# ---------------------------------------------------------------- Leo
L=MESH['leo']; X0=L['X0']; LS=1/.95
def face_bones(body):
    # 35 36 mouth corners, 37 lower lip, 38 39 brows: they ride the head and only slide a few millimetres
    p,n,uv,j,w,i=body; j=j.copy(); w=w.copy(); x,y,z=p.T; g=lambda v,m,s_:np.exp(-((v-m)/s_)**2); ok=(j[:,0]==2)&(w[:,0]>.98)&(z>.05)&(y>.56)&(y<.79)
    cx=x-(-.020); cL=g(cx,.044,.016)*g(y,.624,.013); cR=g(cx,-.044,.016)*g(y,.624,.013); lo=np.exp(-(cx/.042)**4)*ss(.572,.592,y)*(1-ss(.606,.611,y)); bL=g(cx,.058,.030)*g(y,.754,.013); bR=g(cx,-.058,.030)*g(y,.754,.013)
    for a,b,c in ((0,cL+bL,None),):
        e1=np.where(y>.70,38,35); e1=np.where(cx<0,e1+1,e1); w1=np.where(cx<0,cR+bR,cL+bL); lo=np.minimum(lo,1-w1)
        j[ok]=np.c_[np.full(ok.sum(),2),e1[ok],np.full(ok.sum(),37),np.zeros(ok.sum(),int)]; w[ok]=np.c_[(1-w1-lo)[ok],w1[ok],lo[ok],0*lo[ok]]
    return (p,n,uv,j,w,i)
L['body']=face_bones(L['body'])
def thumbs(body):
    # the thumb belongs to the hand, not to the twisting forearm
    p,n,uv,j,w,i=body; w=w.copy(); x,y,z=p.T; d=abs(x-X0); k=ss(.006,.020,z)*ss(.196,.212,d)*(y>.36)*(y<.50)
    for fo,ha in ((4,5),(7,12)):
        a=np.where((j==fo)&(w>0),w,0).sum(1)*k*(np.sign(x-X0)==(1 if fo==4 else -1)); m=np.where(a>1e-4)[0]; print('thumb verts',len(m)) if os.environ.get('SAY') else 0
        for v in m:
            c=np.where(j[v]==ha)[0]; f=np.where(j[v]==fo)[0][0]; c=c[0] if len(c) else w[v].argmin()
            if j[v,c]!=ha: w[v,c]=0; j[v,c]=ha
            w[v,f]-=a[v]; w[v,c]+=a[v]
    return (p,n,uv,j,w,i)
L['body']=thumbs(L['body'])
def leo_rig(q):
    """q: at,yaw,drop,shift,pitch(pelvis),chest(rx,ry,rz),lift(hop),head(yaw,nod,roll),aL/aR dict(up,fore,hand,tw,curl),look,shut,feet"""
    B=Tr(q['at'])@R('y',q['yaw'])@np.diag([LS,LS,LS,1])@Tr([-X0,0,-.02]); br=q.get('br',0)
    sx,sz=q.get('shift',(0,0)); hp=Tr([sx,q.get('lift',0)-q['drop'],sz])@about([X0,.21,0],R('y',q.get('pyaw',0))@R('x',q['pitch'])@R('z',q.get('proll',0)))
    c=q['chest']; ch=hp@about([X0,.30,0],R('y',c[1])@R('z',c[2])@R('x',c[0]))@about([X0,.42,.02],np.diag([1+.006*br,1,1+.012*br,1]))
    h=q['head']; H=ch@about([X0,.525,-.005],R('y',h[0])@R('x',h[1])@R('z',h[2]))
    out=[None]*35; out[0]=hp; out[1]=ch; out[2]=H
    for sg,kk,ia,fo,ha,b0 in ((1,'aL',3,4,5,19),(-1,'aR',6,7,12,27)):
        a=dict(q[kk]); ww=a.get('world',0)
        if ww>0:
            Q=(B@ch)[:3,:3]; Q=Q/np.linalg.norm(Q,axis=0); [a.__setitem__(d_,(1-ww)*np.asarray(a[d_],float)/np.linalg.norm(a[d_])+ww*Q.T@(np.asarray(a[d_+'W'],float)/np.linalg.norm(a[d_+'W']))) for d_ in ('up','fore','hand')]
        S=np.array([X0+sg*.110,.472,-.018]); E=np.array([X0+sg*.198,.453,-.018]); Wr=np.array([X0+sg*.260,.434,-.018]); r=np.array([sg,-.16,0])
        # shoulders ride up with a raised arm
        u=np.array(a['up'],float); u/=np.linalg.norm(u); S2=S+np.array([-sg*.014*max(0,u[1]),.020*max(0,u[1]),.022*max(0,u[2])])
        st=a.get('stretch',1); ax=lambda w_:np.eye(3)+(st-1)*np.outer(w_,w_)/(w_@w_); f=np.array(a['fore'],float); g=np.array(a.get('hand',f),float); tw=a.get('tw',0); sh_=0
        ik_=a.get('ik'); kk_=ik_['k'] if ik_ else 0
        if kk_>0:
            # wrist to a world point, fingers along a world direction, palm up, only as much stretch as it needs
            BC=B@ch; Qi=np.linalg.inv(BC); Qn=Qi[:3,:3]/np.linalg.norm(Qi[:3,:3],axis=0); un=lambda q_:q_/np.linalg.norm(q_); S0_=S+np.array([0,0,.018]); tg_=pt(Qi,ik_['wrist']); l1,l2=np.linalg.norm(E-S),np.linalg.norm(Wr-E); d_=np.linalg.norm(tg_-S0_); s_=np.clip(d_/((l1+l2)*.985),1,ik_.get('max',1.6)); STRETCH.append(s_)
            el,tg2,_=ik(S0_,tg_,l1*s_,l2*s_,Qn@np.array(ik_['pole'],float)); ui,fi,gi=un(el-S0_),un(tg2-el),un(Qn@np.array(ik_['along'],float)); S2=S2*(1-kk_)+S0_*kk_
            Rt=rot_to(fi,gi)@rot_to(ui,fi)@rot_to(r,ui); n0=Rt@np.array([0,-1.,0]); up_=Qn@np.array(ik_.get('up',(0,1,0)),float); up_=un(up_-gi*(gi@up_)); n0=un(n0-gi*(gi@n0)); ph=np.arctan2(gi@np.cross(n0,up_),n0@up_); ph=ph-2*np.pi*np.round((ph-tw)/(2*np.pi))
            u=un(un(u)*(1-kk_)+ui*kk_); f=un(un(f)*(1-kk_)+fi*kk_); g=un(un(g)*(1-kk_)+gi*kk_); st=st*(1-kk_)+s_*kk_; tw=tw*(1-kk_)+ph*kk_; sh_=.36*kk_
        Ru=axis(u,sh_*tw)@rot_to(r,u); E2=S2+Ru@ax(E-S)@(E-S)
        Rf=axis(f,(.55-.6*sh_)*tw)@rot_to(u,f)@Ru; W2=E2+Rf@ax(Wr-E)@(Wr-E); Rh=axis(g,(.45-.4*sh_)*tw)@rot_to(f,g)@Rf; Ru=Ru@ax(E-S); Rf=Rf@ax(Wr-E)
        out[ia]=ch@seg(Ru,S,S2); out[fo]=ch@seg(Rf,E,E2); hm=out[ha]=ch@seg(Rh,Wr,W2)
        for i,(s_,fa,fb) in enumerate(L['fingers'][:4] if sg>0 else L['fingers'][4:]):
            c0,c1=a['curl'][i]; sp=a.get('spread',0)*(i-1.5); f0=hm@about(fa,R('y',-sg*sp)@R('z',-sg*c0)); mid=fa+(fb-fa)*.47; out[b0+2*i]=f0; out[b0+2*i+1]=f0@about(mid,R('z',-sg*c1))
    for k,(sg,cx) in enumerate(((1,.092),(-1,2*X0-.092-.006))):
        dx,dz,fy=q.get('feet',((0,0,7*D),(0,0,-7*D)))[k]; pit=q.get('heel',(0,0))[k]
        F=Tr([dx-sg*.018,q.get('flift',(0,0))[k],dz])@about([cx,0,.03],R('y',fy))@about([cx,.004,.085],R('x',pit)); hip=np.array([X0+sg*.062,.245,.005]); kn=np.array([cx,.150,.012]); an=np.array([cx,.068,.002])
        a_=pt(hp,hip); t_=pt(F,an); po=np.array([sg*.30,0,1.]); k2,t2,ov=ik(a_,t_,np.linalg.norm(kn-hip),np.linalg.norm(an-kn),po); OVER.append(ov*1000)
        a0,k0,n0=hip,kn,an; T_=seg(rot_to(k0-a0,k2-a_)@np.eye(3),a0,a_); S_=seg(rot_to(n0-k0,t2-k2),k0,k2); out[8+k]=T_; out[13+k]=S_; out[10+k]=F
    HB=B@H; lim=q.get('elim',10*D); op=q.get('lid',-60*D)
    out=[B@m for m in out[:15]]+[gaze(HB,L['eL'],q['look'],lim),gaze(HB,L['eR'],q['look'],lim),lidbone(HB,L['eL'],q['shut'],op),lidbone(HB,L['eR'],q['shut'],op)]+[B@m for m in out[19:]]
    cd,ci,lu,br_,b2_=q.get('face',(0,0,0,0,0)); fz=lambda dx,dy,dz=0:HB@Tr([dx,dy,dz]); out+=[fz(-ci,-cd),fz(ci,-cd),fz(0,lu,.002*(lu>0)),fz(0,br_),fz(0,br_+b2_)]
    return out
OVER=[]; STRETCH=[]
REST=[(12*D,18*D)]*4; OPEN=[(-4*D,4*D)]*4; POINT=[(95*D,95*D),(92*D,95*D),(86*D,95*D),(-2*D,2*D)]; CUP=[(14*D,20*D),(12*D,18*D),(10*D,16*D),(8*D,14*D)]
def mixc(a,b,u): return [tuple(np.array(x)*(1-u)+np.array(y)*u) for x,y in zip(a,b)]

# ---------------------------------------------------------------- Mia
M_=MESH['mia']; MB={k:np.array(v) for k,v in M_['B'].items()}; MJ=M_['joints']
def wary(p):
    # rest face smirks: turn the mouth corners down, lift one brow and drop the other
    p=p.copy(); x,y,z=p.T; g=lambda v,m,s:np.exp(-((v-m)/s)**2); f=(z>.10)
    dy=-.0105*np.clip(abs(x)/.040,0,1.2)**2*g(y,.848,.026)*(1-ss(.048,.105,abs(x)))+.003*g(x,0,.02)*g(y,.845,.012)
    dy+=.009*g(x,.062,.045)*g(y,.984,.014)*(x>0)-.008*g(x,-.045,.035)*g(y,.984,.014)*(x<0); p[:,1]+=dy*f; return p
M_['body'][0]=wary(M_['body'][0])
HU=[MB['LeftUpLeg'],MB['RightUpLeg']]; KN=[MB['LeftLeg'],MB['RightLeg']]; AN=[MB['LeftFoot'],MB['RightFoot']]
def mia_rig(q,hair=(0,0)):
    Wd=Tr(q['at'])@R('y',q['yaw']); M={}; P0=Tr([q['shift'][0],-q.get('drop',.006),q['shift'][1]])@about([0,.45,.085],R('y',q.get('pyaw',0))@R('z',q.get('proll',0))@R('x',q.get('pitch',0))); M['Hips']=P0
    rx,ry,rz=q['chest']; br=q.get('br',0)*.4*D
    M['Spine02']=P0@about(MB['Spine02'],R('y',.35*ry)@R('z',.35*rz)@R('x',.35*rx)); M['Spine01']=M['Spine02']@about(MB['Spine01'],R('y',.35*ry)@R('z',.35*rz)@R('x',.35*rx+br)); M['Spine']=M['Spine01']@about(MB['Spine'],R('y',.3*ry)@R('z',.3*rz)@R('x',.3*rx))
    y,n,z=q['head']; nk=lambda w:R('y',w*y)@R('x',w*n)@R('z',w*z)
    M['neck']=M['Spine']@about(MB['neck'],nk(.4)); H=M['Head']=M['neck']@about(MB['Head'],nk(.6))
    for sd,sg in (('Left',1),('Right',-1)):
        a=q['a'+sd[0]]; S,E,Wr=[MB[sd+k] for k in ('Arm','ForeArm','Hand')]; M[sd+'Shoulder']=M['Spine']@Tr([0,a.get('shrug',0)+.002*q.get('br',0),0]); r=E-S; u=np.array(a['up'],float); f=np.array(a['fore'],float); g=np.array(a.get('hand',f),float); tw=a.get('tw',0)
        Ru=rot_to(r,u); E2=S+Ru@(E-S); r2=Ru@(Wr-E); Rf=axis(f,.5*tw)@rot_to(r2,f)@Ru; W2=E2+Rf@(Wr-E); Rh=axis(g,.5*tw)@rot_to(f,g)@Rf
        P_=M[sd+'Shoulder']; M[sd+'Arm']=P_@seg(Ru,S,S); M[sd+'ForeArm']=P_@seg(Rf,E,E2); M[sd+'Hand']=P_@seg(Rh,Wr,W2)
    for k,sd in enumerate(('Left','Right')):
        dx,dz,fy=q['feet'][k]; F=Tr([dx,0,dz])@about([AN[k][0],.004,.06],R('y',fy)); a_=pt(P0,HU[k]); t_=pt(F,AN[k]); l1=np.linalg.norm(KN[k]-HU[k]); l2=np.linalg.norm(AN[k]-KN[k]); k2,t2,ov=ik(a_,t_,l1,l2,np.array([.12*(1-2*k),0,1.])); OVER.append(ov*1000)
        M[sd+'UpLeg']=seg(rot_to(KN[k]-HU[k],k2-a_),HU[k],a_); M[sd+'Leg']=seg(rot_to(AN[k]-KN[k],t2-k2),KN[k],k2); M[sd+'Foot']=M[sd+'ToeBase']=F
    M['head_end']=M['headfront']=H; H=Wd@H; op=q.get('lid',-62*D); eL,eR=M_['eL'],M_['eR']
    return [Wd@M[j] for j in MJ]+[H@about([0,1.07,-.11],R('x',hair[0])@R('z',hair[1])),gaze(H,eL,q['look'],q.get('elim',10*D)),gaze(H,eR,q['look'],q.get('elim',10*D)),lidbone(H,eL,q['shut'],op),lidbone(H,eR,q['shut'],op)],H
def mia_track(fn,t0,t1,TT):
    h=1/240; tt=np.arange(t0-.8,t1+.1,h); pos=[];ang=[]
    for t in tt: H=mia_rig(fn(t))[1]; pos.append(pt(H,[0,.95,-.12])); ang.append(H[:3,:3])
    acc=np.gradient(np.gradient(gaussian_filter1d(np.array(pos),8,axis=0),axis=0),axis=0)/h/h; acc[:12]=0; th=np.zeros(2); w=np.zeros(2); HH=[]
    for a,Rm in zip(acc,ang):
        loc=Rm.T@(a+[0,9.8,0]); hang=np.array([np.arctan2(-loc[2],9.8),np.arctan2(loc[0],9.8)])*.45; w+=h*(-(2*np.pi*1.9)**2*(th-hang)-2*.25*(2*np.pi*1.9)*w); th=th+h*w; HH.append(np.clip(th,-14*D,14*D))
    return [mia_rig(fn(t),HH[int(round((t-tt[0])/h))])[0] for t in TT]
