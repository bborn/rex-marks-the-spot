import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
from PIL import Image
I=np.load('ict.npz'); v,q,qu,uv,S,names=[I[k] for k in ('v','q','qu','uv','S','names')]; names=list(names); F=np.load('fit.npz'); W=F['V']; EC,ER=F['EC'],float(F['ER'])
_d=np.load('leo.npz'); co,tri,col,X0=_d['co'],_d['tri'],_d['col'],float(_d['X0'])
G=lambda a,b:q[a:b]; FACE=G(0,9230); nv=len(v)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
TY,TZ=62.35,15.55     # middle of the two front teeth (their lower edge sits just behind the closed lip line)
# ---- mouth insides: one similarity for teeth, gums, tongue so nothing shears
from numpy.linalg import svd
lipk=[5711,5533,6216,6470,5517,5966,5702,6207]; sc=(W[6207]-W[5702])[0]/(v[6207]-v[5702])[0]; ms=.62*sc
a=v[[5533,5517]].mean(0); b=W[[5533,5517]].mean(0); 
for x,y in ((14062,17039),(17039,21451)): W[x:y]=(v[x:y]-a)*[ms,ms,ms*.95]+b+[0,-.12,-1.2]
# ---- iron out the pinches the wrap leaves at the mouth corners and under the nose
_e=np.concatenate([q[:14062][:,[0,1]],q[:14062][:,[1,2]],q[:14062][:,[2,3]],q[:14062][:,[3,0]]]); _e=_e[(_e[:,0]!=_e[:,1])&(_e.max(1)<14062)]; _A=coo_matrix((np.ones(2*len(_e)),(np.r_[_e[:,0],_e[:,1]],np.r_[_e[:,1],_e[:,0]])),(len(v),len(v))).tocsr(); _A.data[:]=1; _d=np.asarray(_A.sum(1)).ravel(); _M0=diags(1/np.maximum(_d,1))@_A
_ax=np.abs(W[:,0]); _cs=np.exp(-((_ax-4.1)/1.05)**2-((W[:,1]-62.2)/1.15)**2)*(W[:,2]>9); _ns=np.exp(-((_ax-1.2)/1.1)**2-((W[:,1]-64.75)/.55)**2)*(W[:,2]>12); _sm=np.clip(1.6*np.maximum(_cs,_ns),0,1)*(_d>0); _sm[14062:]=0; _sm=_sm[:,None]
for _ in range(60): W=W*(1-.6*_sm)+.6*_sm*(_M0@W)
_lb0=np.intersect1d(np.unique(q[11144:13226]),np.unique(q[:9230])); _ms=np.setdiff1d(np.unique(q[11144:13226]),_lb0); _dm=cKDTree(v[_lb0]).query(v[_ms])[0]; W[_ms,2]-=.55*ss(0,.45,_dm)*(W[_ms,2]>12); W[_ms,0]*=1-.14*ss(2.0,3.4,np.abs(W[_ms,0]))*ss(0,.35,_dm)      # lining kept behind the lips
# ---- his gap teeth: the kit's two middle upper teeth, made big and set apart; all the others are left out
from scipy.sparse.csgraph import connected_components as _cc
_tq=q[17006:21496]; _te=np.concatenate([_tq[:,[0,1]],_tq[:,[1,2]],_tq[:,[2,3]]]); _lab=_cc(coo_matrix((np.ones(len(_te)),(_te[:,0],_te[:,1])),(len(v),len(v))),directed=False)[1]
_cand=[]
for _l in np.unique(_lab[17039:19247]):
    _k=np.where(_lab==_l)[0]; _c=v[_k].mean(0); _cand.append((abs(_c[0]),-_c[2],_l,len(_k),_c))
_cand.sort(key=lambda z:z[0]); TOOTH=[]
for _z in _cand[:2]:
    _k=np.where(_lab==_z[2])[0]; _s=np.sign(_z[4][0]); _lo,_hi=v[_k].min(0),v[_k].max(0); _u=(v[_k]-(_lo+_hi)/2)/(_hi-_lo); _u/=(np.abs(2*_u)**5).sum(1,keepdims=True)**.2+1e-9; W[_k]=_u*[1.62,1.9,.8]+[_s*1.14,TY,TZ]; TOOTH+=_k.tolist()
