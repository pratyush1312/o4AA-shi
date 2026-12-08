"""Grade Natural Earth's public-domain shaded relief and land polygons for the 3D globe."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
arg=argparse.ArgumentParser();arg.add_argument('relief');arg.add_argument('land');arg.add_argument('output');args=arg.parse_args()
out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
w,h=6144,3072
source=Image.open(args.relief).convert('RGB')
texture=source.resize((w,h),Image.Resampling.LANCZOS)
mask=Image.new('L',(w,h));draw=ImageDraw.Draw(mask)
for feature in json.load(open(args.land))['features']:
    g=feature['geometry']
    for polygon in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
        for i,ring in enumerate(polygon):
            points=[((lon+180)/360*w,(90-lat)/180*h) for lon,lat in ring]
            draw.polygon(points,fill=0 if i else 255)
small=np.array(mask.resize((w//4,h//4)))>127
shelf=distance_transform_edt(~small)
shelf_small=Image.fromarray((np.exp(-shelf/5)*255).astype('uint8'))
shelf_im=shelf_small.resize((w,h),Image.Resampling.BILINEAR)
# Work in strips to avoid unnecessary multi-gigabyte transient allocations.
result=Image.new('RGB',(w,h))
for y in range(0,h,128):
    box=(0,y,w,min(y+128,h));rgb=np.asarray(texture.crop(box)).astype('float32')/255
    lum=rgb@np.array([.25,.55,.20],dtype='float32');earth=np.asarray(mask.crop(box)).astype('float32')/255
    shelf=np.asarray(shelf_im.crop(box)).astype('float32')/255
    # Relief remains in the material under the warm limestone grade.
    land=np.clip((lum-.49)*1.45+.67,.12,1)
    land_color=np.stack([117+115*land,134+94*land,130+88*land],axis=-1)
    water=np.stack([34+40*lum+17*shelf,64+43*lum+28*shelf,93+56*lum+25*shelf],axis=-1)
    graded=land_color*earth[:,:,None]+water*(1-earth[:,:,None])
    result.paste(Image.fromarray(graded.astype('uint8')),(0,y))
result.save(out/'earth-6144.webp',quality=91,method=4)
result.resize((1536,768),Image.Resampling.LANCZOS).save(out/'earth-1536.webp',quality=90,method=4)
