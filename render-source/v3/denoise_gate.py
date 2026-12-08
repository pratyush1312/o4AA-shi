import oidn,ctypes,numpy as np
from PIL import Image
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'qa/quality';f=p/'0095-64.png'
d=oidn.NewDevice();oidn.CommitDevice(d);a=np.asarray(Image.open(f).convert('RGB')).astype('float32')/255;b=np.empty_like(a);h,w=a.shape[:2];flt=oidn.NewFilter(d,'RT');oidn.SetSharedFilterImage(flt,'color',a,oidn.FORMAT_FLOAT3,w,h);oidn.SetSharedFilterImage(flt,'output',b,oidn.FORMAT_FLOAT3,w,h);oidn.CommitFilter(flt);oidn.ExecuteFilter(flt);Image.fromarray(np.uint8(np.clip(b*255+.5,0,255))).save(p/'0095-64-denoised.png')
