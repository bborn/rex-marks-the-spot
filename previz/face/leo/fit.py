import numpy as np, time
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
from scipy.sparse import coo_matrix,diags,vstack
from scipy.sparse.linalg import splu
from collections import Counter
I=np.load('ict.npz'); v=I['v']; q=I['q']; d=np.load('leo.npz')
co=d['co']; tri=d['tri']; col=d['col']      # cm, Y up, Z front, x measured from the middle of his face
F=np.load('front.npz'); Zb=F['Z']; S=36.; from scipy.ndimage import grey_dilation, median_filter
Zf=np.where(Zb<-100,-99,Zb); Zf=grey_dilation(Zf,5); Zf=median_filter(Zf,5)
_X,_Y=np.meshgrid(np.arange(Zf.shape[1])/S-15,86-np.arange(Zf.shape[0])/S); _h=((_X/5.3)**2+((_Y-61.45)/1.75)**2<1)     # the grin is sculpted open: close it with a smooth skin
from scipy.ndimage import distance_transform_edt as _edt, gaussian_filter as _gf
_i=_edt(_h,return_indices=True)[1]; _Q=Zf[_i[0],_i[1]]; _Q=np.where(_h,_Q,Zf)
for _ in range(400): _Q=np.where(_h,_gf(_Q,2.5),Zf)
Zf=_Q
def dep(x,y): return Zf[int((86-y)*S),int((x+15)*S)]
P=lambda x,y,dz=0:(x,y,dep(x,y)+dz)
EC=np.array([5.425,70.1,10.11]); ER=4.2; em=lambda s:EC*[s,1,1]
ring=np.array([(3.12,69.9),(3.2,70.8),(3.5,71.7),(4.05,72.45),(4.85,73.0),(5.85,73.25),(6.9,73.1),(7.9,72.6),(8.75,71.8),(9.2,70.9),(9.33,70.0),(9.1,69.0),(8.4,68.15),(7.4,67.5),(6.3,67.2),(5.2,67.35),(4.2,67.9),(3.5,68.7),(3.2,69.3)]); NU=10
def on(xy,s,r): 
    dx=xy[0]-EC[0]; dy=xy[1]-EC[1]; h=np.hypot(dx,dy); h2=min(h,.985*r); return np.array([s*xy[0],xy[1],EC[2]+np.sqrt(r*r-h2*h2)])
def loops(fs):
    E=Counter()
    for t in fs:
        t=list(dict.fromkeys(t))
        for a,b in zip(t,t[1:]+t[:1]): E[(min(a,b),max(a,b))]+=1
    adj={}
    for (a,b),c in E.items():
        if c==1: adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    out=[]; seen=set()
    for s in adj:
        if s in seen: continue
        L=[s]; seen.add(s)
        while True:
            n=[x for x in adj[L[-1]] if x not in seen]
            if not n: break
            L.append(n[0]); seen.add(n[0])
        out.append(L)
    return out
Ls=loops(q[:9230]); eyeL=[l for l in Ls if len(l)==42]; border=[l for l in Ls if len(l)==204][0]
def resample(poly,n):
    poly=np.asarray(poly,float); c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(poly,axis=0),axis=1))]; return np.c_[np.interp(n*c[-1],c,poly[:,0]),np.interp(n*c[-1],c,poly[:,1])]
src=[];dst=[];hard=[]
def add(i,p): src.append(i); dst.append(p)
margin={}
for l in eyeL:
    s=np.sign(v[l][:,0].mean()); X=v[l]*[s,1,1]; a=int(np.argmin(X[:,0])); b=int(np.argmax(X[:,0])); L=np.roll(l,-a); X=np.roll(X,-a,0); b=(b-a)%42
    if X[1:b,1].mean()<X[b+1:,1].mean(): L=np.r_[L[:1],L[1:][::-1]]; X=np.r_[X[:1],X[1:][::-1]]; b=(42-b)%42
    for idx,poly in ((range(0,b+1),ring[:NU+1]),(range(b,43),np.r_[ring[NU:],ring[:1]])):
        idx=[k%42 for k in idx]; c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X[idx],axis=0),axis=1))]; c/=c[-1]
        for k,xy in zip(idx,resample(poly,c)):
            if L[k] not in src: add(L[k],on(xy,s,ER+.03))
    margin[s]=(L,b)
