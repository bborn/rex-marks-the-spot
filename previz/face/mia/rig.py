import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
from PIL import Image
I=np.load('ict.npz'); v,q,qu,uv,S,names=[I[k] for k in ('v','q','qu','uv','S','names')]; names=list(names); F=np.load('fit.npz'); W=F['V']; EC,ER=F['EC'],float(F['ER'])
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'fit.py')).read().split('# target skin')[0].split("Ls=loops")[0].split('F=np.load')[0].split("d['col']")[0]+"d['col']")   # co, tri, col in cm
G=lambda a,b:q[a:b]; FACE=G(0,9230); nv=len(v)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---- mouth insides: one similarity for teeth, gums, tongue so nothing shears
from numpy.linalg import svd
lipk=[5711,5533,6216,6470,5517,5966,5702,6207]; sc=(W[6207]-W[5702])[0]/(v[6207]-v[5702])[0]; ms=.62*sc
a=v[[5533,5517]].mean(0); b=W[[5533,5517]].mean(0); 
for x,y in ((14062,17039),(17039,21451)): W[x:y]=(v[x:y]-a)*[ms,ms,ms*.95]+b+[0,-.12,-1.2]
# ---- local linear map for the shape deltas
t=cKDTree(v[:14062]); _,nb=t.query(v[:14062],k=40); A=v[nb]-v[nb].mean(1,keepdims=True); B=W[nb]-W[nb].mean(1,keepdims=True)
J=np.einsum('nij,nik->njk',B,A)@np.linalg.inv(np.einsum('nij,nik->njk',A,A)+.05*np.eye(3)); _,n2=t.query(v[:14062],k=60); J=J[n2].mean(1)
D=np.zeros((len(names),nv,3)); D[:,:14062]=np.einsum('njk,snk->snj',J,S[:,:14062]); D[:,14062:21451]=S[:,14062:21451]*ms
_j=names.index('jawOpen'); _ll=[5517,6461,5957]; _lt=np.arange(20263,20435); tk=np.linalg.norm(D[_j][_ll].mean(0))/np.linalg.norm(D[_j][_lt].mean(0)); print('lip/teeth jaw travel',tk,D[_j][_ll].mean(0),D[_j][_lt].mean(0)); D[:,14062:21451]*=min(tk,1.6)*.95; print('lip z',W[[0,5518,5533,966]],'teeth front',W[_lt].max(0))
# ---- patch on the face and its soft edge
c=W[FACE]; keep=(c[...,2].min(1)>5.0)&(c[...,1].max(1)<101.8)&(c[...,1].min(1)>78.0)&(np.abs(c[...,0]).max(1)<12.6)
from collections import Counter
def border(fs):
    E=Counter(); 
    for t_ in fs.tolist():
        t_=list(dict.fromkeys(t_)); 
        for x,y in zip(t_,t_[1:]+t_[:1]): E[(min(x,y),max(x,y))]+=1
    return np.unique([e for e,k in E.items() if k==1])
bd=border(FACE[keep]); hole=np.r_[F['mL'],F['mR']]; mo=np.unique(G(11144,13226)); bd=np.setdiff1d(bd,np.r_[hole,mo])
e=np.concatenate([FACE[keep][:,[0,1]],FACE[keep][:,[1,2]],FACE[keep][:,[2,3]],FACE[keep][:,[3,0]]]); e=e[e[:,0]!=e[:,1]]; g=coo_matrix((np.linalg.norm(W[e[:,0]]-W[e[:,1]],axis=1),(e[:,0],e[:,1])),(nv,nv)).tocsr()
g=g.maximum(g.T); ds=dijkstra(g,indices=bd,min_only=True); ds[~np.isfinite(ds)]=99; tap=ss(1.5,4.2,ds)
D*=tap[None,:,None]
# even out creases the stretch puts into the shapes, away from lips and lid edges
_e=np.concatenate([FACE[:,[0,1]],FACE[:,[1,2]],FACE[:,[2,3]],FACE[:,[3,0]]]); _e=_e[_e[:,0]!=_e[:,1]]; _A=coo_matrix((np.ones(2*len(_e)),(np.r_[_e[:,0],_e[:,1]],np.r_[_e[:,1],_e[:,0]])),(nv,nv)).tocsr(); _A.data[:]=1; _d=np.asarray(_A.sum(1)).ravel(); _M=diags(1/np.maximum(_d,1))@_A
_lp=dijkstra(g,indices=np.intersect1d(mo,np.unique(FACE)),min_only=True); _s=(ss(.5,2.2,np.where(np.isfinite(_lp),_lp,0))*(_d>0))[:,None]; _c0=((1-_s[:,0])*(_d>0)*(np.linalg.norm(W-EC,axis=1)>7)*(np.linalg.norm(W-EC*[-1,1,1],axis=1)>7))[:,None]
for _i in range(len(D)):
    for _ in range(8): D[_i]=D[_i]*(1-.35*_c0)+.35*_c0*(_M@D[_i])
    for _ in range(25): D[_i]=D[_i]*(1-.7*_s)+.7*_s*(_M@D[_i])
