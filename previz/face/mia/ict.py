import numpy as np,glob,os,re
def obj(p,faces=False):
    v=[];f=[];uv=[];fu=[]
    for l in open(p):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif faces and l.startswith('vt '): uv.append([float(x) for x in l.split()[1:3]])
        elif faces and l.startswith('f '):
            q=[x.split('/') for x in l.split()[1:]]; f.append([int(x[0])-1 for x in q]); fu.append([int(x[1])-1 for x in q])
    return (np.array(v),f,np.array(uv),fu) if faces else np.array(v)
K='kit/FaceXModel/'; v,f,uv,fu=obj(K+'generic_neutral_mesh.obj',True)
print(v.shape,len(f),v.min(0),v.max(0),set(map(len,f)))
q=np.array([a if len(a)==4 else a+[a[-1]] for a in f]); qu=np.array([a if len(a)==4 else a+[a[-1]] for a in fu])
import multiprocessing; Pool=multiprocessing.get_context("fork").Pool
names=[os.path.basename(x)[:-4] for x in sorted(glob.glob(K+'*.obj')) if not re.search('identity|generic',x)]
with Pool(8) as p: S=np.array(p.map(obj,[K+n+'.obj' for n in names]))-v
print(len(names),names); np.savez('ict.npz',v=v,q=q,qu=qu,uv=uv,S=S.astype('f4'),names=names)
LM=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]
for i,k in enumerate(LM): print(i,k,np.round(v[k],2))