TOOTH=np.array(TOOTH); 
if __name__=='__main__': print('teeth pieces',[(z[3],z[4].round(2).tolist()) for z in _cand[:4]],'of',len(_cand))
# ---- local linear map for the shape deltas
t=cKDTree(v[:14062]); _,nb=t.query(v[:14062],k=40); A=v[nb]-v[nb].mean(1,keepdims=True); B=W[nb]-W[nb].mean(1,keepdims=True)
J=np.einsum('nij,nik->njk',B,A)@np.linalg.inv(np.einsum('nij,nik->njk',A,A)+.05*np.eye(3)); _,n2=t.query(v[:14062],k=60); J=J[n2].mean(1)
# round the mouth the grin was closed by hand and the small-scale map can turn inside out: use a map taken over a wide area there
_sk=np.arange(0,9409,7); _t3=cKDTree(v[_sk]); _,_nw=_t3.query(v[:14062],k=260); _nw=_sk[_nw]; A=v[_nw]-v[_nw].mean(1,keepdims=True); B=W[_nw]-W[_nw].mean(1,keepdims=True); Jw=np.einsum('nij,nik->njk',B,A)@np.linalg.inv(np.einsum('nij,nik->njk',A,A)+.5*np.eye(3))
_lb=np.intersect1d(np.unique(q[11144:13226]),np.unique(q[:9230])); _dl=cKDTree(v[_lb]).query(v[:14062])[0]; _wm=np.clip((3.2-_dl)/1.7,0,1); _wm[9409:]=np.where(v[9409:14062,1]<0,1,_wm[9409:]); _wm=np.maximum(_wm,np.clip((.6-np.linalg.det(J))/.4,0,1)*(v[:14062,1]<1)); _wm=(_wm*_wm*(3-2*_wm))[:,None,None]; J=J*(1-_wm)+Jw*_wm
if __name__=='__main__': print('map at the mouth',Jw[_lb].mean(0).round(2).tolist(),'inside-out points left',int((np.linalg.det(J[:9409])<0).sum()))
D=np.zeros((len(names),nv,3)); D[:,:14062]=np.einsum('njk,snk->snj',J,S[:,:14062]); D[:,14062:21451]=S[:,14062:21451]*ms
_j=names.index('jawOpen'); _ll=[5517,6461,5957]; _lt=np.arange(20263,20435); tk=np.linalg.norm(D[_j][_ll].mean(0))/np.linalg.norm(D[_j][_lt].mean(0)); print('lip/teeth jaw travel',tk,D[_j][_ll].mean(0),D[_j][_lt].mean(0)); D[:,14062:21451]*=min(tk,1.6)*.95*.82; print('lip z',W[[0,5518,5533,966]],'teeth front',W[_lt].max(0))
# ---- patch on the face and its soft edge
c=W[FACE]; keep=(c[...,2].min(1)>2.0)&(c[...,1].max(1)<79.4)&(c[...,1].min(1)>54.0)&(np.abs(c[...,0]).max(1)<12.9)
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
_g0=g; D*=tap[None,:,None]
# even out creases the stretch puts into the shapes, away from lips and lid edges
_e=np.concatenate([FACE[:,[0,1]],FACE[:,[1,2]],FACE[:,[2,3]],FACE[:,[3,0]]]); _e=_e[_e[:,0]!=_e[:,1]]; _A=coo_matrix((np.ones(2*len(_e)),(np.r_[_e[:,0],_e[:,1]],np.r_[_e[:,1],_e[:,0]])),(nv,nv)).tocsr(); _A.data[:]=1; _d=np.asarray(_A.sum(1)).ravel(); _M=diags(1/np.maximum(_d,1))@_A
_lp=dijkstra(g,indices=np.intersect1d(mo,np.unique(FACE)),min_only=True); _s=(ss(.5,2.2,np.where(np.isfinite(_lp),_lp,0))*(_d>0))[:,None]; _c0=((1-_s[:,0])*(_d>0)*(np.linalg.norm(W-EC,axis=1)>6.2)*(np.linalg.norm(W-EC*[-1,1,1],axis=1)>6.2))[:,None]
for _i in range(len(D)):
    for _ in range(8): D[_i]=D[_i]*(1-.35*_c0)+.35*_c0*(_M@D[_i])
    for _ in range(25): D[_i]=D[_i]*(1-.7*_s)+.7*_s*(_M@D[_i])
