"""Three-shot: Mia (procedural child walk from the bind pose), Leo, Jetplane's floppy ears.  Imported by s26_build.py, which passes mia.glb leo.glb OUTDIR"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bake import *
from scipy.ndimage import maximum_filter1d
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
from scipy.sparse import coo_matrix,diags
JET=np.array([.10,0,.02]); JS=.48; JYAW=-4*D
MIA_END=np.array([-.70,0,.12]); MIA_YAW=34*D; LEO_AT=np.array([.90,0,.16]); LEO_YAW=-26*D; LEO_S=1.0/.95
LENS=CAM+[-.05,.05,0]
def jet_eye(): return JET+[0,1.36*JS,.12]
def slerpv(a,b,u): return a*(1-u)+b*u
def rot_to(u,v):
    u=u/np.linalg.norm(u); v=v/np.linalg.norm(v); c=np.cross(u,v); K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); M=np.eye(4); M[:3,:3]=np.eye(3)+K+K@K/(1+u@v); return M
def hsv(c):
    mx=c.max(-1); mn=c.min(-1); return mx,mx-mn
# ---------------- texture painting in 3D
def raster(p,uv,idx,faces,N,k=9):
    """texel -> rest position for the chosen faces; also a 2 px gutter"""
    P=np.zeros((N,N,3),'f4'); m=np.zeros((N,N),bool); T=idx.reshape(-1,3)[faces]
    for i in range(k+1):
        for j in range(k+1-i):
            a,b=i/k,j/k; w=np.array([1-a-b,a,b]); u=(uv[T]*w[None,:,None]).sum(1); q=(p[T]*w[None,:,None]).sum(1)
            x=np.clip((u[:,0]*N).astype(int),0,N-1); y=np.clip((u[:,1]*N).astype(int),0,N-1); P[y,x]=q; m[y,x]=True
    d,(iy,ix)=distance_transform_edt(~m,return_indices=True); g=d<=2.3; P[g]=P[iy[g],ix[g]]; return P,g
def star(u,v,r):
    a=np.arctan2(u,v); R_=np.hypot(u,v); t=np.abs((a/(2*np.pi/5)+.5)%1-.5)*2*np.pi/5; x,y=R_*np.cos(t),R_*np.sin(t)  # nearest tip on +x
    x=x/r; y=y/r; bx,by=.47*np.cos(np.pi/5),.47*np.sin(np.pi/5); return (x-1)*by-y*(bx-1)<0
def tube(path,rad,uvc,ns=10,cap=True):
    path=np.asarray(path,float); P=[];N_=[];U=[];I=[]; t=np.gradient(path,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; ref=np.array([0,0,1.]) if abs(t[0][2])<.8 else np.array([0,1.,0])
    for i,(c,d,r) in enumerate(zip(path,t,rad)):
        a=np.cross(d,ref); a/=np.linalg.norm(a); b=np.cross(d,a)
        for k in range(ns):
            w=2*np.pi*k/ns; n=np.cos(w)*a+np.sin(w)*b; P.append(c+n*r); N_.append(n); U.append(uvc)
    for i in range(len(path)-1):
        for k in range(ns):
            A=i*ns+k;B=i*ns+(k+1)%ns; I+=[[A,B,A+ns],[B,B+ns,A+ns]]
    return np.array(P),np.array(N_),np.array(U),np.array(I)
def finger(a,b,r,uvc):
    a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a); s=np.r_[np.linspace(0,1-r/L,5),1-r/L+r/L*np.sin(np.linspace(.2,1,5)*np.pi/2)]; rr=np.r_[r*np.linspace(1.08,.94,5),.94*r*np.cos(np.linspace(.2,.985,5)*np.pi/2)]
    path=a+(b-a)*s[:,None]+np.array([0,-.10*L,0])*(s[:,None]**2); return tube(path,rr,uvc,12)

# ---- Mia
def build_mia():
    g=Glb(sys.argv[1]); s=Skel(g); pr=g.j['meshes'][0]['primitives'][0]; A=lambda k:g.acc(pr['attributes'][k])
    p,n,uv,J,W,idx=[np.array(A(k)) for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]+[g.acc(pr['indices'])]; p=p.astype('f8')
    W=W.astype('f8'); W/=W.sum(1,keepdims=True); im=np.asarray(Image.open(io.BytesIO(g.img(0))).convert('RGB')).astype(float)
    T=idx.reshape(-1,3); px=lambda im_:im_[np.clip((uv[:,1]*2048).astype(int),0,2047),np.clip((uv[:,0]*2048).astype(int),0,2047)]; col=px(im); c=p[T].mean(1)
    # hair: pink band and parting stripe back to brown, plus painted strands
    f=np.where((c[:,1]>.80)&((c[:,2]<.215)|(c[:,1]>1.02)))[0]; P,m=raster(p,uv,idx,f,2048); r,gg,b=[im[...,i] for i in range(3)]
    pk=m&(P[...,1]>.965)&(r>gg*1.35)&(b>gg*1.12)&(r>62); d=distance_transform_edt(~pk); pk=m&(d<2.5)&(P[...,1]>.965)&~((r>150)&(gg>120)); rng=np.random.default_rng(1)
    lum=np.array([58,45,41.])
    im2=im.copy(); im2[pk]=lum*(1+.10*rng.standard_normal((pk.sum(),1)))
    hair=m&((im2.max(2)<100)&(im2.max(2)-im2.min(2)<48))&(P[...,1]>.86); X=P[...,0]; Y=P[...,1]; Z=P[...,2]
    crown=Z>-.03; co=np.where(crown,X+.10*X*np.clip(.15-Z,0,1),np.arctan2(X,-(Z+.02))*.13+.012*np.sin(Y*38))
    fib=.5*np.sin(co*900+3*np.sin(co*170))+.35*np.sin(co*2100+2*np.sin(co*310))+.4*np.sin(co*430+1.0)
    im2[hair]*=(1+.27*np.clip(fib[hair],-1,1.25))[:,None]
    # shirt: clean the smudged dots and paint real five-point stars
    f=np.where((c[:,1]>.40)&(c[:,1]<.80))[0]; P,m=raster(p,uv,idx,f,2048); shirt=m&(r>gg*1.38)&(b>gg*1.10)&(r>110); near=distance_transform_edt(~shirt)<5
    lite=m&near&(im.min(2)>115)&(b>gg*.93)&(r-b<95)&(b>120); body=shirt&~lite; med=np.median(im[body],0); print('shirt texels',shirt.sum(),'old star',lite.sum(),med)
    fix=lite|(shirt&(gg>med[1]*1.28)); fix=distance_transform_edt(~fix)<1.6; fix&=near&m; im2[fix]=med
    ang=np.arctan2(P[...,0],P[...,2]-.085)*.085; ys=P[...,1]; cell=.056; ro=np.floor(ys/(cell*.87)); st=np.zeros(m.shape,bool)
    for dr in (-1,0,1):
        rr=ro+dr
        q0=np.floor(ang/cell-.5*(rr%2))
        for dc in (-1,0,1):
            q=q0+dc; h1=np.modf(np.abs(np.sin(rr*12.99+q*78.23)*43758.5))[0]; h2=np.modf(np.abs(np.sin(rr*39.35+q*11.13)*24634.6))[0]; cx=(q+.5+.5*(rr%2))*cell+(h1-.5)*.012; cy=(rr+.5)*cell*.87+(h2-.5)*.012
            a=(h1-.5)*1.4; du=ang-cx; dv=ys-cy; st|=star(du*np.cos(a)-dv*np.sin(a),du*np.sin(a)+dv*np.cos(a),.0092+.0022*h2)
    st&=(shirt|fix)&(ys<.735)&(ys>.42); im2[st]=[250,214,232]
    Image.fromarray(np.clip(im2,0,255).astype('u1')).save(OUT+'/mia3.png')
    # soft weights for hair as before
    nb=len(s.joints); jn={s.N[j]['name']:i for i,j in enumerate(s.joints)}
    dark=(col.max(1)<95)&(col.max(1)-col.min(1)<40)&(p[:,1]>.66)&((p[:,2]<.02)|((abs(p[:,0])>.095)&(p[:,1]<.90)&(p[:,2]<.09)))
    hw=dark*(1-ss(.72,1.06,p[:,1]))*(1-ss(-.02,.08,p[:,2])*.4); key=np.floor(p/.012).astype(int); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); hw=(np.bincount(inv,hw)/np.bincount(inv))[inv]*dark
    o=np.argsort(-W,1); J=np.take_along_axis(J,o,1).astype(int); W=np.take_along_axis(W,o,1); W[:,3]=0; W/=W.sum(1,keepdims=True); W=W*(1-hw[:,None]); J[:,3]=nb; W[:,3]=hw
    EL,ER,LL,LR=nb+1,nb+2,nb+3,nb+4
    eL=Eye([.058,.9172,.1602],.0477,[.0403,.8972,.18],[.1002,.945,.205]); eR=Eye([-.0576,.9174,.1592],.0487,[-.0978,.8968,.18],[-.0407,.9477,.205])
    def texel(rgb,box):
        k=np.where((abs(p-np.array(box))<.02).all(1))[0]; return uv[k[np.argmin(np.abs(col[k]-rgb).sum(1))]]
    skin=texel([222,160,122],[.0,.955,.205]); lash=texel([40,26,20],[.058,.95,.195]); q=np.where((p[:,1]>.45)&(p[:,1]<.7)&(p[:,2]>.1))[0]; pinkuv=uv[q[np.argmin(np.abs(px(im2)[q]-med).sum(1))]]
    band=(col[:,0]>150)&(col[:,2]>90)&(col[:,1]<110)&(p[:,1]>1.05)&(p[:,2]<.012)&(p[:,2]>-.06); xs=np.linspace(-.062,.062,40); path=[]
    for x in xs:
        k=band&(abs(p[:,0]-x)<.008); k=k if k.any() else band&(abs(p[:,0]-x)<.03); q=p[k]; t=q[np.argsort(-q[:,1])[:max(3,len(q)//4)]].mean(0); path.append([x,t[1],t[2]])
    path=gaussian_filter1d(np.array(path),3,axis=0,mode='nearest'); path[:,1]+=.004; e=np.linspace(-1,1,40); rad=(.0135+.0030*np.sin(e*24))*np.sqrt(np.clip(1.02-e**6,0,1)); path[:,1]-=.012*e**4; print('scrunchie',path[0],path[20])
    scr=tube(path,rad,pinkuv,12)
    p2=sink_eyes(p,(eL,eR)); H_=jn['Head']
    body_=join((p2,n,uv,J,W,idx),[lid(eL,LL,.0022,skin,lash,-.10),lid(eR,LR,.0022,skin,lash,.10),(*scr,np.full(len(scr[0]),H_))])
    eyes=[ball(eL,0,.0003),ball(eR,1,.0003)]; k=len(eyes[0][0])
    eb=[np.concatenate([a[i] for a in eyes]) for i in (0,1,2)]+[np.concatenate([np.c_[a[4],np.zeros((k,3))] for a in eyes]),np.tile([1,0,0,0],(2*k,1)),np.concatenate([eyes[0][3],eyes[1][3]+k])]
    B={nm:np.linalg.inv(s.ibm[i])[:3,3] for nm,i in jn.items()}
    return dict(s=s,B=B,jn=jn,body=body_,eyes=eb,eL=eL,eR=eR)
def blink3(t,*at): return max([ss(a,a+.055,t)*(1-ss(a+.075,a+.165,t)) for a in at]+[0])
# ---- Leo
def build_leo():
    S=.475; g=Glb(sys.argv[2]); pr=g.j['meshes'][0]['primitives'][0]; A=lambda k:np.array(g.acc(pr['attributes'][k])); X0=-.022
    p=(A('POSITION')*S+[0,S,0]).astype('f8'); n=A('NORMAL').astype('f8'); uv=A('TEXCOORD_0'); idx=g.acc(pr['indices']).reshape(-1,3)
    im=np.asarray(Image.open(io.BytesIO(g.img(0))).convert('RGB')).astype(float)
    # both shoes from the good (left) one: drop the right foot, mirror the left, paint sole and toe cap white in place
    c=p[idx].mean(1); CUT=.074; Lf=(c[:,1]<CUT)&(c[:,0]>.02); cv=im[np.clip((uv[idx][...,1].mean(1)*2048).astype(int),0,2047),np.clip((uv[idx][...,0].mean(1)*2048).astype(int),0,2047)]; Rf=(c[:,1]<CUT)&(c[:,0]<-.05)|(c[:,1]<.112)&(c[:,0]<-.05)&((cv[:,0]>cv[:,1]*2)|((cv.max(1)-cv.min(1)<22)&(cv.min(1)>95)))
    P,m=raster(p,uv,idx,np.where(Lf)[0],2048,k=14); shoe=m&(P[...,1]<.050); cap=shoe&((P[...,1]<.0165)|((P[...,2]>.074-.25*np.clip(P[...,1]-.03,0,1)))); lum=im.max(2); red=(im[...,0]>im[...,1]*1.6)
    im2=im.copy(); im2[cap]=np.array([236,234,228.])*np.clip(.86+.14*lum[cap]/160,.8,1)[:,None]; line=shoe&(abs(P[...,1]-.0165)<.0012); im2[line]=[150,142,138]
    grey=m&~cap&~red&(lum-im.min(2)<34)&(lum>90); im2[grey]=np.clip(im2[grey]*1.35,0,240); Image.fromarray(np.clip(im2,0,255).astype('u1')).save(OUT+'/leo3.png')
    T=idx[Lf]; u,inv=np.unique(T,return_inverse=True); mp=p[u].copy(); mp[:,0]=2*(X0)-mp[:,0]-.006; mn=n[u]*[-1,1,1]; o=len(p); idx=np.concatenate([idx[~Rf],inv.reshape(-1,3)[:,::-1]+o]); p=np.concatenate([p,mp]); n=np.concatenate([n,mn]); uv=np.concatenate([uv,uv[u]])
    # right forearm and hand are the left ones mirrored too; the sculpt's right hand has no thumb and a crease
    dl=p[:,0]-X0; ab=(p[:,1]>.36)&(p[:,1]<.51); CX=.178; ring=lambda sg,d0:(ab)&(abs(sg*dl-d0)<.004)
    for d0 in (.15,.165,.178,.19): print('arm',d0,'left',p[ring(1,d0)].min(0).round(3),p[ring(1,d0)].max(0).round(3),'right',p[ring(-1,d0)].min(0).round(3),p[ring(-1,d0)].max(0).round(3))
    dc=dl[idx].mean(1); abf=ab[idx].all(1); Ra=abf&(dc<-CX); La=abf&(dc>CX-.016)
    a0=p[ring(1,CX)]; b0=p[ring(-1,CX)]; off=(b0.min(0)+b0.max(0)-a0.min(0)-a0.max(0))/2; sc=(b0.max(0)-b0.min(0))[1:]/(a0.max(0)-a0.min(0))[1:]; print('arm offset',off[1:],'scale',sc)
    T=idx[La]; u,inv=np.unique(T,return_inverse=True); mp=p[u].copy(); fd=1-ss(CX,CX+.05,mp[:,0]-X0); und=1-ss(CX-.006,CX+.004,mp[:,0]-X0); mid=(a0.min(0)+a0.max(0))/2
    for i_ in (1,2): mp[:,i_]+=off[i_]*1.0+(mp[:,i_]-mid[i_])*((sc[i_-1]-1)*fd-.035*und)
    mp[:,0]=2*X0-mp[:,0]; mn=n[u]*[-1,1,1]; o=len(p); idx=np.concatenate([idx[~Ra],inv.reshape(-1,3)[:,::-1]+o]); p=np.concatenate([p,mp]); n=np.concatenate([n,mn]); uv=np.concatenate([uv,uv[u]]); ROFF=[0,off[1],off[2]]
    # squash the fused fingertips of the waving hand into the palm; real fingers go on top
    for sg in (1,-1):
        e_=sg*(p[:,0]-X0); k=(e_>.286)&(p[:,1]>.38)&(p[:,1]<.47); p[k,0]=X0+sg*(.286+(e_[k]-.286)*.16)
    col=im2[np.clip((uv[:,1]*2048).astype(int),0,2047),np.clip((uv[:,0]*2048).astype(int),0,2047)]
    q=np.where((p[:,0]>.235)&(p[:,0]<.262)&(p[:,1]>.40)&(p[:,1]<.46)&(p[:,2]<.0))[0]; fuv=uv[q[np.argmin(np.abs(col[q]-np.median(col[q],0)).sum(1))]]
    FB=[([.256,.4270,-.0565],[.300,.417,-.0720],.0080),([.260,.4275,-.0410],[.3125,.416,-.0460],.0086),([.260,.4275,-.0255],[.3145,.416,-.0225],.0088),([.256,.4275,-.0100],[.3080,.417,-.0005],.0084)]
    fg=[]
    for sg in (1,-1):
        for f_,(a,b,r_) in enumerate(FB):
            a2=np.array([X0+sg*(a[0]-X0),a[1],a[2]]); b2=np.array([X0+sg*(b[0]-X0),b[1],b[2]]); a2=a2+(np.array(ROFF) if sg<0 else 0); b2=b2+(np.array(ROFF) if sg<0 else 0); q3=finger(a2,b2,r_,fuv); fg.append((q3,sg,f_,a2,b2))
    dx=p[:,0]-X0; d=abs(dx); y=p[:,1]; Lm=dx>0
    head=ss(.503,.548,y); band=ss(.385,.40,y)*(1-head); arm=ss(.095,.150,d+.25*(y-.47))*band; fore=ss(.180,.222,d)*arm; hand=ss(.222,.262,d)*fore
    leg=1-ss(.17,.27,y); hips=1-0*y; chest=ss(.27,.42,y)
    # 0 hips 1 chest 2 head 3 armL 4 foreL 5 handL 6 armR 7 foreR 8 legL 9 legR 10 footL 11 footR
    w=np.zeros((len(p),15)); ft=1-ss(.055,.085,y); sm=ss(-.02,.02,dx); 
    w[:,8]=leg*(1-ft)*sm; w[:,9]=leg*(1-ft)*(1-sm); w[:,10]=ft*Lm; w[:,11]=ft*~Lm; up=1-leg*(1-ft)-ft; w[:,0]=up*(1-chest); rest=up*chest; w[:,2]=rest*head; r=rest*(1-head); w[:,1]=r*(1-arm); w[:,3]=r*(arm-fore)*Lm; w[:,4]=r*(fore-hand)*Lm; w[:,5]=r*hand*Lm; w[:,6]=r*(arm-fore)*~Lm; w[:,7]=r*(fore-hand)*~Lm; w[:,12]=r*hand*~Lm; kn=1-ss(.105,.195,y); w[:,13]=w[:,8]*kn; w[:,14]=w[:,9]*kn; w[:,8]*=1-kn; w[:,9]*=1-kn
    _,inv=np.unique(np.round(p,6),axis=0,return_inverse=True); inv=inv.ravel(); t=inv[idx]; N=inv.max()+1; e=np.concatenate([t[:,:2],t[:,1:],t[:,[2,0]]]); e=np.concatenate([e,e[:,::-1]]); M=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(N,N)).tocsr(); M.data[:]=1; M=diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M
    u=np.zeros((N,15)); u[inv]=w
    for _ in range(50): u=.5*u+.5*(M@u)
    w=u[inv]; f3=ss(.166,.228,d); h3=ss(.226,.272,d); k3=ss(.150,.168,d)*(y>.36)*(y<.52)     # arms: weights depend on reach alone, so both sides of the seam agree
    for sd_,(ia,fo,ha) in ((Lm,(3,4,5)),(~Lm,(6,7,12))):
        q_=np.zeros_like(w); q_[:,ia]=1-f3; q_[:,fo]=f3*(1-h3); q_[:,ha]=f3*h3; w=np.where(sd_[:,None],w*(1-k3[:,None])+q_*k3[:,None],w)
    o=np.argsort(-w,1)[:,:4]; W=np.take_along_axis(w,o,1); W/=W.sum(1,keepdims=True)
    eL=Eye([.0335,.7011,.1008],.0411,[.0126,.6733,.11],[.0704,.7268,.14]); eR=Eye([-.075,.7008,.1014],.0405,[-.1121,.6731,.11],[-.0561,.7266,.14])
    skin=np.array([.0647,.6974]); q=np.where((abs(p-[-.075,.745,.15])<.03).all(1))[0]; lash=uv[q[np.argmin(col[q].sum(1))]]; p=sink_eyes(p,(eL,eR))
    body=join((p,n,uv,o,W,idx),[lid(eL,17,.0024,skin,lash,-.08),lid(eR,18,.0024,skin,lash,.08)])
    es=[ball(eL,0,.0012),ball(eR,1,.0012)]; k=len(es[0][0]); eb=[np.concatenate([a[i] for a in es]) for i in (0,1,2)]+[np.concatenate([np.c_[a[4],np.zeros((k,3))] for a in es]),np.tile([1,0,0,0],(2*k,1)),np.concatenate([es[0][3],es[1][3]+k])]
    # fingers: two bones each, 19.. left then right
    P_,N_,U_,J_,W_,I_=body; 
    for (q3,sg,f_,a,b) in fg:
        base=19+(0 if sg>0 else 8)+2*f_; ax=(b-a)/np.linalg.norm(b-a); u3=(q3[0]-a)@ax/np.linalg.norm(b-a); k3=ss(.32,.62,u3); m3=len(q3[0]); o3=len(P_)
        P_=np.concatenate([P_,q3[0]]); N_=np.concatenate([N_,q3[1]]); U_=np.concatenate([U_,q3[2]]); J_=np.concatenate([J_,np.c_[np.full(m3,base),np.full(m3,base+1),np.zeros((m3,2))]]); W_=np.concatenate([W_,np.c_[1-k3,k3,np.zeros((m3,2))]]); I_=np.concatenate([I_,q3[3]+o3])
    return dict(body=(P_,N_,U_,J_,W_,I_),eyes=eb,eL=eL,eR=eR,X0=X0,fingers=[(sg,a,b) for (_,sg,_,a,b) in fg])
# ---- ears
def build_ear():
    NU,NW,NB=56,26,7; LEN=.62
    def shape():
        P=[];U=[];I=[];JJ=[];WW=[]
        for face in (0,1):
            for i in range(NU+1):
                u=i/NU; 
                for j in range(NW+1):
                    w=2*j/NW-1; span=.062*(1-u)**2+.150*np.sin(np.pi*min(1,.10+.90*u)**.95)**.55*(1 if u<1 else 0)
                    tip=0*w                                      # soft scalloped tip, no spikes
                    x=LEN*u*(1-.06*w*w*ss(.6,1,u))+tip; yy=span*w*(1-.07*ss(.25,.6,u)*(w<0)*np.sin(9*u)**2); z=.055*w*w*(1-.5*u)+.012*np.sin(5*w+6*u)*u
                    th=.004+.017*(1-w*w)*(1-u**4); P.append([x,yy,z+(th if face==0 else -th)]); U.append([(.02+.46*u)+(.5 if face else 0),.5+.47*w])
                    q=np.clip(u*(NB-1),0,NB-1-1e-6); a=int(q); JJ.append([a,a+1,0,0]); WW.append([1-(q-a),q-a,0,0])
            b=face*(NU+1)*(NW+1)
            for i in range(NU):
                for j in range(NW):
                    a=b+i*(NW+1)+j; c=a+NW+1; I+=[[a,c,c+1],[a,c+1,a+1]] if face==0 else [[a,c+1,c],[a,a+1,c+1]]
        P=np.array(P); I=np.array(I); n=np.zeros_like(P); f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
        for k in range(3): np.add.at(n,I[:,k],f)
        return P,n,np.array(U),np.array(JJ),np.array(WW),I
    P,n,U,JJ,WW,I=shape()
    N=512; y,x=np.mgrid[0:N,0:N]/N; fr=x<.5; u=np.where(fr,(x-.02)/.46,(x-.52)/.46); w=(y-.5)/.47; vein=np.clip(1-np.abs(np.sin(4*w+2.2*u+.6*np.sin(5*u)))*3.2,0,1)
    a=np.array([236,138,108.]);b=np.array([196,92,76.]); k=np.clip(.25*vein+.7*(1-u)**2,0,1)[...,None]; ins=a*(1-k)+b*k; teal=np.array([84,170,150.])*(1+.14*np.sin(23*x+5*np.sin(31*y))*np.sin(37*y))[...,None]; rim=ss(.91,.985,np.abs(w))[...,None]
    Image.fromarray(np.clip(np.where(fr[...,None],ins*(1-rim)+teal*rim,teal),0,255).astype('u1')).save(OUT+'/ear.png')
    return P,n,U,JJ,WW,I,NB,LEN
