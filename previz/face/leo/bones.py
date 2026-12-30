"""fit the face shapes to helper bones (skinning decomposition): 4 weights per vertex, one rigid 3x4 matrix per bone per frame, metres, Leo's rest space (x from the middle of his face), parent = head"""
from talk import *
import time
used=np.unique(np.concatenate([FACE[keep].ravel(),G(11144,14034).ravel(),G(14034,17006).ravel(),teeth().ravel()])); rest=W[used]
ALL=[track(i) for i in range(len(BODY))]; IDX=list(range(len(BODY)))
pick=np.arange(0,len(ALL),32); TR=[ALL[i] for i in pick]; ext=[{n:1.} for n in ('jawOpen','mouthPucker','mouthFunnel')]+[both(**{n:1.}) for n in ('browDown','browInnerUp','browOuterUp','browCross','cornerDown','mouthSmile','mouthFrown','noseSneer','mouthUpperUp','mouthLowerDown','mouthStretch','cheekSquint','grin')]+[both(eyeBlink=x) for x in (.15,.3,.45,.6,.75,.9,1)]+[track(i) for i in (700,730,758,764,1450,1454,1460,1470)]
P=np.array([face(w)[used] for w in TR+ext]); F_,N_=P.shape[:2]; NB=72
teeth_lo=(used>=19247)&(used<21451); teeth_up=(used>=17039)&(used<19247)
X=(P-rest).transpose(1,0,2).reshape(N_,-1); q0,_,vt=np.linalg.svd(X[:, :].astype('f4'),full_matrices=False); Xr=np.c_[q0[:,:20]*_[:20],rest*2.5]
# farthest-point start, then k-means on where and how each point moves
c=[int(np.argmax(np.abs(X).sum(1)))]; dm=((Xr-Xr[c[0]])**2).sum(1)
for _i in range(NB-1): c.append(int(dm.argmax())); dm=np.minimum(dm,((Xr-Xr[c[-1]])**2).sum(1))
C_=Xr[c]
for _i in range(16):
    lab=cKDTree(C_).query(Xr)[1]; C_=np.array([Xr[lab==b].mean(0) if (lab==b).any() else C_[b] for b in range(NB)])
Wt=np.zeros((N_,NB)); Wt[np.arange(N_),lab]=1
def rigid(w,Q):     # weighted Procrustes for all frames
    s_=w.sum()+1e-12; p0=(w[:,None]*rest).sum(0)/s_; q0=(w[None,:,None]*Q).sum(1)/s_; H=np.einsum('n,ni,fnj->fij',w,rest-p0,Q-q0[:,None]); H+=1e-3*np.eye(3)*s_
    U,_,Vt=np.linalg.svd(H); d_=np.sign(np.linalg.det(np.einsum('fji,fkj->fik',Vt,U))); S_=np.zeros((len(Q),3,3)); S_[:,0,0]=S_[:,1,1]=1; S_[:,2,2]=d_; R=np.einsum('fji,fjk,flk->fil',Vt,S_,U); return R,q0-np.einsum('fij,j->fi',R,p0)
