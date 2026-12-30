# body.py : blink, lid, face helper values and eye direction per pose, read from the snack animation (nothing there is written to)
import os,sys; os.environ['S26OUT']='/tmp/previz_leo_body'; W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','body',''); sys.argv=['x']; src=open(W+'s26n_anim.py').read().split("if __name__=='__main__':")[0]; __file__=W+'s26n_anim.py'; sys.path.insert(0,W); sys.dont_write_bytecode=True; exec(src)
o=[]
for i,t in enumerate(TT):
    k,u=shot(t); q=LF[k](u); m=leo_rig(q); H=m[2][:3,:3]; d=[]
    for e in (15,16): f=np.linalg.inv(H)@m[e][:3,:3]@np.array([0,0,1.]); f/=np.linalg.norm(f); d+=[np.arctan2(f[0],f[2]),np.arcsin(f[1])]
    o.append([q['shut'],q.get('lid',-60*D)/D,*q.get('face',(0,0,0,0,0)),*d])
o=np.array(o); np.save('body.npy',o); print(o.shape)
for k,(a,b) in SHOTS.items(): z=o[a*48:b*48]; print(k,'lid',z[:,1].min().round(),z[:,1].max().round(),'pitch',np.degrees(z[:,8]).min().round(),np.degrees(z[:,8]).max().round(),'yaw',np.degrees(z[:,7]).min().round(),np.degrees(z[:,7]).max().round())