D*=ss(1.5,2.8,ds)[None,:,None]      # the smoothing above must not move the seam
# stylised faces need bigger moves than the scanned ones the kit came from: peak travel in cm
_goal=dict(browDown=1.25,browInnerUp=1.35,browOuterUp=1.2,mouthFrown=1.15,mouthPucker=1.5,mouthFunnel=1.25,noseSneer=.75,mouthUpperUp=.95,mouthLowerDown=.95,mouthPress=.55,cheekSquint=.6)
for _i,_n in enumerate(names):
    _b=_n.replace('_L','').replace('_R','')
    if _b in _goal:
        _m=np.linalg.norm(D[_i][:9409],axis=1).max(); D[_i][:14062]*=np.clip(_goal[_b]/_m,1,3.5)
        if __name__=='__main__': print(_n,'peak cm',_m.round(2),'->',np.linalg.norm(D[_i][:9409],axis=1).max().round(2))
# ---- two shapes of her own: crossed brows (inner ends down and in) and mouth corners pulled down
_new=[]
for _s in (1,-1):
    P=W*[_s,1,1]; fz=(np.arange(nv)<9409)
    g=np.exp(-((P[:,0]-4.6)/2.3)**2-((P[:,1]-98.7)/1.35)**2)*fz*tap; _new.append(np.c_[-.35*_s*g,-1.35*g,.12*g])
    r2_=((P[:,0]-4.0)/2.3)**2+((P[:,1]-84.9)/1.9)**2; g=np.exp(-r2_)*(P[:,2]>14)*(np.arange(nv)<14062)*tap; g[14062:]=0; _new.append(np.c_[-.15*_s*g,-1.35*g,-.10*g])
D=np.concatenate([D,np.array(_new)]); names+=['browCross_L','cornerDown_L','browCross_R','cornerDown_R']
# ---- blink: slide lids round the eyeball
def curve(loop,b,s):
    P=(W[loop]-EC*[s,1,1])*[s,1,1]; ph=np.arctan2(P[:,1],P[:,2]); up=np.arange(0,b+1); lo=np.r_[np.arange(b,42),0]
    def f(k): o=k[np.argsort(P[k,0])]; return P[o,0],ph[o],P[o,1]
    return f(up),f(lo)
CV={1:curve(F['mL'],int(F['bL']),1),-1:curve(F['mR'],int(F['bR']),-1)}
_f=np.arange(9409); _p=(W[_f]-EC); _k=_f[(W[_f,0]>1.5)&(W[_f,0]<13)&(W[_f,1]>93)&(W[_f,1]<99)&(W[_f,2]>11)]
_t2=cKDTree(W[_k][:,:2])
def browphi(x,yb):
    _,j=_t2.query(np.c_[x+EC[0],yb+EC[1]],k=4); return np.arctan2(yb,W[_k][j][...,2].mean(1)-EC[2])
SK=np.zeros(nv,bool); SK[:9409]=True; SO=np.zeros(nv,bool); SO[np.unique(G(13226,14034))]=True; SO[:9409]=False
def lids(V,s,shut,meet=.16):
    """shut 0..1 (small negative opens wider)"""
    if abs(shut)<1e-5: return V
    C=EC*[s,1,1]; k=np.where((SK|SO)&(np.linalg.norm(W-C,axis=1)<9)&(W[:,0]*s>0)&(W[:,2]>10))[0]; P=(W[k]-C)*[s,1,1]; x=P[:,0]; r=np.hypot(P[:,1],P[:,2]); ph=np.arctan2(P[:,1],P[:,2])
    (ux,up,uy),(lx,lo,_)=CV[s]; x0,x1=max(ux[0],lx[0]),min(ux[-1],lx[-1]); xc=np.clip(x,x0,x1); u=np.interp(xc,ux,up); l=np.interp(xc,lx,lo); m=l+meet*(u-l); fx=1-ss(0,1.0,np.maximum(x0-x,x-x1))
    yb=np.interp(np.abs(x+EC[0]),[3,5.6,7.4,9.2,10.6,12],[96.6,97.1,97.1,96.5,95.8,94.5])-EC[1]; yu=np.interp(xc,ux,uy); tt=(P[:,1]-yu)/np.maximum(yb-.15-yu,.3); hd=.3;  a=np.where(ph>=u,1.-(tt>1),np.where(ph>=(u+l)/2,1,0)); b=np.where(ph<=l,1-ss(0,.45,l-ph),np.where(ph<(u+l)/2,1,0))
    lin=np.where(ph>=u,np.clip(1-(tt-hd)/(1-hd),0,1),a); a=lin
    dp=(a*(m-u)+b*(m-l))*fx*shut; n=ph+dp; mv=ss(0,.12,np.abs(dp)); q_=np.sqrt(np.maximum((ER+.10)**2-x*x,0)); sk=SK[k]; r2=np.where(sk,np.maximum(r,q_*mv+r*(1-mv)),np.minimum(r,q_-.0))
    N=np.c_[x,r2*np.sin(n),r2*np.cos(n)]; o=V.copy(); o[k]+=(N-P)*[s,1,1]*tap[k,None]
    z=k[sk&(tt>.02)&(tt<.97)&(ph>u)&(x>x0-1)&(x<x1+1)]; z=np.setdiff1d(z,hole); Mz=_M[z]; e=np.clip(abs(shut)*1.5,0,1)
    for _ in range(14):
        o[z]=(1-.6*e)*o[z]+.6*e*(Mz@o); y_=o[z]-C; ry=np.linalg.norm(y_,axis=1); o[z]=C+y_*(np.maximum(ry,ER+.10)/ry)[:,None]
    return o