_ch=(ss(1.6,3.6,np.where(np.isfinite(_lp),_lp,0))*(W[:,1]<62)*(_d>0))[:,None]; _i=names.index('jawOpen')
for _ in range(160): D[_i]=D[_i]*(1-.7*_ch)+.7*_ch*(_M@D[_i])      # rounder chin when the jaw drops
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
    g=np.exp(-((P[:,0]-3.9)/2.3)**2-((P[:,1]-75.5)/1.35)**2)*fz*tap; _new.append(np.c_[-.35*_s*g,-1.35*g,.12*g])
    r2_=((P[:,0]-3.75)/2.2)**2+((P[:,1]-61.9)/1.9)**2; g=np.exp(-r2_)*(P[:,2]>9)*(np.arange(nv)<14062)*tap; g[14062:]=0; _new.append(np.c_[-.15*_s*g,-1.35*g,-.10*g])
for _s in (1,-1):       # his grin: corners up and out, cheeks lifted, lower lip a U
    P=W*[_s,1,1]; fr=(P[:,2]>9)*(np.arange(nv)<14062)*tap
    g=np.exp(-((P[:,0]-3.7)/1.9)**2-((P[:,1]-62.1)/1.7)**2)*fr; ck=np.exp(-((P[:,0]-6.6)/2.4)**2-((P[:,1]-63.6)/2.2)**2)*fr; _new.append(np.c_[_s*(.75*g+.15*ck),1.15*g+.55*ck,-.45*g+.30*ck])
D=np.concatenate([D,np.array(_new)]); D[names.index('jawOpen')][:14062]*=.82; names+=['browCross_L','cornerDown_L','browCross_R','cornerDown_R','grin_L','grin_R']
# ---- blink: slide lids round the eyeball
def curve(loop,b,s):
    P=(W[loop]-EC*[s,1,1])*[s,1,1]; ph=np.arctan2(P[:,1],P[:,2]); up=np.arange(0,b+1); lo=np.r_[np.arange(b,42),0]
    def f(k): o=k[np.argsort(P[k,0])]; return P[o,0],ph[o],P[o,1]
    return f(up),f(lo)
CV={1:curve(F['mL'],int(F['bL']),1),-1:curve(F['mR'],int(F['bR']),-1)}
_f=np.arange(9409); _p=(W[_f]-EC); _k=_f[(W[_f,0]>1.5)&(W[_f,0]<13)&(W[_f,1]>70.5)&(W[_f,1]<76.3)&(W[_f,2]>5)]
_t2=cKDTree(W[_k][:,:2])
def browphi(x,yb):
    _,j=_t2.query(np.c_[x+EC[0],yb+EC[1]],k=4); return np.arctan2(yb,W[_k][j][...,2].mean(1)-EC[2])
D[names.index('browDown_L')]*=.5; D[names.index('browCross_L')]*=.45     # the hair lock is modelled onto this brow: pulled far down it opens a hole
SK=np.zeros(nv,bool); SK[:9409]=True; SO=np.zeros(nv,bool); SO[np.unique(G(13226,14034))]=True; SO[:9409]=False
from scipy.sparse.linalg import spsolve as _sps
BR=lambda x:np.interp(np.abs(x),[2.6,4,6,7.5,8.9,10.2],[74.75,74.75,74.8,74.65,74.2,72.8])
UP={};TT={}
for _s,_l,_b in ((1,F['mL'],int(F['bL'])),(-1,F['mR'],int(F['bR']))):      # 0 at the upper lid edge, 1 under the brow, measured along the skin
    _c1,_c2=v[_l[0]],v[_l[_b]]; _u=np.zeros(nv,bool); _x=v[:9409]; _u[:9409]=(_x[:,1]>_c1[1]+(_x[:,0]-_c1[0])*(_c2[1]-_c1[1])/(_c2[0]-_c1[0]))&(_x[:,0]*_s>0); _u[_l[:_b+1]]=True; _u[_l[_b+1:]]=False
    _reg=np.where(_u&(_d>0)&(np.linalg.norm(W-EC*[_s,1,1],axis=1)<10))[0]; _far=(W[_reg,1]>BR(W[_reg,0])-.15)|(np.linalg.norm(W[_reg]-EC*[_s,1,1],axis=1)>8.5)|(W[_reg,0]*_s<.9)|(W[_reg,0]*_s>11.6); _ed=np.isin(_reg,_l); _free=~_far&~_ed; _LL=(diags(np.ones(nv))-_M).tocsr()[_reg][:,_reg]; _val=np.where(_ed,0.,1.); _h=_val.copy(); _h[_free]=_sps(_LL[_free][:,_free].tocsc(),-_LL[_free][:,~_free]@_val[~_free]); _t=np.ones(nv); _t[_reg]=np.clip(_h,0,1); UP[_s]=_u; TT[_s]=_t
