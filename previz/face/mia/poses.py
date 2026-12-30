from rig import *
def eyecol(a):
    r=np.degrees(a); o=np.ones((len(a),3))*[.86,.86,.85]; iris=np.array([.20,.075,.022]); k=r<30.5; t=np.clip((r-15)/15,0,1)[:,None]; o[k]=(iris*(1.5-.5*t)+np.array([.10,.04,.0])*(1-t))[k]; o[(r>28)&(r<31)]=[.035,.014,.008]; o[r<19]=[.004,.003,.003]; return o
def pack(name,poses,looks=None):
    P=[];E=[]
    for i,w in enumerate(poses):
        P.append(face(w)); lk=looks[i] if looks is not None else (0,0); E.append([ball(s,lk)[0] for s in (1,-1)])
    _,fe,a=ball(1); z=np.load('uvm.npz'); fk=FACE[keep]; fuv=(uv[qu[:9230][keep]]-z['lo'])/z['sp']; T=np.concatenate([fk[:,[0,1,2]],fk[:,[0,2,3]]]); U=np.concatenate([fuv[:,[0,1,2]],fuv[:,[0,2,3]]]); g=np.r_[np.ones(len(fk),bool),fk[:,2]!=fk[:,3]]
    qt=lambda x:(lambda t:t[(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])])(np.concatenate([x[:,[0,1,2]],x[:,[0,2,3]]]))
    P=np.array(P); P[:,:,:]=P; b=ds<.6; n=None
    np.savez(name,P=P.astype('f4'),E=np.array(E,'f4'),f_face=T[g],uv_face=U[g].reshape(-1,2),f_sock=qt(G(13226,14034)),f_mouth=qt(G(11144,13226)),f_gum=qt(G(14034,17006)),f_teeth=qt(G(17006,21496)),f_eye=fe[:,[0,1,2,3]],eye_c=eyecol(a))
if __name__=='__main__':
    Q=[{},both(eyeBlink=.5),both(eyeBlink=1.),both(mouthSmile=.9,cheekSquint=.6)|dict(jawOpen=.25)|both(mouthUpperUp=.3),dict(jawOpen=.8),dict(jawOpen=.35,mouthFunnel=.8,mouthPucker=.4)|both(browInnerUp=.8,browOuterUp=.6,eyeBlink=-.08),both(browDown=.9,mouthFrown=.8,eyeSquint=.5),both(noseSneer=.8,mouthUpperUp=.6,browDown=.5,eyeBlink=.35)|dict(mouthLeft=.3)]
    for i,w in enumerate(Q): print(i,'poke cm, n',poke(face(w)))
    pack('q.npz',Q,[(0,0)]*8)
