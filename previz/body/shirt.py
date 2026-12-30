"""shirt.py : paints out the skin-coloured flecks on the back of Leo's shirt. target/s26v2/leo3.png -> target/s26n/leo4.png"""
import os,numpy as np
from PIL import Image,ImageFilter
T=os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work')),'bloodshot/target/')
im=Image.open(T+'s26v2/leo3.png').convert('RGB'); bx=(100,840,250,980)
A=np.asarray(im.crop(bx)).astype(float); r,g,b=A[...,0],A[...,1],A[...,2]; bad=r>g*.75
D=np.asarray(Image.fromarray((bad*255).astype('u1')).filter(ImageFilter.MaxFilter(11)))>0
O=A.copy(); O[D]=np.median(A[~D],0)
for _ in range(400):
    m=(np.roll(O,1,0)+np.roll(O,-1,0)+np.roll(O,1,1)+np.roll(O,-1,1))/4; O[D]=m[D]
im.paste(Image.fromarray(O.round().astype('u1')),bx[:2]); os.makedirs(T+'s26n',exist_ok=True); im.save(T+'s26n/leo4.png'); print('repainted',D.sum())