R=np.zeros((NB,F_,3,3)); T_=np.zeros((NB,F_,3)); t0=time.time()
for it in range(16):
    if it==0:
        for b in range(NB): R[b],T_[b]=rigid(Wt[:,b],P)
    else:
        tot=np.einsum('nb,bfij,nj->fni',Wt,R,rest,optimize=True)+np.einsum('nb,bfi->fni',Wt,T_,optimize=True)
        for b in range(NB):
            k=np.where(Wt[:,b]>1e-4)[0]
            if len(k)<4: continue
            w=Wt[k,b]; own=np.einsum('fij,nj->fni',R[b],rest[k])+T_[b][:,None]; tgt=(P[:,k]-tot[:,k])/np.maximum(w,.08)[None,:,None]+own; sv=rest; globals()['rest']=sv[k]; R[b],T_[b]=rigid(w*w,tgt); globals()['rest']=sv
            tot[:,k]+=w[None,:,None]*(np.einsum('fij,nj->fni',R[b],rest[k])+T_[b][:,None]-own)
    A=(np.einsum('bfij,nj->nbfi',R,rest,optimize=True)+T_[None]).reshape(N_,NB,-1); Y_=P.transpose(1,0,2).reshape(N_,-1)
    e=((A-Y_[:,None])**2).sum(2); near=np.argsort(e,1)[:,:9]; near[:,4:]=np.argsort(((rest[:,None]-(Wt.T@rest/np.maximum(Wt.sum(0),1e-9)[:,None])[None])**2).sum(2),1)[:,:5]; prev=np.argsort(-Wt,1)[:,:4]; cand=np.c_[near,prev]
    a=np.take_along_axis(A,cand[:,:,None],1); m=cand.shape[1]; AA=np.einsum('nad,nbd->nab',a,a,optimize=True)+1e-3*np.eye(m); bb=np.einsum('nad,nd->na',a,Y_); dup=np.zeros((N_,m),bool)
    for q1 in range(1,m): dup[:,q1]=(cand[:,:q1]==cand[:,q1:q1+1]).any(1)
    off=dup.copy()
    for _r in range(m+2):
        K_=np.zeros((N_,m+1,m+1)); K_[:,:m,:m]=AA+1e7*np.eye(m)*off[:,None,:]; K_[:,m,:m]=K_[:,:m,m]=1; x=np.linalg.solve(K_,np.c_[bb,np.ones(N_)][...,None])[:,:m,0]; x[off]=np.inf; lo=x.argmin(1); need=(x.min(1)<0)|((~off).sum(1)>4); need&=(~off).sum(1)>1
        if not need.any(): break
        off[np.where(need)[0],lo[need]]=True
    x[off]=0; x=np.clip(x,0,None); x/=x.sum(1,keepdims=True); Wn=np.zeros_like(Wt); np.add.at(Wn,(np.arange(N_)[:,None],cand),x)
    Wt=Wn; fit=np.einsum('nb,bfij,nj->fni',Wt,R,rest,optimize=True)+np.einsum('nb,bfi->fni',Wt,T_,optimize=True); er=np.linalg.norm(fit-P,axis=2)[:len(TR)]
    print(it,'mean mm %.3f  99.9%% %.2f  max %.2f'%(er.mean()*10,np.percentile(er,99.9)*10,er.max()*10),round(time.time()-t0,1),flush=True)
    if time.time()-t0>140: break
# all 144 frames with the weights fixed: two sweeps of bone solves, in blocks of frames
def solve(block):
    Q=np.array([face(ALL[f])[used] for f in block]); n=len(Q); R2=np.tile(np.eye(3),(NB,n,1,1)); T2=np.zeros((NB,n,3)); nr=[min(int(round(f/32)),len(TR)-1) for f in block]
    R2=R[:,nr].copy(); T2=T_[:,nr].copy(); tot=np.einsum('nb,bfij,nj->fni',Wt,R2,rest,optimize=True)+np.einsum('nb,bfi->fni',Wt,T2,optimize=True); g_=globals(); full=rest
    for _ in range(5):
        for b in range(NB):
            k=np.where(Wt[:,b]>1e-4)[0]
            if len(k)<4: continue
            w=Wt[k,b]; own=np.einsum('fij,nj->fni',R2[b],full[k])+T2[b][:,None]; tgt=(Q[:,k]-tot[:,k])/np.maximum(w,.08)[None,:,None]+own; g_['rest']=full[k]; R2[b],T2[b]=rigid(w*w,tgt); g_['rest']=full; tot[:,k]+=w[None,:,None]*(np.einsum('fij,nj->fni',R2[b],full[k])+T2[b][:,None]-own)
    return R2,T2,tot,np.linalg.norm(tot-Q,axis=2)
import multiprocessing; cx=multiprocessing.get_context('fork')
with cx.Pool(12) as p: o=p.map(solve,np.array_split(np.arange(len(ALL)),24))
RR=np.concatenate([x[0] for x in o],1); TT_=np.concatenate([x[1] for x in o],1); fit=np.concatenate([x[2] for x in o]); er=np.concatenate([x[3] for x in o]); print('all frames mean mm %.3f 99.9%% %.2f max %.2f'%(er.mean()*10,np.percentile(er,99.9)*10,er.max()*10),'(jitter: see jit.py)',np.abs(np.diff(fit-np.array([face(w)[used] for w in ALL]) if 0 else 0*fit,axis=0)).max()*10,round(time.time()-t0,1))
np.savez('bones_raw.npz',Wt=Wt.astype('f4'),R=RR.astype('f4'),T=TT_.astype('f4'),used=used,idx=np.array(IDX),fit=fit.astype('f4'))