nm=len(src)
LM=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]
T={27:(0,70.4),28:(0,68.7),29:(0,67.3),30:(0,66.1),33:(0,64.65),8:(0,56.6),51:(0,62.8),57:(0,60.95)}
sym={2:(13.2,64),3:(12.4,61.5),4:(10.4,59.4),5:(7.8,57.9),6:(5.2,57.0),7:(2.6,56.7),17:(8.9,74.9),18:(7.6,75.7),19:(6.2,75.95),20:(4.6,75.95),21:(3.1,75.7),31:(1.75,65.0),32:(.8,64.75),48:(3.75,62.1),49:(2.3,62.8),50:(.85,62.9),59:(2.8,61.4),58:(1.45,61.0)}
opp={2:14,3:13,4:12,5:11,6:10,7:9,17:26,18:25,19:24,20:23,21:22,31:35,32:34,48:54,49:53,50:52,59:55,58:56,60:64,61:63,67:65}
for k,(x,y) in T.items(): add(LM[k],P(x,y))
for k,(x,y) in sym.items(): add(LM[k],P(-x,y)); add(LM[opp[k]],P(x,y))
for k,(x,y) in {60:(3.5,62.05),61:(1.5,61.98),67:(1.5,61.88)}.items(): add(LM[k],P(-x,y,-.15)); add(LM[opp[k]],P(x,y,-.15))
add(LM[62],P(0,61.95,-.15)); add(LM[66],P(0,61.85,-.15))
fr=np.arange(9409)
for x,y,X,Y in ((0,8.2,0,77.3),(0,10,0,79.2)):
    k=fr[np.argmin(np.hypot(v[fr,0]-x,v[fr,1]-y)-.05*v[fr,2])]; add(k,P(X,Y) if Y<78 else (X,Y,16.4))
src=np.array(src); dst=np.array(dst); 
# similarity then biharmonic RBF
def rbf(x,y,reg=1e-3):
    n=len(x); A=cdist(x,x)+reg*np.eye(n)*0; A-=reg*np.eye(n); B=np.c_[np.ones(n),x]; M=np.block([[A,B],[B.T,np.zeros((4,4))]]); w=np.linalg.solve(M,np.r_[y,np.zeros((4,3))]); return lambda z:cdist(z,x)@w[:n]+np.c_[np.ones(len(z)),z]@w[n:]
f0=rbf(v[src],dst,.02); V0=f0(v); print('landmark err mm',np.abs(f0(v[src])-dst).mean()*10)
# target skin
lum=col.max(1); skin=(col[:,0]>col[:,1]*1.12)&(col[:,0]>.42)&(col[:,2]>col[:,0]*.40)&(col[:,1]>col[:,2]*.95)
brow=(np.abs(co[:,0])>2.2)&(np.abs(co[:,0])<9.5)&(co[:,1]>74.4)&(co[:,1]<76.6)&(co[:,2]<16.95)
def inpoly(x,y,poly):
    r=np.zeros(len(x),bool); n=len(poly)
    for a in range(n):
        x1,y1=poly[a]; x2,y2=poly[(a+1)%n]; c=((y1>y)!=(y2>y)); r^=c&(x<(x2-x1)*(y-y1)/(y2-y1+1e-12)+x1)
    return r
