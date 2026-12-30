from rig import *
d=np.load('mia_b.npz'); co=d['co'][:,[0,2,1]]*[1,1,-1]*100; tri=d['tri']; col=d['col']
# bake her skin into the kit's UVs
fu=qu[:9230]; u=uv[fu]; print('uv',u.min((0,1)),u.max((0,1)))
N_=2048; X=np.zeros((N_,N_,3)); m=np.zeros((N_,N_),bool); lo=u.min((0,1)); sp=(u.max((0,1))-lo).max()*1.01; 
T=np.concatenate([np.stack([FACE[:,[0,1,2]],fu[:,[0,1,2]]],1),np.stack([FACE[:,[0,2,3]],fu[:,[0,2,3]]],1)]); K=20
for a in range(K+1):
    for b in range(K+1-a):
        w=np.array([a,b,K-a-b])/K; p=(W[T[:,0]]*w[None,:,None]).sum(1); z=((uv[T[:,1]]*w[None,:,None]).sum(1)-lo)/sp; i=(z*N_).astype(int).clip(0,N_-1); X[i[:,1],i[:,0]]=p; m[i[:,1],i[:,0]]=True
skin=(col[:,0]>col[:,1]*1.12)&(col[:,0]>.42)&(col[:,1]>col[:,2]*.95); ax=np.abs(co[:,0]); brow=(ax>2.5)&(ax<11.2)&(co[:,1]>96.0)&(co[:,1]<99.95)&(co[:,2]<22.7)
rg=np.hypot((ax-6.8)/3.75,(co[:,1]-92.5)/3.05); r3=np.minimum(np.linalg.norm(co-EC,axis=1),np.linalg.norm(co-EC*[-1,1,1],axis=1)); lash=(rg>.93)&(rg<1.2)&(co[:,1]>92.8)&(r3>ER+.02); ok=(co[:,2]>0)&(co[:,1]>76)&(co[:,1]<104)&((skin&((rg>1.06)|(co[:,2]<16)))|brow|lash)
kt=np.where(ok)[0]; t=cKDTree(co[kt]); 
from scipy.ndimage import distance_transform_edt
_,(iy,ix)=distance_transform_edt(~m,return_indices=True); dd,j=t.query(X[m],k=10,workers=8); w=1/(dd+.03)**2; w/=w.sum(1,keepdims=True); C=np.zeros((N_,N_,3)); C[m]=(col[kt][j]*w[...,None]).sum(1); 
Xm=X[m]; sx=np.abs(Xm[:,0])-EC[0]; (ux,up,uy),_=CV[1]; yu=np.interp(sx,ux,uy)+EC[1]; bb=np.interp(np.abs(Xm[:,0]),[3,5.6,7.4,9.2,10.6,12],[96.6,97.1,97.1,96.5,95.8,94.5]); tl=(Xm[:,1]-yu)/np.maximum(bb-.15-yu,.3); lidz=(sx>ux[0]-.5)&(sx<ux[-1]+.7)&(Xm[:,2]>12)&(Xm[:,1]>92.2)&(Xm[:,1]<bb+.1)
lit=(col[kt].max(1)>.55)&(rg[kt]>1.12)&(co[kt][:,1]<97.6); t3=cKDTree(co[kt][lit]); d3,j3=t3.query(Xm[lidz],k=60,workers=8); plain=col[kt][lit][j3].mean(1); dark=(1-ss(.10,.24,tl[lidz]))[:,None]*ss(-.15,.5,np.minimum(sx[lidz]-ux[0],ux[-1]+.1-sx[lidz]))[:,None]; Cm=C[m]; Cm[lidz]=plain*(1-dark)+np.array([.13,.085,.08])*dark; C[m]=Cm
bz=(np.abs(Xm[:,0])>2.4)&(np.abs(Xm[:,0])<11.8)&(Xm[:,1]>96.0)&(Xm[:,1]<100.6)&(Xm[:,2]>10); q_=Xm[bz]; bxx=np.abs(q_[:,0]); lo_=np.interp(bxx,[3.5,5,6.5,8,9.5,10.8],[98.1,97.95,97.8,97.5,97.0,96.75]); hi_=np.interp(bxx,[3.5,4.2,5,6.5,8,9.5,10.8],[98.75,99.15,99.3,99.25,98.9,98.1,97.0])
pl=(col[kt].max(1)>.55)&(co[kt][:,1]>95.8)&(co[kt][:,1]<101.5)&(rg[kt]>1.15); _,j5=cKDTree(co[kt][pl]).query(q_,k=80,workers=8); sk5=np.median(col[kt][pl][j5],1); st=.05*np.sin(q_[:,1]*34+bxx*16)+.03*np.sin(q_[:,1]*71-bxx*23); a5=ss(-.10,.12,q_[:,1]-lo_+st)*ss(-.10,.12,hi_-q_[:,1]+st)*ss(3.3,3.9,bxx)*ss(-10.9,-10.3,-bxx); Cm=C[m]; Cm[bz]=sk5*(1-a5[:,None])+np.array([.17,.115,.105])*(1+1.2*st[:,None])*a5[:,None]; C[m]=Cm
C=C[iy,ix]
Image.fromarray((C[::-1].clip(0,1)*255).astype('u1')).save('face_tex_b.png'); np.savez('uvm_b.npz',lo=lo,sp=sp)
# what is left of the original mesh: drop skin that the patch now covers
Q_=FACE[keep]; g_=(np.arange(6)+.5)/6; a_,b_=[z.ravel()[None,:,None] for z in np.meshgrid(g_,g_)]; bl=lambda A:((1-a_)*(1-b_)*A[:,0,None]+a_*(1-b_)*A[:,1,None]+a_*b_*A[:,2,None]+(1-a_)*b_*A[:,3,None]); SP=bl(W[Q_]).reshape(-1,3); SD=bl(ds[Q_][...,None]).ravel(); dd,j=cKDTree(SP).query(co,distance_upper_bound=1.8,workers=8); hit=np.isfinite(dd); inn=np.zeros(len(co),bool); inn[hit]=SD[j[hit]]>.55; deep=np.zeros(len(co),bool); deep[hit]=SD[j[hit]]>.9
eyeb=(r3<ER+.12)&(co[:,2]>12)
hairy=(col.max(1)<.42)&~(brow|(rg<1.2)); near=inn&((dd<.45)|(brow&(dd<1.7))|((rg<1.25)&(dd<1.6))|((ax<2.6)&(co[:,1]<89.5)&(co[:,1]>82)))&~(hairy&(dd>.12)); near|=eyeb; near|=inn&(ax<8.5)&(co[:,1]<96)&(co[:,1]>79)&(co[:,2]>12)
f=tri; dr=near[f].all(1)|(near[f].any(1)&(brow[f].any(1)|(rg[f].min(1)<1.2))); dr|=(deep[f]&(dd[f]<1.3)&~hairy[f]).any(1); sel=~dr; ids=np.unique(f[sel]); mp=np.zeros(len(co),int); mp[ids]=np.arange(len(ids)); np.savez('rest_b.npz',ids=ids,tri=mp[f[sel]]); print('kept',sel.sum(),'dropped',dr.sum())

k=deep&(dd<1.3)&np.isin(np.arange(len(co)),ids); print('old points left over the new face:',k.sum(),'of them hair-coloured',(k&hairy).sum(), np.percentile(co[k],[0,50,100],0).round(1).tolist() if k.any() else '')
