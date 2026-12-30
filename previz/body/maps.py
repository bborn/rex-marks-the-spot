# pack roughness (R), skin coverage for subsurface (G). maps.py OUTDIR
import sys; import numpy as np; from PIL import Image,ImageFilter
D=sys.argv[1]
for k,ext in (('mia','png'),('leo','jpg')) if len(sys.argv)<3 else (('mia3','png'),('leo3','png')):
    a=np.asarray(Image.open(f'{D}/{k}.{ext}').convert('RGB')).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]; mx=a.max(2); mn=a.min(2); q=b/np.maximum(r,1); gr=g/np.maximum(r,1)
    skin=(r>165)&(r>g)&(g>=b*.98)&(q>(.50 if k[:3]=='leo' else .42))&(q<.85)&(gr>.45)&(gr<.86)
    if k[:3]=='mia': hair=mx<95
    else: hair=(~skin)&(r>90)&(gr>.62)&(gr<.88)&(q<.56)
    red=(r>120)&(gr<.35)&(q<.40); white=(mn>165)&(mx-mn<40)
    R=np.full(r.shape,.86); R[hair]=.50; R[red|white]=.60; R[skin]=.50
    o=np.stack([R,skin*1.,0*R],2); Image.fromarray((o*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.5)).save(f'{D}/{k}_rs.png'); print(k,skin.mean(),hair.mean())
