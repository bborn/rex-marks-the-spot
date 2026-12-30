"""join.py : Mia's body from the snack bake + the talking face -> mia_face.bsk, mia_face_c.png, mia_face_rs.png (89 bones, 4 weights, 48 poses a second)"""
import numpy as np,struct,os,sys
from PIL import Image
S=os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','work')),'bloodshot/target/'); T=S+'s26n/'; O=T; PT=S+'s26/common/'
b=open(T+'mia.bsk','rb').read(); nv,ni,nb,npz=struct.unpack('<4I',b[:16]); DT=np.dtype([('p','<f4',3),('n','<f4',3),('t','<f4',2),('j','u1',4),('w','<f4',4)]); V_=np.frombuffer(b,DT,nv,16); I_=np.frombuffer(b,'<u4',ni,16+nv*52).reshape(-1,3); P_=np.frombuffer(b,'<f4',npz*nb*12,16+nv*52+ni*4).reshape(npz,nb,3,4)
if sys.argv[1]=='pre':       # hand the bake's own mesh and texture to tex.py
    im=np.asarray(Image.open(PT+'mia3.png').convert('RGB')); h,w=im.shape[:2]; dom=V_['j'][np.arange(nv),V_['w'].argmax(1)]; lid=np.isin(dom,(27,28)); tri=I_[~lid[I_].any(1)]; t=V_['t']; col=im[np.clip((t[:,1]*h).astype(int),0,h-1),np.clip((t[:,0]*w).astype(int),0,w-1)]/255.; print('tex',w,h,'lids dropped',lid.sum())
    c=V_['p'].astype(float); np.savez('mia_b.npz',co=c[:,[0,2,1]]*[1,-1,1],tri=tri,uv=np.c_[t[:,0],1-t[:,1]],col=col,tex=im[::-1])
