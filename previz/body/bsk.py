import numpy as np,struct
def write_bsk(path,p,n,uv,j,w,idx,poses):
    """header: nv ni nb np (u32). per vertex 56 B: p3f n3f uv2f j4u8 w4f(48..) ; idx u32 ; poses f32 [np][nb][12] row major 3x4"""
    nv=len(p); w=np.asarray(w,'f8'); w=w/w.sum(1,keepdims=True); n=np.asarray(n,'f8'); l=np.linalg.norm(n,axis=1); n=np.where(l[:,None]>1e-6,n/np.maximum(l,1e-9)[:,None],[0,1,0])
    v=np.zeros(nv,np.dtype([('p','<f4',3),('n','<f4',3),('t','<f4',2),('j','u1',4),('w','<f4',4)])); assert v.itemsize==52
    v['p']=p; v['n']=n; v['t']=uv; v['j']=j; v['w']=w
    P=np.asarray(poses,'f8')[:,:,:3,:] if np.asarray(poses).ndim==4 else np.asarray(poses,'f8')[:,None,:3,:]
    idx=np.asarray(idx,'<u4').reshape(-1,3); q=np.asarray(p)[idx]; ok=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)>1e-14; idx=idx[ok]
    assert idx.max()<nv and np.isfinite(P).all()
    with open(path,'wb') as f:
        f.write(struct.pack('<4I',nv,idx.size,P.shape[1],P.shape[0])); f.write(v.tobytes()); f.write(idx.tobytes()); f.write(P.astype('<f4').tobytes())
    print(path,'verts',nv,'tris',len(idx),'bones',P.shape[1],'poses',P.shape[0],'dropped',int((~ok).sum()))
