"""Composite high-sample revised monitor and sheet surface patches into native key artwork."""
from pathlib import Path
import json,time,ctypes,sys
import numpy as np
from PIL import Image
import oidn
media,patches=map(Path,sys.argv[1:3])
dev=oidn.NewDevice()
raw=oidn.capi.RawFunctions.oidnNewDevice
lib=ctypes.CDLL(raw.__self__._name) if hasattr(raw,'__self__') else ctypes.CDLL(oidn.__dict__['__lib_oidn']._name)
lib.oidnSetDevice1i.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_int]
lib.oidnSetFilter1b.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool]
lib.oidnSetDevice1i(dev,b'numThreads',2);oidn.CommitDevice(dev)
def clean(im):
 a=np.asarray(im.convert('RGB'),dtype=np.float32)/255.0;b=np.empty_like(a)
 h,w=a.shape[:2];f=oidn.NewFilter(dev,'RT')
 for name,arr in [('color',a),('output',b)]:oidn.SetSharedFilterImage(f,name,arr,oidn.FORMAT_FLOAT3,w,h)
 lib.oidnSetFilter1b(f,b'srgb',True);oidn.CommitFilter(f);oidn.ExecuteFilter(f)
 if oidn.GetDeviceError(dev):raise RuntimeError('Surface denoise failed')
 result=Image.fromarray(np.uint8(np.clip(b*255+.5,0,255)))
 oidn.ReleaseFilter(f)
 return result
pending={'workspace','printer','spy','threshold'}
while pending:
 for name in sorted(pending):
  edit=patches/(name+'.json')
  if not edit.exists() or not (media/(name+'-960.webp')).exists():continue
  steps=json.loads(edit.read_text())
  if steps:
   master=Image.open(media/(name+'-3840.webp')).convert('RGB')
   for file,rect in steps:
    roi=clean(Image.open(patches/file).crop(rect))
    w,h=roi.size
    y,x=np.mgrid[:h,:w]
    mask=np.uint8(np.clip(np.minimum.reduce([x,y,w-1-x,h-1-y])/10,0,1)*255)
    master.paste(roi,tuple(rect[:2]),Image.fromarray(mask))
   for width in (3840,1920,960):
    im=master if width==3840 else master.resize((width,width*9//16),Image.Resampling.LANCZOS)
    dst=media/(name+'-'+str(width)+'.webp');tmp=dst.with_suffix('.corrected.webp')
    im.save(tmp,quality=94,method=3);tmp.replace(dst)
  pending.remove(name);print('Revised native surfaces',name,len(steps),flush=True)
 if pending:time.sleep(2)
