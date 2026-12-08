"""Denoise native Cycles RGB pixels using overlapping OIDN tiles, derive smaller image candidates."""
import argparse,ctypes,json,time
from pathlib import Path
import numpy as np
from PIL import Image
import oidn
p=argparse.ArgumentParser()
p.add_argument('raw',type=Path);p.add_argument('out',type=Path)
p.add_argument('names',nargs='+')
p.add_argument('--motion',action='store_true')
a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
dev=oidn.NewDevice()
raw=oidn.capi.RawFunctions.oidnNewDevice
lib=ctypes.CDLL(raw.__self__._name) if hasattr(raw,'__self__') else ctypes.CDLL(oidn.__dict__['__lib_oidn']._name)
lib.oidnSetDevice1i.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_int]
lib.oidnSetFilter1b.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool]
lib.oidnSetDevice1i(dev,b'numThreads',2);oidn.CommitDevice(dev)
k=768;overlap=64;n=k+2*overlap
inp=np.empty((n,n,3),dtype='float32');out=np.empty_like(inp)
f=oidn.NewFilter(dev,'RT')
for name,arr in [('color',inp),('output',out)]:oidn.SetSharedFilterImage(f,name,arr,oidn.FORMAT_FLOAT3,n,n)
lib.oidnSetFilter1b(f,b'srgb',True);oidn.CommitFilter(f)
def encode(src,dest,name):
    b=np.asarray(Image.open(src).convert('RGB'));h,w=b.shape[:2]
    assert (w,h)==(3840,2160),(w,h)
    padded=np.pad(b,((overlap,overlap+k),(overlap,overlap+k),(0,0)),mode='edge')
    denoised=np.empty_like(b)
    for y in range(0,h,k):
        for x in range(0,w,k):
            inp[:]=padded[y:y+n,x:x+n]/np.float32(255.)
            oidn.ExecuteFilter(f)
            if oidn.GetDeviceError(dev):raise RuntimeError('OIDN filter failed')
            ch,cw=min(k,h-y),min(k,w-x)
            denoised[y:y+ch,x:x+cw]=np.uint8(np.clip(out[overlap:overlap+ch,overlap:overlap+cw]*255+.5,0,255))
    image=Image.fromarray(denoised)
    for target in ((3840,1920) if a.motion else (3840,1920,960)):
        dst=a.out/(name+'-'+str(target)+'.webp')
        scaled=image if target==w else image.resize((target,round(target*h/w)),Image.Resampling.LANCZOS)
        tmp=dst.with_suffix('.working.webp')
        scaled.save(tmp,quality=90 if a.motion else 94,method=3)
        tmp.replace(dst)
    print('Encoded',name,w,h,flush=True)
for name in a.names:
    src=a.raw/(name+'.png')
    while not src.exists():time.sleep(2)
    encode(src,a.out,name)