eye=inpoly(np.abs(co[:,0]),co[:,1],ring)&(co[:,2]>8)
mth=((co[:,0]/6.0)**2+((co[:,1]-61.6)/1.85)**2<1)|((np.abs(co[:,0])<5.2)&(np.abs(co[:,1]-61.5)<2.6)&(co[:,2]<14.6)); reg=(co[:,1]>50)&(co[:,1]<80)&(co[:,2]>-2)&(np.abs(co[:,0])<15.5); lock=(co[:,0]>1.9)&(co[:,1]>73.9); ok=reg&(skin|brow)&~eye&~mth&~((np.abs(co[:,0])>9)&(co[:,1]>76.2))&~lock
P3=co[tri]; n=np.cross(P3[:,1]-P3[:,0],P3[:,2]-P3[:,0]); N=np.zeros_like(co); 
for k in range(3): 
    for c in range(3): N[:,c]+=np.bincount(tri[:,k],n[:,c],len(co))
N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
_m=np.where(ok&(co[:,0]<-1.5)&(co[:,1]>73.5))[0]; _n0=len(co); co=np.r_[co,co[_m]*[-1,1,1]]; N=np.r_[N,N[_m]*[-1,1,1]]; ok=np.r_[ok,np.ones(len(_m),bool)]     # a hair lock covers his left brow: mirror the right one
kt=np.where(ok)[0]; tree=cKDTree(co[kt]); print('skin verts',len(kt))
nf=11248; ff=q[:11144]; ed=np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,3]],ff[:,[3,0]]]); ed=ed[ed[:,0]!=ed[:,1]]; ed=np.unique(np.sort(ed,1),axis=0)
Lx=coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),(nf,nf)).tocsr(); L=diags(1/np.maximum(np.asarray(Lx.sum(1)).ravel(),1))@Lx; L=diags(np.ones(nf))-L
def vn(V):
    p=V[ff]; m=np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1]); o=np.zeros((nf,3))
    for k in range(4):
        for c in range(3): o[:,c]+=np.bincount(ff[:,k],m[:,c],nf)
    return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
V=V0[:nf].copy(); lw=np.zeros(nf); lt=V.copy(); keep=src<nf; lw[src[keep]]=3.; lt[src[keep]]=dst[keep]; lw[src[:nm]]=30
base=L@V0[:nf]; LtL=(L.T@L).tocsc()
for a,md in ((60,2.),(25,1.5),(10,1.),(4,.8),(1.5,.6),(.6,.5),(.3,.4)):
    for _ in range(3):
        m=vn(V); dd,j=tree.query(V,k=8); g=kt[j]; al=(N[g]*m[:,None]).sum(2); cost=dd+2*(1-al); b=np.argmin(cost,1); r=np.arange(nf); t=co[g[r,b]]; dn=N[g[r,b]]
        w=((dd[r,b]<md)&(al[r,b]>.6)).astype(float); t=V+dn*((t-V)*dn).sum(1)[:,None]     # point to plane
        A=(a*LtL+diags(w+lw+1e-4)).tocsc(); R=a*(L.T@base)+w[:,None]*t+lw[:,None]*lt+1e-4*V; V=splu(A).solve(R)
    print(a,'fit',(w[:9409]>0).mean().round(3),'dist mm',(np.abs(((co[g[r,b]]-V)*dn).sum(1))[w>0].mean()*10).round(3))
    base=L@V if a<10 else base
    lw[src[nm:][src[nm:]<nf]]*=.5
# everything else follows the correction field
sel=np.r_[src[src<nf],np.random.default_rng(0).choice(6706,500,replace=False),np.array(border)[::4]]; sel=np.unique(sel); g=rbf(V0[sel],V[sel]-V0[sel],.05)
W=V0.copy(); W[nf:]+=g(V0[nf:]); W[:nf]=V
np.savez('fit.npz',V=W,V0=V0,w=w,src=src,dst=dst,mL=margin[1][0],bL=margin[1][1],mR=margin[-1][0],bR=margin[-1][1],border=border,EC=EC,ER=ER)
def obj(p,V,fs):
    with open(p,'w') as f:
        for x in V: f.write('v %.5f %.5f %.5f\n'%tuple(x))
        for t in fs: f.write('f '+' '.join(str(x+1) for x in dict.fromkeys(t.tolist()))+'\n')
obj('fit.obj',W,q[:11144])
