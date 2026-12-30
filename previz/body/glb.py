import json,struct,numpy as np
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class Glb:
    def __init__(s,path):
        d=open(path,'rb').read(); m,v,l=struct.unpack('<4sII',d[:12]); assert m==b'glTF'
        n,t=struct.unpack('<II',d[12:20]); s.j=json.loads(d[20:20+n]); o=20+n
        n,t=struct.unpack('<II',d[o:o+8]); s.b=d[o+8:o+8+n]
    def acc(s,i):
        a=s.j['accessors'][i]; bv=s.j['bufferViews'][a['bufferView']]; dt=np.dtype(CT[a['componentType']]); c=NC[a['type']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride',0); n=a['count']
        assert 'sparse' not in a
        if st and st!=dt.itemsize*c:
            r=np.lib.stride_tricks.as_strided(np.frombuffer(s.b,'u1',offset=off)[:],(n,dt.itemsize*c),(st,1)) if off+st*(n-1)+dt.itemsize*c<=len(s.b) else 1/0
            r=np.frombuffer(r.tobytes(),dt)
        else: r=np.frombuffer(s.b,dt,n*c,off)
        r=r.reshape(n,c) if c>1 else r
        if a.get('normalized'): r=r.astype('f4')/np.iinfo(dt).max
        return r
    def img(s,i):
        bv=s.j['bufferViews'][s.j['images'][i]['bufferView']]; o=bv.get('byteOffset',0); return s.b[o:o+bv['byteLength']]
