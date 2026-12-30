# Builds data/dem_1848.bin/.json from the 1848 height map (data/dem_1848_heightmap.webp), registered to data/dem.bin by river-mask correlation (data/dem_1848_fit.json = score, m/px, rotation deg, offset, shape). Run from pfviewer/ with ~/.venvs/pfgis/bin/python. View with ?dem=1848
import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
SRC='data/dem_1848_heightmap.webp'
sc,s,th,(oy,ox),shape=json.load(open('data/dem_1848_fit.json'))
h=np.fromfile('data/dem.bin',dtype=np.float32).reshape(1201,1201)
g=np.array(Image.open(SRC).convert('L')).astype(np.float32)
gz=ndi.zoom(g,s/10.0,order=1); one=np.ones_like(gz)
gr=ndi.rotate(gz,th,reshape=True,order=1,cval=0); cov=ndi.rotate(one,th,reshape=True,order=1,cval=0)
G=np.zeros((1201,1201),np.float32); C=np.zeros((1201,1201),np.float32)
R,Cc=gr.shape; G[oy:oy+R,ox:ox+Cc]=gr; C[oy:oy+R,ox:ox+Cc]=cov
C=(C>0.99).astype(np.float32)
LO,HI,FLAT=-9.3,4.4,0.5
E=LO+(G/255.0)*(HI-LO)
w=ndi.gaussian_filter(ndi.binary_erosion(C>0,iterations=6).astype(np.float32),6)   # feather the edge of the map into the flat plain
out=(E*w+FLAT*(1-w)).astype(np.float32)
out.tofile('data/dem_1848.bin')
json.dump({"verts":1201,"size":12000,"refElev":231.49510334636958,"note":"1848 height map (Mike) registered to data/dem.bin by river-mask correlation: %.2f m/px, rotated %.0f deg"%(s,th)},open('data/dem_1848.json','w'))
print(out.shape,out.min(),out.max(),float(C.mean()))
# overlay check
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(16,8))
ax[0].imshow(h,cmap='gray',vmin=-8,vmax=4);ax[0].contour(G<45,levels=[0.5],colors='r',linewidths=0.6)
ax[1].imshow(out,cmap='gray',vmin=-9,vmax=4)
fig.savefig('/tmp/dem1848_overlay.png',dpi=60)
