import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
RES=0.05
maps={'a':(-2.05,-0.974),'c':(-0.869,-1.01)}
def load(n):
    im=np.array(Image.open(f'map_{n}.pgm')); return im, maps[n]
# common world grid
X0,Y0,X1,Y1=-2.6,-1.1,1.9,2.2
W=int(round((X1-X0)/RES)); H=int(round((Y1-Y0)/RES))
def to_world_grid(n, dx=0.0, dy=0.0, th=0.0):
    im,o=load(n); h,w=im.shape
    g=np.full((H,W),205,np.uint8)
    # for each world cell, sample source (inverse transform)
    jj,ii=np.meshgrid(np.arange(W),np.arange(H))
    xw=X0+(jj+0.5)*RES; yw=Y1-(ii+0.5)*RES
    c,s=np.cos(-th),np.sin(-th)
    xs=c*(xw-dx)-s*(yw-dy); ys=s*(xw-dx)+c*(yw-dy)
    col=np.floor((xs-o[0])/RES).astype(int); row=(h-1)-np.floor((ys-o[1])/RES).astype(int)
    ok=(col>=0)&(col<w)&(row>=0)&(row<h)
    g[ok]=im[row[ok],col[ok]]
    return g
A=to_world_grid('a')
best=None
for th in np.radians(np.arange(-6,6.1,1)):
    for dx in np.arange(-0.15,0.16,0.05):
        for dy in np.arange(-0.15,0.16,0.05):
            C=to_world_grid('c',dx,dy,th)
            occA=A==0; occC=C==0
            both_known=(A!=205)&(C!=205)
            dA=ndi.binary_dilation(occA)
            score=(occC&dA&both_known).sum()-0.5*(occC&(A==254)).sum()
            if best is None or score>best[0]: best=(score,dx,dy,th)
print('best shift dx=%.2f dy=%.2f rot=%.0f deg'%(best[1],best[2],np.degrees(best[3])))
C=to_world_grid('c',best[1],best[2],best[3])
known=(A!=205)&(C!=205)
occA=(A==0); occC=(C==0)
# classify A's occupied cells inside common known area
near=lambda m: ndi.binary_dilation(m, iterations=1)   # 5 cm tolerance
both=occA&near(occC)&known
onlyA=occA&~near(occC)&known
onlyC=occC&~near(occA)&known
# blobs
def blobs(m): 
    lab,n=ndi.label(m,structure=np.ones((3,3))); return lab,n
for name,m in [('in both',both),('only A',onlyA),('only C',onlyC)]:
    lab,n=blobs(m); sizes=ndi.sum(m,lab,range(1,n+1)) if n else []
    print(f'{name}: {int(m.sum())} cells, {n} groups, small(<=2): {sum(1 for s in sizes if s<=2)}')
# image
S=8
rgb=np.zeros((H,W,3),np.uint8)
rgb[:]=200
unknown=~known
rgb[known]=255
rgb[(A==254)&(C==205)]=235; rgb[(C==254)&(A==205)]=235
rgb[both|(occC&near(occA)&known)]=[0,0,0]
rgb[onlyA]=[230,40,40]
rgb[onlyC]=[40,110,230]
# occupied outside common area: grey-dark
rgb[(occA|occC)&~known]=[120,120,120]
img=Image.fromarray(rgb).resize((W*S,H*S),Image.NEAREST)
d=ImageDraw.Draw(img)
for xm in np.arange(-2,2,1.0):
    px=(xm-X0)/RES*S; d.line([(px,0),(px,H*S)],fill=(150,200,255))
for ym in np.arange(-1,3,1.0):
    py=(Y1-ym)/RES*S; d.line([(0,py),(W*S,py)],fill=(150,200,255))
sx,sy=(0-X0)/RES*S,(Y1-0)/RES*S
d.line([(sx-10,sy-10),(sx+10,sy+10)],fill=(0,150,0),width=4); d.line([(sx-10,sy+10),(sx+10,sy-10)],fill=(0,150,0),width=4)
d.text((sx+12,sy-6),'START (facing right)',fill=(0,120,0))
bx,by=(1.0-X0)/RES*S,(Y1-0)/RES*S
d.ellipse([bx-14,by-14,bx+14,by+14],outline=(0,150,0),width=2); d.text((bx+16,by-6),'1 m ahead',fill=(0,120,0))
pad=60
canvas=Image.new('RGB',(img.width,img.height+pad),'white'); canvas.paste(img,(0,pad))
dd=ImageDraw.Draw(canvas)
dd.text((8,8),'Map A + Map C overlaid.  BLACK = in both (real).  RED = only in A.  BLUE = only in C (noise).  Grid = 1 m.',fill='black')
dd.text((8,28),'Only the area both maps saw is compared; dark grey = seen by only one map.',fill='black')
canvas.save('compare_A_C.png')
