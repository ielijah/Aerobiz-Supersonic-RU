from source import *
from PIL import Image,ImageDraw
def swap(x):
 b=bytearray(x);b[0::2]=x[1::2];b[1::2]=x[0::2];return bytes(b)
def vram(st):return swap((D/(st+'.state')).read_bytes()[74789:74789+65536])
def sheet(v,name,lo=0,hi=0x600,cols=32,scale=2):
 n=hi-lo
 img=Image.new("RGB",(cols*8+32,(n+cols-1)//cols*8))
 draw=ImageDraw.Draw(img)
 for i in range(lo,hi):
  tile=v[i*32:i*32+32].hex()
  x=(i-lo)%cols*8+32;y=(i-lo)//cols*8
  if x==32:draw.text((0,y-3),f'{i:03x}',fill='white')
  for j,c in enumerate(tile):
   idx=int(c,16)
   img.putpixel((x+(j%8),y+j//8),[(0,0,0),(44,35,111),(66,66,156),(88,110,220),(160,160,230),(199,199,254),(225,255,255),(255,255,255),(230,40,120),(192,0,0),(255,141,56),(255,187,115),(202,74,132),(60,177,88),(177,194,88),(235,215,120)][idx])
 img.resize((img.width*scale,img.height*scale),0).save(D/(name+'.png'))
if __name__=='__main__':
 for st in sys.argv[1:]:sheet(vram(st),'v'+st)
