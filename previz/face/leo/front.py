import numpy as np,struct,os
from PIL import Image,ImageDraw
T=os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','work')),'bloodshot/target/')+'s26n/'
DT=np.dtype([('p','<f4',3),('n','<f4',3),('t','<f4',2),('j','u1',4),('w','<f4',4)])
b=open(T+'leo.bsk','rb').read(); nv,ni,nb,npz=struct.unpack('<4I',b[:16]); V=np.frombuffer(b,DT,nv,16); I=np.frombuffer(b,'<u4',ni,16+nv*52).reshape(-1,3)
im=np.asarray(Image.open(T+'leo4.png').convert('RGB')); h,w=im.shape[:2]; dom=V['j'][np.arange(nv),V['w'].argmax(1)]; lid=np.isin(dom,(17,18)); tri=I[~lid[I].any(1)]; t=V['t']; col=im[np.clip((t[:,1]*h).astype(int),0,h-1),np.clip((t[:,0]*w).astype(int),0,w-1)]/255.
co=V['p'].astype(float)*100; X0=-2.075; co[:,0]-=X0; np.savez('leo.npz',co=co,tri=tri,col=col,X0=X0,uv=t,n=V['n']); print('tex',w,h,'verts',nv)
b=open(T+'leo_eyes.bsk','rb').read(); nv,ni,nb,_=struct.unpack('<4I',b[:16]); E=np.frombuffer(b,DT,nv,16); p=E['p']*100
for k in (0,1):
    q=p[E['j'][:,0]==k].astype(float); A=np.c_[2*q,np.ones(len(q))]; s=np.linalg.lstsq(A,(q**2).sum(1),rcond=None)[0]; print('eye',k,(s[:3]-[X0,0,0]).round(3),'r',np.sqrt(s[3]+(s[:3]**2).sum()).round(3))
L=V['p'][lid]*100-[X0,0,0]; print('lid x',L.min(0),L.max(0))
S=36; x0,x1,y0,y1=-15,15,50,86; W=int((x1-x0)*S); H=int((y1-y0)*S)
f=tri[(co[tri][:,:,2].mean(1)>0)&(np.abs(co[tri][:,:,0]).max(1)<15)&(co[tri][:,:,1].min(1)>y0)&(co[tri][:,:,1].max(1)<y1)]; P=co[f]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
Z=np.full((H,W),-99.); C=np.zeros((H,W,3)); G=np.zeros((H,W,3)); K=8
for a in range(K+1):
  for b_ in range(K+1-a):
    q=np.array([a,b_,K-a-b_])/K; p=(P*q[None,:,None]).sum(1); c=(col[f]*q[None,:,None]).sum(1); X=((p[:,0]-x0)*S).astype(int).clip(0,W-1); Y=((y1-p[:,1])*S).astype(int).clip(0,H-1); o=np.argsort(p[:,2]); X,Y,p,c,nn=X[o],Y[o],p[o],c[o],n[o]; k=p[:,2]>=Z[Y,X]; Z[Y[k],X[k]]=p[k,2]; C[Y[k],X[k]]=c[k]; G[Y[k],X[k]]=(nn[k]*.5+.5)
np.savez('front.npz',Z=Z,C=C,x0=x0,y1=y1,S=S)
G=np.repeat((G@[.35,.45,.2])[...,None],3,2)*1.1
o=Image.fromarray((np.concatenate([C,G],1).clip(0,1)*255).astype('u1')); D=ImageDraw.Draw(o)
for off in (0,W):
  for i in range(-14,15,2): X=off+(i-x0)*S; D.line([(X,0),(X,H)],fill=(0,0,255)); D.text((X+2,2),str(i),fill=(255,255,0))
  for i in range(50,86,2): Y=(y1-i)*S; D.line([(off,Y),(off+W,Y)],fill=(0,0,255)); D.text((off+2,Y),str(i),fill=(255,255,0))
o.save('front.jpg'); print(W,H)
