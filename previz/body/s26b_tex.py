# the shirt's back carries a red blotch from the sculpt's texture: paint it plain green
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s26_rig import *
from PIL import Image
from scipy.ndimage import binary_dilation,gaussian_filter
D_=os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work')),'bloodshot/target/')
p,n,uv,j,w,i=L['body']; im=np.asarray(Image.open(D_+'s26/common/leo3.png').convert('RGB')).astype(float); T=i.reshape(-1,3); c=p[T].mean(1); T=T[(c[:,1]>.32)&(c[:,1]<.51)&(c[:,2]<-.03)&(abs(c[:,0]-X0)<.10)]
m=np.zeros(im.shape[:2],bool); K=14
for a in range(K+1):
    for b in range(K+1-a): U=(uv[T]*(np.array([K-a-b,a,b])/K)[None,:,None]).sum(1); m[np.clip((U[:,1]*2048).astype(int),0,2047),np.clip((U[:,0]*2048).astype(int),0,2047)]=True
m=binary_dilation(m,iterations=2); r,g,b=im.transpose(2,0,1); green=(g>r*1.25)&(g>b*1.25); bad=m&~green&~((r>150)&(g>r*.55)&(g<r*.85)&(b>r*.35)); med=np.median(im[m&green],0); bad=binary_dilation(bad,iterations=5)&m; print('shirt back texels',m.sum(),'repainted',bad.sum(),med)
im[bad]=med; Image.fromarray(im.astype('u1')).save(D_+'s26v2/leo3.png')
