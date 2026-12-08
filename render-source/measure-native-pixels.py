"""Compare decoded camera rasters produced by the same shot with two tiling policies."""
import sys,json
from PIL import Image
import numpy as np
a,b=(np.asarray(Image.open(f).convert('RGB'),dtype=np.int16) for f in sys.argv[1:3])
d=np.abs(a-b)
print(json.dumps({'mean_absolute_channel_difference':float(np.mean(d)),'p999':float(np.percentile(d,99.9)),'max':int(d.max()),'size':[a.shape[1],a.shape[0]]}))
