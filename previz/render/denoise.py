# denoise every fN.png in a directory into DIR/dn/ (OIDN, colour only)
import sys,os,glob,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
def sh(*a,**k): return subprocess.run(a,check=True,capture_output=True,**k).stdout
D=sys.argv[1]; os.makedirs(D+'/dn',exist_ok=True); w,h=map(int,sys.argv[2].split('x'))
def one(p):
    k=os.path.basename(p)[:-4]; a=np.frombuffer(sh('ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'),np.uint8).reshape(h,w,3)
    i,o=f'/tmp/{k}.pfm',f'/tmp/{k}.o.pfm'; open(i,'wb').write(b'PF\n%d %d\n-1.0\n'%(w,h)+(a[::-1].astype('<f4')/255).tobytes()); sh('oidnDenoise','--ldr',i,'--srgb','-o',o)
    r=np.frombuffer(open(o,'rb').read()[-w*h*12:],'<f4').reshape(h,w,3)[::-1]; sh('ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-',f'{D}/dn/f{int(k[1:]):04d}.png',input=(np.clip(r,0,1)*255+.5).astype(np.uint8).tobytes()); os.remove(i); os.remove(o)
with ThreadPoolExecutor(3) as e: list(e.map(one,sorted(glob.glob(D+'/f*.png'))))
