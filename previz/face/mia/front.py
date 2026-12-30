import numpy as np
from PIL import Image,ImageDraw
d=np.load('mia.npz'); co,tri,col=d['co'],d['tri'],d['col']
S=5000; x0,x1,z0,z1=-.13,.13,.78,1.03; W=int((x1-x0)*S); H=int((z1-z0)*S)
f=tri[(co[tri][:,:,1].mean(1)<-.0)&(np.abs(co[tri][:,:,0]).max(1)<.13)&(co[tri][:,:,2].min(1)>z0)&(co[tri][:,:,2].max(1)<z1)]
P=co[f]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
Z=np.full((H,W),9.); C=np.zeros((H,W,3)); G=np.zeros((H,W,3)); K=5
for a in range(K+1):
  for b in range(K+1-a):
    q=np.array([a,b,K-a-b])/K; p=(P*q[None,:,None]).sum(1); c=(col[f]*q[None,:,None]).sum(1); X=((p[:,0]-x0)*S).astype(int).clip(0,W-1); Y=((z1-p[:,2])*S).astype(int).clip(0,H-1)
    o=np.argsort(-p[:,1]); X,Y,p,c,nn=X[o],Y[o],p[o],c[o],n[o]; k=p[:,1]<=Z[Y,X]; Z[Y[k],X[k]]=p[k,1]; C[Y[k],X[k]]=c[k]; G[Y[k],X[k]]=(nn[k]*.5+.5)
np.savez('front.npz',Z=Z,C=C,G=G,x0=x0,z1=z1,S=S)
o=Image.fromarray((np.concatenate([C,G],1).clip(0,1)*255).astype('u1')); D=ImageDraw.Draw(o)
for off in (0,W):
  for i in range(-12,13,2):
    X=off+(i/100-x0)*S; D.line([(X,0),(X,H)],fill=(0,0,255)); D.text((X+2,2),str(i),fill=(255,255,0))
  for i in range(78,103,2):
    Y=(z1-i/100)*S; D.line([(off,Y),(off+W,Y)],fill=(0,0,255)); D.text((off+2,Y),str(i),fill=(255,255,0))
o.save('front.jpg'); print(W,H)
