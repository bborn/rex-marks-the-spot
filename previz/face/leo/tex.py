"""tex.py : Leo's skin baked onto the kit's face, and what is left of his old head (rest_b.npz, face_tex.png, uvm.npz)"""
from rig import *
from rig import _lp
from scipy.ndimage import distance_transform_edt
fu=qu[:9230]; u=uv[fu]; N_=2048; X=np.zeros((N_,N_,3)); m=np.zeros((N_,N_),bool); VI=np.zeros((N_,N_),int); TV=np.ones((N_,N_)); _tv=np.minimum(TT[1],TT[-1]); lo=u.min((0,1)); sp=(u.max((0,1))-lo).max()*1.01
T=np.concatenate([np.stack([FACE[:,[0,1,2]],fu[:,[0,1,2]]],1),np.stack([FACE[:,[0,2,3]],fu[:,[0,2,3]]],1)]); K=22
for a in range(K+1):
    for b in range(K+1-a):
        w=np.array([a,b,K-a-b])/K; p=(W[T[:,0]]*w[None,:,None]).sum(1); z=((uv[T[:,1]]*w[None,:,None]).sum(1)-lo)/sp; i=(z*N_).astype(int).clip(0,N_-1); X[i[:,1],i[:,0]]=p; m[i[:,1],i[:,0]]=True; VI[i[:,1],i[:,0]]=T[:,0,int(w.argmax())]; TV[i[:,1],i[:,0]]=(_tv[T[:,0]]*w[None]).sum(1)