else:
    from poses import *
    R0=np.load('rest_b.npz'); ids=R0['ids']; tri=R0['tri']; B=np.load('bones_raw.npz'); used=B['used']; Wt=B['Wt']; NB=Wt.shape[1]; H=2048; HT=2112; sx=lambda u:u*.5; sv=lambda v:v*H/HT
    base=V_[ids].copy(); 
    mb=np.load('mia_b.npz'); cc=mb['col'][ids]; pb=base['p']*100; skn=(cc[:,0]>.40)&(cc[:,0]>cc[:,1]*1.1)&(cc[:,1]>cc[:,2]*.95)&(pb[:,1]>78)&(pb[:,1]<102)&(pb[:,2]>1.5); jj=base['j'].copy(); wj=base['w'].copy()
    from scipy.spatial import cKDTree as KT
    dfp=KT(W[np.unique(FACE[keep])]).query(pb,distance_upper_bound=4.5)[0]; al=np.where(skn&np.isfinite(dfp),1-np.clip((np.where(np.isfinite(dfp),dfp,9)-1.6)/2.6,0,1),0.); al=al*al*(3-2*al)      # skin round the seam rides the head only: the auto-rig gave it some shoulder and hair
    for i_ in np.where(al>0)[0]:
        sl=np.where((jj[i_]==21)&(wj[i_]>0))[0]; sl=sl[0] if len(sl) else int(wj[i_].argmin()); wj[i_]*=1-al[i_]
        if jj[i_,sl]!=21: jj[i_,sl]=21; wj[i_,sl]=0
        wj[i_,sl]+=al[i_]
    base['j']=jj; base['w']=wj; print('cheek points pinned to the head',int((al>0).sum()))
    t=base['t'].copy(); base['t'][:,0]=t[:,0]*.5; base['t'][:,1]=t[:,1]*H/HT
    o=np.argsort(-Wt,1)[:,:4]; ww=np.take_along_axis(Wt,o,1); ww/=ww.sum(1,keepdims=True); pos=np.full(nv_:=len(W),-1); pos[used]=np.arange(len(used)); z=np.load('uvm_b.npz')
    qt=lambda x:(lambda q_:q_[(q_[:,1]!=q_[:,2])&(q_[:,0]!=q_[:,2])&(q_[:,0]!=q_[:,1])])(np.concatenate([x[:,[0,1,2]],x[:,[0,2,3]]]))
    parts=[(qt(FACE[keep]),None),(qt(G(13226,14034)),0),(qt(G(11144,13226)),1),(qt(G(14034,17006)),2),(qt(G(17006,21496)),3)]; VV=[base]; II=[tri]; n0=len(base)
    uvv=np.zeros((len(W),2)); fk=FACE[keep]; fu=qu[:9230][keep]; uvv[fk.ravel()]=uv[fu.ravel()]
    for f,sw in parts:
        k=np.unique(f); m=np.full(len(W),-1); m[k]=np.arange(len(k)); g=m[f]; p=W[k]/100; nn=np.zeros_like(p); fn=np.cross(p[g[:,1]]-p[g[:,0]],p[g[:,2]]-p[g[:,0]])
        for a in range(3):
            for c in range(3): nn[:,c]+=np.bincount(g[:,a],fn[:,c],len(k))
        nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-15; x=np.zeros(len(k),DT); x['p']=p; x['n']=nn; x['j']=29+o[pos[k]]; x['w']=ww[pos[k]]
        if sw is None: q_=(uvv[k]-z['lo'])/z['sp']; x['t']=np.c_[.5+.5*q_[:,0],(1-q_[:,1])*H/HT]
        else: x['t']=[(128*sw+64)/4096,(H+32)/HT]
        VV.append(x); II.append(g+n0); n0+=len(k)
    VV=np.concatenate(VV); II=np.concatenate(II).astype('<u4'); Hd=P_[:,21]; E=np.tile(np.r_[np.eye(3).ravel(),0,0,0],(npz,NB,1)); Rb=np.tile(np.eye(3),(npz,NB,1,1)); Tb=np.zeros((npz,NB,3)); ix=B['idx']; Rb[ix]=B['R'].transpose(1,0,2,3); Tb[ix]=B['T'].transpose(1,0,2)/100
    M=np.zeros((npz,NB,3,4)); M[...,:3]=np.einsum('fij,fbjk->fbik',Hd[:,:,:3],Rb); M[...,3]=np.einsum('fij,fbj->fbi',Hd[:,:,:3],Tb)+Hd[:,None,:,3]; P2=np.concatenate([P_,M],1).astype('<f4')
    # lid skin lies folded when the eye is open: give it the shading direction it needs when the eye is shut
    fk_=np.unique(FACE[keep]); a0=len(base); x=VV[a0:a0+len(fk_)]; shut=face(both(eyeBlink=1.)); mv=np.linalg.norm(shut-W,axis=1)[fk_]; m=np.full(len(W),-1); m[fk_]=np.arange(len(fk_)); g=m[FACE[keep]]; q_=shut[fk_]; fn=np.cross(q_[g[:,2]]-q_[g[:,0]],q_[g[:,3]]-q_[g[:,1]]); cn=np.zeros_like(q_)
    for a_ in range(4):
        for c_ in range(3): cn[:,c_]+=np.bincount(g[:,a_],fn[:,c_],len(q_))
    cn/=np.linalg.norm(cn,axis=1)[:,None]+1e-12; fr_=int(7.24*48); Q_=np.einsum('nk,nkij->nij',x['w'],P2[fr_][x['j']][...,:3]); Q_=np.linalg.inv(P2[fr_][21][:,:3])[None]@Q_; back=np.einsum('nji,nj->ni',Q_,cn); u_=np.clip((mv-.25)/.5,0,1)[:,None]; nn_=x['n']*(1-u_)+back*u_; nn_/=np.linalg.norm(nn_,axis=1)[:,None]+1e-12; VV['n'][a0:a0+len(fk_)]=nn_; print('verts with lid shading',int((u_>0).sum()))
    open(O+'mia_face.bsk','wb').write(struct.pack('<4I',len(VV),II.size,P2.shape[1],npz)+VV.tobytes()+II.tobytes()+P2.tobytes()); print('verts',len(VV),'tris',len(II),'bones',P2.shape[1])
    c=np.zeros((HT,4096,3),'u1'); c[:H,:H]=np.asarray(Image.open(PT+'mia3.png').convert('RGB').resize((H,H))); fa=np.asarray(Image.open('face_tex.png').convert('RGB').resize((H,H))).astype(float); fb=np.asarray(Image.open('face_tex_b.png').convert('RGB').resize((H,H))).astype(float); lit=fa.max(2)>150; gain=np.median(fb[lit],0)/np.median(fa[lit],0); print('tone gain',gain); c[:H,H:]=np.clip(fa*gain,0,255); rs0=Image.open(PT+'mia3_rs.png'); print('rs',rs0.mode,rs0.size); rs=np.asarray(rs0.convert('RGB').resize((H,H))); tt=V_['t'][ids]; pf=V_['p'][ids]; k=(pf[:,2]>.15)&(pf[:,1]>.8)&(pf[:,1]<.9); sk=np.median(rs[(tt[k,1]*H).astype(int)%H,(tt[k,0]*H).astype(int)%H],0) if k.sum()>50 else np.array([140,140,140]); print('skin rs',sk,k.sum())
    r=np.zeros_like(c); r[:H,:H]=rs; r[:H,H:]=sk; r[H:]=sk
    for i,q_ in enumerate(((196,120,98),(74,18,18),(166,72,70),(240,232,218))): c[H:,128*i:128*i+128]=q_
    Image.fromarray(c).save(O+'mia_face_c.png'); Image.fromarray(r).save(O+'mia_face_rs.png')
