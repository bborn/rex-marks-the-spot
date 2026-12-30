from rig import *
def eyecol(a):
    r=np.degrees(a); o=np.ones((len(a),3))*[.86,.86,.85]; k=r<30.5; t=np.clip((r-15)/15,0,1)[:,None]; o[k]=(np.array([.05,.22,.42])*(1.4-.5*t))[k]; o[(r>28)&(r<31)]=[.01,.05,.10]; o[r<17]=[.004,.004,.005]; return o
qt=lambda x:(lambda t:t[(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])&(t[:,0]!=t[:,1])])(np.concatenate([x[:,[0,1,2]],x[:,[0,2,3]]]))
def teeth(): f=G(17006,21496); return f[np.isin(f,TOOTH).all(1)]
def pack(name,poses,looks=None):
    P=[];E=[]
    for i,w in enumerate(poses):
        P.append(face(w)); lk=looks[i] if looks is not None else (0,0); E.append([ball(s,lk)[0] for s in (1,-1)])
    _,fe,a=ball(1); z=np.load('uvm.npz'); fk=FACE[keep]; fuv=(uv[qu[:9230][keep]]-z['lo'])/z['sp']; T=np.concatenate([fk[:,[0,1,2]],fk[:,[0,2,3]]]); U=np.concatenate([fuv[:,[0,1,2]],fuv[:,[0,2,3]]]); g=np.r_[np.ones(len(fk),bool),fk[:,2]!=fk[:,3]]
    np.savez(name,P=np.array(P,'f4'),E=np.array(E,'f4'),f_face=T[g],uv_face=U[g].reshape(-1,2),f_sock=qt(G(13226,14034)),f_mouth=qt(G(11144,13226)),f_gum=qt(G(14034,17006)),f_teeth=qt(teeth()),f_eye=fe,eye_c=eyecol(a))
GRIN=both(mouthSmile=.45,grin=.9,cheekSquint=.25,mouthUpperUp=.12)|dict(jawOpen=.55)
if __name__=='__main__':
    Q=[both(grin=.45,mouthSmile=.2),both(eyeBlink=.25),both(eyeBlink=1.),both(eyeBlink=.5),dict(jawOpen=.8),dict(jawOpen=.3,mouthFunnel=.7,mouthPucker=.4)|both(browInnerUp=.8,browOuterUp=.6),both(browDown=.9,mouthFrown=.8,eyeSquint=.5,cornerDown=.7,browCross=.5),both(noseSneer=.8,mouthUpperUp=.6,browDown=.5,eyeBlink=.5,mouthStretch=.5)|dict(jawOpen=.2),both(mouthPress=.5,cornerDown=.6,browInnerUp=.9)]
    for i,w in enumerate(Q): print(i,'poke cm, n',poke(face(w)))
    pack('q.npz',Q)