ax=np.abs(co[:,0]); r_,g_,b_=col.T; mir=np.zeros(len(co),bool)
skin=(r_>g_*1.12)&(r_>.55)&(b_>r_*.40)&(g_>b_*.95); rg=np.hypot((ax-6.23)/3.1,(co[:,1]-70.2)/3.05); r3=np.minimum(np.linalg.norm(co-EC,axis=1),np.linalg.norm(co-EC*[-1,1,1],axis=1))
mth=((co[:,0]/6.3)**2+((co[:,1]-61.4)/2.75)**2<1); bz0=(ax>2.0)&(ax<9.8)&(co[:,1]>74.3)&(co[:,1]<76.8)
ok=skin&(co[:,2]>-1)&(co[:,1]>52)&(co[:,1]<80)&~mth&~bz0&((rg>1.17)|(co[:,2]<7)); S0,C0=co[ok],col[ok]; 
q0=(S0[:,0]<-1)&(S0[:,1]>73.8); S0=np.r_[S0,S0[q0]*[-1,1,1]]; C0=np.r_[C0,C0[q0]]      # forehead behind the lock
t=cKDTree(S0); Xm=X[m]; dd,j=t.query(Xm,k=24,workers=8); w=1/(dd+.08)**2; w/=w.sum(1,keepdims=True); Cm=np.median(C0[j],1)*.5+(C0[j]*w[...,None]).sum(1)*.5
hz=(dd[:,0]>.35); d2,j2=t.query(Xm[hz],k=120,workers=8); w=1/(d2+.6)**2; w/=w.sum(1,keepdims=True); wide=(C0[j2]*w[...,None]).sum(1); kz=ss(.35,1.0,dd[hz,0])[:,None]; Cm[hz]=Cm[hz]*(1-kz)+wide*kz
# upper lid edge: thin warm brown line, as on the turnaround
sx=np.abs(Xm[:,0])-EC[0]; (ux,up,uy),_=CV[1]; yu=np.interp(sx,ux,uy)+EC[1]; bb=np.interp(np.abs(Xm[:,0]),[2.6,4,6,7.5,8.9,10.2],[74.75,74.75,74.8,74.65,74.2,72.8]); tl=(Xm[:,1]-yu)/np.maximum(bb-.15-yu,.3); lid=(TV[m]<.3)&(Xm[:,1]<bb)&(Xm[:,1]>67)
_ed=np.concatenate([F['mL'][:int(F['bL'])+1],F['mR'][:int(F['bR'])+1]]); _ed=np.concatenate([F['mL'][:int(F['bL'])+1],F['mR'][:int(F['bR'])+1]]); tv=TV[m][lid]; dark=(1-ss(.03,.13,tv))*ss(-.12,.30,np.minimum(sx[lid]-ux[0],ux[-1]-sx[lid])); Cm[lid]=Cm[lid]*(1-dark[:,None])+np.array([.47,.24,.18])*dark[:,None]
# brows, drawn from his own colour
bk=(ax>3)&(ax<8.6)&(co[:,1]>75.1)&(co[:,1]<76.1)&(co[:,0]<0)&(co[:,2]<16.95); bc=np.median(col[bk&(b_<r_*.45)],0); print('brow colour',bc.round(2))
bz=(np.abs(Xm[:,0])>1.8)&(np.abs(Xm[:,0])<10)&(Xm[:,1]>73.8)&(Xm[:,1]<77)&(Xm[:,2]>5); y_=Xm[bz]; x_=np.abs(y_[:,0]); L_=np.interp(x_,[2.5,4,6,7.5,8.9],[75.1,75.0,75.1,75.0,74.65]); H_=np.interp(x_,[2.5,2.9,4,6,7.5,8.5,9.15],[75.5,75.95,76.25,76.25,75.95,75.4,74.85]); st=.04*np.sin(y_[:,1]*34+x_*16)+.03*np.sin(y_[:,1]*71-x_*23); a5=ss(-.08,.10,y_[:,1]-L_+st)*ss(-.08,.10,H_-y_[:,1]+st)*ss(2.45,2.7,x_)*ss(-9.2,-8.9,-x_); Cm[bz]=Cm[bz]*(1-a5[:,None])+bc*(1+1.1*st[:,None])*a5[:,None]
# lips: a little pinker, soft edge
lp=_lp[VI[m]]; k=(1-ss(.25,.95,np.where(np.isfinite(lp),lp,9)))*ss(4.6,3.2,np.abs(Xm[:,0]))*(np.abs(Xm[:,1]-61.9)<2.2); Cm=Cm*(1-k[:,None])+Cm*np.array([.97,.80,.80])*k[:,None]
C=np.zeros((N_,N_,3)); C[m]=Cm; iy,ix=distance_transform_edt(~m,return_indices=True)[1]; C=C[iy,ix]
Image.fromarray((C[::-1].clip(0,1)*255).astype('u1')).save('face_tex.png'); np.savez('uvm.npz',lo=lo,sp=sp)
# what is left of the old head
Q_=FACE[keep]; g1=(np.arange(6)+.5)/6; a1,b1=[z.ravel()[None,:,None] for z in np.meshgrid(g1,g1)]; bl=lambda A:((1-a1)*(1-b1)*A[:,0,None]+a1*(1-b1)*A[:,1,None]+a1*b1*A[:,2,None]+(1-a1)*b1*A[:,3,None]); SP=bl(W[Q_]).reshape(-1,3); SD=bl(ds[Q_][...,None]).ravel(); dd,j=cKDTree(SP).query(co,distance_upper_bound=1.8,workers=8); hit=np.isfinite(dd); inn=np.zeros(len(co),bool); inn[hit]=SD[j[hit]]>.55; deep=np.zeros(len(co),bool); deep[hit]=SD[j[hit]]>.9
brow=bz0&(co[:,2]<16.95)&(co[:,2]>5); hairy=(((b_<r_*.47)&(co[:,1]>70.5))|((b_<r_*.40)&(co[:,1]>66))|((co[:,1]>75.4)&(co[:,2]>16.95)&(ax>1.5)))&~brow&~((rg<1.25)&(co[:,2]>6)); 
_rt=cKDTree(co[(co[:,0]<-1.5)&(co[:,1]>73.8)&(co[:,1]<77.2)&(co[:,2]>4)]); lb=(co[:,0]>1.8)&(co[:,0]<9.6)&(co[:,1]>74)&(co[:,1]<76.9)&(_rt.query(co*[-1,1,1],workers=8)[0]<.12); hairy&=~lb; brow|=lb      # the left brow under the lock is the right one mirrored
near=inn&((dd<.45)|(brow&(dd<1.2))|((rg<1.25)&(dd<1.6)))&~(hairy&(dd>.12)); near|=(r3<ER+.12)&(co[:,2]>7); near|=inn&(ax<8.5)&(co[:,1]<74.3)&(co[:,1]>58)&(co[:,2]>7)&~hairy; near|=(ax<5.6)&(np.abs(co[:,1]-61.2)<3)&(co[:,2]>5)
f=tri; dr=near[f].all(1)|(near[f].any(1)&(brow[f].any(1)|(rg[f].min(1)<1.2)))|(deep[f]&(dd[f]<np.where(co[f][:,:,1]<58,.4,1.3))&~hairy[f]).any(1); sel=~dr; ids=np.unique(f[sel]); mp=np.zeros(len(co),int); mp[ids]=np.arange(len(ids)); np.savez('rest_b.npz',ids=ids,tri=mp[f[sel]]); hd=co[f[sel]][:,:,1].min(1)>48; i2=np.unique(f[sel][hd]); mp[i2]=np.arange(len(i2)); uvo=np.load('leo.npz')['uv']; np.savez('rest.npz',p=co[i2],f=mp[f[sel][hd]],uv=np.c_[uvo[i2,0],1-uvo[i2,1]]); print('kept',sel.sum(),'dropped',dr.sum()); lf=deep&(dd<1.3)&np.isin(np.arange(len(co)),ids); print('old points left over the new face',lf.sum(),'hair',(lf&hairy).sum())