def out(V):
    """keep every bit of lid skin clear of the eyeball: a hair at the edge, more just behind it, so the ball never shows below the lid line"""
    for s in (1,-1):
        C=EC*[s,1,1]; k=np.where(SK&(np.linalg.norm(V-C,axis=1)<ER+.20)&(V[:,2]>13))[0]; P=V[k]-C; r=np.linalg.norm(P,axis=1); g=np.where(np.isin(k,hole),.07,.17); n=np.maximum(r,ER+g); V[k]=C+P/r[:,None]*n[:,None]
    return V
def face(w):
    V=W.copy()
    for n,x in w.items():
        if n in names and not n.startswith('eyeBlink'): V+=x*D[names.index(n)]
    for s,k in ((1,'_L'),(-1,'_R')): V=lids(V,s,w.get('eyeBlink'+k,0))
    return tuck(out(V))
def both(**w): return {k+s:x for k,x in w.items() for s in ('_L','_R')}
# ---- eyeballs: own spheres, iris painted by angle
def ball(s,look=(0,0),n=72):
    th=np.linspace(0,np.pi,n); ph=np.linspace(0,2*np.pi,2*n,endpoint=False); T_,P_=np.meshgrid(th,ph,indexing='ij'); X=np.stack([np.sin(T_)*np.cos(P_),np.sin(T_)*np.sin(P_),np.cos(T_)],-1).reshape(-1,3); a=T_.ravel()
    i=np.arange(n-1)[:,None]*2*n; j=np.arange(2*n)[None]; f=np.stack([i+j,i+2*n+j,i+2*n+(j+1)%(2*n),i+(j+1)%(2*n)],-1).reshape(-1,4)
    y,p=look; Ry=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); Rx=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]]); return (X@(Ry@Rx).T)*(ER-.02)+EC*[s,1,1],f,a
_fk=FACE[keep]; _c=W[_fk].mean(1); CH=_fk[((_c[:,1]<83.5)|(_c[:,1]>85.75)|(np.abs(_c[:,0])>3.3))&(np.abs(_c[:,0])<9)&(_c[:,1]<88)&(_c[:,1]>78)&(_c[:,2]>12)&(np.cross(W[_fk[:,2]]-W[_fk[:,0]],W[_fk[:,3]]-W[_fk[:,1]])[:,2]>0)]
def signed(V,k):
    c=V[CH].mean(1); n=np.cross(V[CH[:,2]]-V[CH[:,0]],V[CH[:,3]]-V[CH[:,1]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; d_,j=cKDTree(c).query(V[k]); return ((V[k]-c[j])*n[j]).sum(1),d_,n[j]
def poke(V):
    """how far teeth or gums stick out through chin, cheek or upper lip skin, in cm (0 = clean)"""
    x,d_,_=signed(V,np.arange(14062,21451)); x=np.where(d_<1.0,x,-9); poke.where=(W[14062+int(x.argmax())].round(1),V[14062+int(x.argmax())].round(1),float(d_[x.argmax()])); return round(float(max(0,x.max())),3),int((x>0).sum())
MS=np.setdiff1d(mo,np.unique(FACE))
def tuck(V):
    x,d_,n=signed(V,MS); k=(x>-.38)&(d_<1.4); V[MS[k]]-=n[k]*(x[k]+.38)[:,None]; return V
if __name__=='__main__':
    print('patch faces',keep.sum(),'lip scale',sc,'border',len(bd)); np.savez('rig.npz',D=D.astype('f4'),W=W,tap=tap,keep=keep,ds=ds)
