"""Build all responsive tiers from each independently traced 3840 × 2160 camera exposure.
A single native-resolution Open Image Denoise filter retains consistent tile overlap and
bounds memory internally; smaller candidates are reduced only after filtering the master.
"""
from pathlib import Path
import sys,ctypes,time,json
import numpy as np
from PIL import Image
import oidn
rawpath,out=map(Path,sys.argv[1:3]); names=set(range(1,241))
if len(sys.argv)>3:names={int(v) for v in sys.argv[3].split(',')}
for tier in ('2160','1080','540'): (out/tier).mkdir(parents=True,exist_ok=True)
dev=oidn.NewDevice(); fn=oidn.capi.RawFunctions.oidnNewDevice
lib=ctypes.CDLL(fn.__self__._name) if hasattr(fn,'__self__') else ctypes.CDLL(oidn.__dict__['__lib_oidn']._name)
lib.oidnSetDevice1i.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_int]
lib.oidnSetFilter1i.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_int]
lib.oidnSetFilter1b.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool]
lib.oidnSetDevice1i(dev,b'numThreads',3);oidn.CommitDevice(dev)
W=3840;H=2160
inn=np.empty((H,W,3),dtype='float32');ext=np.empty_like(inn)
f=oidn.NewFilter(dev,'RT')
for k,arr in [('color',inn),('output',ext)]:oidn.SetSharedFilterImage(f,k,arr,oidn.FORMAT_FLOAT3,W,H)
lib.oidnSetFilter1i(f,b'maxMemoryMB',384)
lib.oidnSetFilter1b(f,b'srgb',True);oidn.CommitFilter(f)
while names:
    progressed=False
    for i in sorted(names):
        name=f'{i:04}'
        src=rawpath/(name+'.png')
        if all((out/tier/(name+'.webp')).exists() for tier in ('2160','1080','540')):
            names.remove(i);continue
        if not src.exists():continue
        start=time.monotonic()
        with Image.open(src) as im:
            assert im.size==(W,H),im.size
            inn[:]=np.asarray(im.convert('RGB'))*np.float32(1/255)
        oidn.ExecuteFilter(f)
        if oidn.GetDeviceError(dev):raise RuntimeError('Native OIDN filter failed')
        np.clip(ext,0,1,out=ext);ext*=255;ext+=.5
        img=Image.fromarray(ext.astype(np.uint8))
        for tier,q in ((2160,82),(1080,86),(540,87)):
            dest=out/str(tier)/(name+'.webp');tmp=dest.with_suffix('.part.webp')
            small=img if tier==H else img.resize((tier*16//9,tier),Image.Resampling.LANCZOS)
            small.save(tmp,quality=q,method=2);tmp.replace(dest)
        (rawpath/(name+'.done')).touch()
        names.remove(i);progressed=True
        print(name,round(time.monotonic()-start,2),'s',flush=True)
    if names and not progressed:time.sleep(1)