def lids(V,s,shut,meet=.30):
    """shut 0..1 (small negative opens wider)"""
    if abs(shut)<1e-5: return V
    C=EC*[s,1,1]; k=np.where((SK|SO)&(np.linalg.norm(W-C,axis=1)<9)&(W[:,0]*s>0)&(W[:,2]>4.5))[0]; P=(W[k]-C)*[s,1,1]; x=P[:,0]; r=np.hypot(P[:,1],P[:,2]); ph=np.arctan2(P[:,1],P[:,2])
    (ux,up,uy),(lx,lo,ly_)=CV[s]; x0,x1=max(ux[0],lx[0]),min(ux[-1],lx[-1]); xc=np.clip(x,x0,x1); u=np.interp(xc,ux,up); l=np.interp(xc,lx,lo); m=l+meet*(u-l); fx=1-ss(0,1.5,np.maximum(x0-x,x-x1))
    yb=np.interp(np.abs(x+EC[0]),[2.6,4,6,7.5,8.9,10.2],[74.75,74.75,74.8,74.65,74.2,72.8])-EC[1]; yu=np.interp(xc,ux,uy); tt=np.where(SK[k],TT[s][k],(P[:,1]-yu)/np.maximum(yb-.15-yu,.3)); hd=.3;  yl=np.interp(xc,lx,ly_); hi=np.where(SK[k],UP[s][k],ph>=u); lo_=np.where(SK[k],~UP[s][k],ph<=l); a=np.where(hi,0,np.where(ph>=(u+l)/2,1,0)); b=np.where(lo_,1-ss(0,1.1,yl-P[:,1]),np.where(ph<(u+l)/2,1,0))
    lin=np.where(hi,np.clip(1-(tt-hd)/(1-hd),0,1),a); a=lin
    dp=(a*(m-u)+b*(m-l))*fx*shut; n=ph+dp; mv=ss(0,.12,np.abs(dp))
    if shut>0:      # upper lid skin is laid out evenly between the brow and the lid edge, so its fold cannot hang over the seam
        wf=ss(0,.30,shut)*fx*(hi&SK[k])*(tt<1); pb=browphi(x,yb-.15); eg=u+(m-.10-u)*shut; n=n*(1-wf)+(eg+np.clip(tt,0,1)**.85*(pb-eg))*wf; mv=np.maximum(mv,wf)
    q_=np.sqrt(np.maximum((ER+.10)**2-x*x,0)); sk=SK[k]; thin=ER+.34+.22*np.maximum(r-ER,0); lowr=np.minimum(np.maximum(r,ER+.17),ER+.17+.20*np.maximum(r-ER,0)); fl=lo_*(1-ss(.3,1.3,yl-P[:,1]))*fx*np.clip(shut,0,1)*(P[:,1]<0); flat=(ss(0,.30,shut)*fx if shut>0 else 0*mv)*hi*(1-ss(.35,1.,tt)); r2=np.where(sk,np.maximum(np.where(P[:,1]<0,r*(1-fl)+lowr*fl,r*(1-flat)+thin*flat),q_*mv+r*(1-mv)*0),np.minimum(r,q_-.0))
    N=np.c_[x,r2*np.sin(n),r2*np.cos(n)]; o=V.copy(); o[k]+=(N-P)*[s,1,1]*tap[k,None]
    z=k[sk&(tt>.02)&(tt<.86)&hi&(x>x0-2)&(x<x1+2)]; z=np.setdiff1d(z,hole); Mz=_M[z]; e=np.clip(abs(shut)*1.5,0,1)
    e=np.clip(abs(shut)*1.5,0,1); z2=k[sk&lo_&(fl>.12)&(x>x0-1)&(x<x1+1)]; z2=np.setdiff1d(z2,hole); M2=_M[z2]
    for _ in range(24): o[z2]=(1-.6*e)*o[z2]+.6*e*(M2@o); y_=o[z2]-C; ry=np.linalg.norm(y_,axis=1); o[z2]=C+y_*(np.maximum(ry,ER+.17)/ry)[:,None]
    for _ in range(34):
        o[z]=(1-.6*e)*o[z]+.6*e*(Mz@o); y_=o[z]-C; ry=np.linalg.norm(y_,axis=1); o[z]=C+y_*(np.maximum(ry,ER+.10)/ry)[:,None]
    return o
LIDN={}
for _s,_l in ((1,F['mL']),(-1,F['mR'])):
    _dd=dijkstra(_g0,indices=_l,min_only=True); LIDN[_s]=np.where(np.isfinite(_dd),1-ss(.4,2.0,_dd),0)*(np.arange(nv)<9409)
    _so=np.where(SO&(W[:,0]*_s>0))[0]; LIDN[_s][_so]=1
