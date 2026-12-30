import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from glb import *
def qm(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def slerp(a,b,u):
    d=float(a@b)
    if d<0: b=-b; d=-d
    if d>.9995: r=a+(b-a)*u; return r/np.linalg.norm(r)
    t=np.arccos(d); return (np.sin((1-u)*t)*a+np.sin(u*t)*b)/np.sin(t)
class Skel:
    def __init__(s,g):
        s.g=g; s.N=g.j['nodes']; s.par={c:i for i,n in enumerate(s.N) for c in n.get('children',[])}
        a=g.j['animations'][0]; s.ch={}
        for c in a['channels']:
            sm=a['samplers'][c['sampler']]; s.ch[(c['target']['node'],c['target']['path'])]=(g.acc(sm['input']).astype('f8'),g.acc(sm['output']).astype('f8'))
        s.t0=min(v[0][0] for v in s.ch.values()); s.t1=max(v[0][-1] for v in s.ch.values()); s.T=s.t1-s.t0
        s.name={n.get('name'):i for i,n in enumerate(s.N)}
        sk=g.j['skins'][0]; s.joints=sk['joints']; s.ibm=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype('f8')
    def val(s,n,p,t,d):
        if (n,p) not in s.ch: return np.array(s.N[n].get(p,d),'f8')
        T,V=s.ch[(n,p)]; i=int(np.clip(np.searchsorted(T,t,'right')-1,0,len(T)-2)) if len(T)>1 else 0
        if len(T)==1: return V[0]
        u=np.clip((t-T[i])/(T[i+1]-T[i]),0,1)
        return slerp(V[i],V[i+1],u) if p=='rotation' else V[i]*(1-u)+V[i+1]*u
    def globals(s,t,extra=None,loop=True):
        if loop: t=s.t0+((t)%s.T)
        G={}
        def rec(n,P):
            L=np.eye(4); L[:3,:3]=qm(s.val(n,'rotation',t,[0,0,0,1]))*s.val(n,'scale',t,[1,1,1]); L[:3,3]=s.val(n,'translation',t,[0,0,0])
            if 'matrix' in s.N[n]: L=np.array(s.N[n]['matrix']).reshape(4,4).T
            G[n]=P@L
            if extra and n in extra: G[n]=extra[n](G[n])
            for c in s.N[n].get('children',[]): rec(c,G[n])
        for r in s.g.j['scenes'][s.g.j.get('scene',0)]['nodes']: rec(r,np.eye(4))
        return G
    def mats(s,G): return np.array([G[j]@s.ibm[i] for i,j in enumerate(s.joints)])
