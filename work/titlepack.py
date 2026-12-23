from build import *
from PIL import Image
from collections import Counter
import math
def packtitle(packed):
 # Import the two layers from the generated lettering straight into MD 4bpp tile data.
 logo=Image.open(D.parent/'release/artwork/Aerobiz-RU.png').convert('RGB')
 assert logo.size==(2005,784)
 top=[(3,28,133,0),(33,0,100,2),(77,33,151,4),(118,74,210,6),(252,250,255,7),(212,33,0,9),(247,68,0,10),(250,110,24,11),(182,164,218,14)]
 low=[(3,28,133,0),(35,1,100,0),(77,33,151,0),(175,48,68,8),(247,68,0,10),(250,110,24,11),(255,245,0,12),(255,255,137,13),(252,250,255,15)]
 def pixel(X,Y,upper):
  if not (0<=X<208 and 0<=Y<92):return 0
  xx=round((X+0.5)*1840/208+53.5);yy=round((Y+0.5)*720/88+33.5)
  r,g,b=logo.getpixel((xx,yy))
  if (yy>=451 and r>120)==upper:return 0
  return min(((x-r)**2+(y-g)**2+(z-b)**2,idx) for x,y,z,idx in (top if upper else low))[1]
 pool={bytes(32):0}
 for m,h,dx,dy,isTop in [(0x760a6,8,0,0,True),(0x76246,6,8,48,False)]:
  for i in range(26*h):
   tile=bytes.fromhex(''.join('%x'%pixel(dx+i%26*8+u,dy+i//26*8+v,isTop) for v in range(8) for u in range(8)))
   if tile not in pool:
    k=77+len(pool);pool[tile]=k
    packed[k*32:k*32+32]=tile
   put(m+i*2,word(0x4400+pool[tile]))
  print('title:',len(pool),max(pool.values()))
 assert max(pool.values())<399
 return packed