def out(V):
    """keep every bit of lid skin clear of the eyeball: a hair at the edge, more just behind it, so the ball never shows below the lid line"""
    for s in (1,-1):
        C=EC*[s,1,1]; k=np.where(SK&(np.linalg.norm(V-C,axis=1)<ER+.20)&(V[:,2]>7))[0]; P=V[k]-C; r=np.linalg.norm(P,axis=1); g=np.where(np.isin(k,hole),.07,np.where(UP[s][k],.17,.16)); n=np.maximum(r,ER+g); V[k]=C+P/r[:,None]*n[:,None]
    return V
def face(w):
    V=W.copy()
    for n,x in w.items():
        if n in names and not n.startswith('eyeBlink'): V+=x*D[names.index(n)]
    for s,k in ((1,'_L'),(-1,'_R')):
        b=float(np.clip(w.get('eyeBlink'+k,0),0,1))
        if b>0: V=V-(V-W)*(ss(.15,.9,b)*LIDN[s])[:,None]      # squint and brow shapes must not pull the shut lids apart
        V=lids(V,s,w.get('eyeBlink'+k,0))
    return tuck(out(V))
def both(**w): return {k+s:x for k,x in w.items() for s in ('_L','_R')}
# ---- eyeballs: own spheres, iris painted by angle
def ball(s,look=(0,0),n=72):
    th=np.linspace(0,np.pi,n); ph=np.linspace(0,2*np.pi,2*n,endpoint=False); T_,P_=np.meshgrid(th,ph,indexing='ij'); X=np.stack([np.sin(T_)*np.cos(P_),np.sin(T_)*np.sin(P_),np.cos(T_)],-1).reshape(-1,3); a=T_.ravel()
    i=np.arange(n-1)[:,None]*2*n; j=np.arange(2*n)[None]; f=np.stack([i+j,i+2*n+j,i+2*n+(j+1)%(2*n),i+(j+1)%(2*n)],-1).reshape(-1,4)
    y,p=look; Ry=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); Rx=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]]); return (X@(Ry@Rx).T)*(ER-.02)+EC*[s,1,1],f,a
_fk=FACE[keep]; _c=W[_fk].mean(1); CH=_fk[((_c[:,1]<60.95)|(_c[:,1]>62.9)|(np.abs(_c[:,0])>3.2))&(np.abs(_c[:,0])<9)&(_c[:,1]<65)&(_c[:,1]>55.5)&(_c[:,2]>7)&(np.cross(W[_fk[:,2]]-W[_fk[:,0]],W[_fk[:,3]]-W[_fk[:,1]])[:,2]>0)]
def signed(V,k):
    c=V[CH].mean(1); n=np.cross(V[CH[:,2]]-V[CH[:,0]],V[CH[:,3]]-V[CH[:,1]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; d_,j=cKDTree(c).query(V[k]); return ((V[k]-c[j])*n[j]).sum(1),d_,n[j]
def poke(V):
    """how far teeth or gums stick out through chin, cheek or upper lip skin, in cm (0 = clean)"""
    _ks=np.r_[np.arange(14062,17039),TOOTH]; x,d_,_=signed(V,_ks); x=np.where(d_<1.0,x,-9); poke.where=(W[_ks[int(x.argmax())]].round(1),V[_ks[int(x.argmax())]].round(1),float(d_[x.argmax()])); return round(float(max(0,x.max())),3),int((x>0).sum())
MS=np.setdiff1d(mo,np.unique(FACE))
_cn={1:_lb0[np.argmax(W[_lb0,0])],-1:_lb0[np.argmin(W[_lb0,0])]}
def tuck(V):
    x,d_,n=signed(V,MS); k=(x>-.38)&(d_<1.4); V[MS[k]]-=n[k]*(x[k]+.38)[:,None]
    for s in (1,-1):      # lining never reaches past the corner of the lips
        c=V[_cn[s]]; k=MS[(V[MS,0]*s>c[0]*s-.3)&(V[MS,2]>5)]; ov=V[k,0]*s-(c[0]*s-.3); V[k,0]-=s*ov; V[k,2]=np.minimum(V[k,2],c[2]-.45-.6*np.minimum(ov,1))
    return V
if __name__=='__main__':
    print('patch faces',keep.sum(),'lip scale',sc,'border',len(bd)); np.savez('rig.npz',D=D.astype('f4'),W=W,tap=tap,keep=keep,ds=ds)
