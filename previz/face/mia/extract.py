"""extract.py : Mia's rest mesh and colours from the public model, for front.py and fit.py. -> mia.npz (metres, Z up, front is -Y)"""
import io,os,sys,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','..','body'))
from glb import Glb
g=Glb(os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(H,'..','..','work')),'models','mia_walking.glb')); p=g.j['meshes'][0]['primitives'][0]
P,uv=[np.array(g.acc(p['attributes'][k])).astype(float) for k in ('POSITION','TEXCOORD_0')]; tri=np.array(g.acc(p['indices'])).reshape(-1,3).astype(int)
im=np.asarray(Image.open(io.BytesIO(g.img(0))).convert('RGB')); h,w=im.shape[:2]
col=im[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]/255.
np.savez('mia.npz',co=P[:,[0,2,1]]*[1,-1,1],tri=tri,uv=np.c_[uv[:,0],1-uv[:,1]],col=col.astype('f4'),tex=im[::-1]); print('verts',len(P),'texture',w,h)
