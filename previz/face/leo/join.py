"""join.py : Leo's body from the snack bake + the talking face -> leo_face.bsk, leo_face_c.png, leo_face_rs.png, leo_face_n.png (his 40 bones first and unchanged, then 72 helpers; 4 weights, 48 poses a second)"""
import numpy as np,struct,os,sys
from PIL import Image
S_=os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','work')),'bloodshot/target/'); T=S_+'s26n/'; O=T; PT=S_+'s26/common/'
if 1:
    from talk import *
    b=open(T+'leo.bsk','rb').read(); nv0,ni,nb,npz=struct.unpack('<4I',b[:16]); DT=np.dtype([('p','<f4',3),('n','<f4',3),('t','<f4',2),('j','u1',4),('w','<f4',4)]); V_=np.frombuffer(b,DT,nv0,16); P_=np.frombuffer(b,'<f4',npz*nb*12,16+nv0*52+ni*4).reshape(npz,nb,3,4)
    R0=np.load('rest_b.npz'); ids=R0['ids']; tri=R0['tri']; B=np.load('bones_raw.npz'); used=B['used']; Wt=B['Wt']; NB=Wt.shape[1]; H=2048; HT=2112
    base=V_[ids].copy(); 
    cc=col[ids]; pb=co[ids]; skn=(cc[:,0]>.40)&(cc[:,0]>cc[:,1]*1.1)&(cc[:,2]>cc[:,0]*.40)&(pb[:,1]>53)&(pb[:,1]<80)&(pb[:,2]>-1); jj=base['j'].copy(); jj[jj>=35]=2; wj=base['w'].copy()
    from scipy.spatial import cKDTree as KT
    dfp=KT(W[np.unique(FACE[keep])]).query(pb,distance_upper_bound=4.5)[0]; al=np.where(skn&np.isfinite(dfp),1-np.clip((np.where(np.isfinite(dfp),dfp,9)-1.6)/2.6,0,1),0.); al=al*al*(3-2*al)      # skin round the seam rides the head only: the auto-rig gave it some shoulder and hair
    for i_ in np.where(al>0)[0]:
        sl=np.where((jj[i_]==2)&(wj[i_]>0))[0]; sl=sl[0] if len(sl) else int(wj[i_].argmin()); wj[i_]*=1-al[i_]
        if jj[i_,sl]!=2: jj[i_,sl]=2; wj[i_,sl]=0
        wj[i_,sl]+=al[i_]
    base['j']=jj; base['w']=wj; print('cheek points pinned to the head',int((al>0).sum()))
    t=base['t'].copy(); base['t'][:,0]=t[:,0]*.5; base['t'][:,1]=t[:,1]*H/HT
    o=np.argsort(-Wt,1)[:,:4]; ww=np.take_along_axis(Wt,o,1); ww/=ww.sum(1,keepdims=True); pos=np.full(nv_:=len(W),-1); pos[used]=np.arange(len(used)); z=np.load('uvm.npz')
    qt=lambda x:(lambda q_:q_[(q_[:,1]!=q_[:,2])&(q_[:,0]!=q_[:,2])&(q_[:,0]!=q_[:,1])])(np.concatenate([x[:,[0,1,2]],x[:,[0,2,3]]]))
    parts=[(qt(FACE[keep]),None),(qt(G(13226,14034)),0),(qt(G(11144,13226)),1),(qt(G(14034,17006)),2),(qt(teeth()),3)]; VV=[base]; II=[tri]; n0=len(base)
    uvv=np.zeros((len(W),2)); fk=FACE[keep]; fu=qu[:9230][keep]; uvv[fk.ravel()]=uv[fu.ravel()]
    for f,sw in parts:
        k=np.unique(f); m=np.full(len(W),-1); m[k]=np.arange(len(k)); g=m[f]; p=(W[k]+[X0,0,0])/100; nn=np.zeros_like(p); fn=np.cross(p[g[:,1]]-p[g[:,0]],p[g[:,2]]-p[g[:,0]])
        for a in range(3):
            for c in range(3): nn[:,c]+=np.bincount(g[:,a],fn[:,c],len(k))
        nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-15; x=np.zeros(len(k),DT); x['p']=p; x['n']=nn; x['j']=40+o[pos[k]]; x['w']=ww[pos[k]]
        if sw is None: q_=(uvv[k]-z['lo'])/z['sp']; x['t']=np.c_[.5+.5*q_[:,0],(1-q_[:,1])*H/HT]
        else: x['t']=[(128*sw+64)/4096,(H+32)/HT]
        VV.append(x); II.append(g+n0); n0+=len(k)
    VV=np.concatenate(VV); II=np.concatenate(II).astype('<u4'); Hd=P_[:,2]; E=np.tile(np.r_[np.eye(3).ravel(),0,0,0],(npz,NB,1)); Rb=np.tile(np.eye(3),(npz,NB,1,1)); Tb=np.zeros((npz,NB,3)); ix=B['idx']; Rb[ix]=B['R'].transpose(1,0,2,3); Tb[ix]=B['T'].transpose(1,0,2)/100; c0=np.array([X0/100,0,0]); Tb+=c0-np.einsum('fbij,j->fbi',Rb,c0)      # helper bones were solved with x from the middle of his face
    M=np.zeros((npz,NB,3,4)); M[...,:3]=np.einsum('fij,fbjk->fbik',Hd[:,:,:3],Rb); M[...,3]=np.einsum('fij,fbj->fbi',Hd[:,:,:3],Tb)+Hd[:,None,:,3]; P2=np.concatenate([P_,M],1).astype('<f4')
    # lid skin lies folded when the eye is open: give it the shading direction it needs when the eye is shut
    fk_=np.unique(FACE[keep]); a0=len(base); x=VV[a0:a0+len(fk_)]; shut=face(both(eyeBlink=1.)); mv=np.linalg.norm(shut-W,axis=1)[fk_]; m=np.full(len(W),-1); m[fk_]=np.arange(len(fk_)); g=m[FACE[keep]]; q_=shut[fk_]; fn=np.cross(q_[g[:,2]]-q_[g[:,0]],q_[g[:,3]]-q_[g[:,1]]); cn=np.zeros_like(q_)
    for a_ in range(4):
        for c_ in range(3): cn[:,c_]+=np.bincount(g[:,a_],fn[:,c_],len(q_))
    cn/=np.linalg.norm(cn,axis=1)[:,None]+1e-12; fr_=int(BODY[:,0].argmax()); Q_=np.einsum('nk,nkij->nij',x['w'],P2[fr_][x['j']][...,:3]); Q_=np.linalg.inv(P2[fr_][2][:,:3])[None]@Q_; back=np.einsum('nji,nj->ni',Q_,cn); u_=np.clip((mv-.25)/.5,0,1)[:,None]; nn_=x['n']*(1-u_)+back*u_; nn_/=np.linalg.norm(nn_,axis=1)[:,None]+1e-12; VV['n'][a0:a0+len(fk_)]=nn_; print('verts with lid shading',int((u_>0).sum()))
    open(O+'leo_face.bsk','wb').write(struct.pack('<4I',len(VV),II.size,P2.shape[1],npz)+VV.tobytes()+II.tobytes()+P2.tobytes()); print('verts',len(VV),'tris',len(II),'bones',P2.shape[1])
    c=np.zeros((HT,4096,3),'u1'); c[:H,:H]=np.asarray(Image.open(T+'leo4.png').convert('RGB').resize((H,H))); c[:H,H:]=np.asarray(Image.open('face_tex.png').convert('RGB').resize((H,H)))
    rs=np.asarray(Image.open(PT+'leo3_rs.png').convert('RGB').resize((H,H))); tt=V_['t'][ids]; k=skn&(pb[:,2]>4); sk=np.median(rs[(tt[k,1]*H).astype(int)%H,(tt[k,0]*H).astype(int)%H],0); print('skin rs',sk,k.sum()); r=np.zeros_like(c); r[:H,:H]=rs; r[:H,H:]=sk; r[H:]=sk
    for i,q_ in enumerate(((206,124,98),(74,18,18),(166,72,70),(240,232,218))): c[H:,128*i:128*i+128]=q_
    Image.fromarray(c).save(O+'leo_face_c.png'); Image.fromarray(r).save(O+'leo_face_rs.png')
    n0=Image.open(S_+'people/leo_n.jpg').convert("RGB").resize((H,H)); n=np.zeros_like(c); n[:]=(128,128,255); n[:H,:H]=np.asarray(n0); Image.fromarray(n).save(O+"leo_face_n.png")
