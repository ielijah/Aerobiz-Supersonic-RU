from build import *
from gfx import unpack
from maps import tilemap
from titlepack import packtitle
masks=json.loads((D/'v3/md.json').read_text('utf8'))
def menu(g):
 for y0,name,bg in [(8,'top','9'),(24,'bottom','a')]:
  g.fill(40,y0,112,16,bg)
  data=masks[name]
  for y,line in enumerate(data):
   x0=40+(112-len(line))//2
   assert x0>=40 and y<15
   g.rows[y0+1+y][x0:x0+len(line)]=list(line.replace('0',bg))
def title(Grid):
 src,order=tilemap(0xb64f0,0x400,0x76066,16,2)
 original=Grid(src,16,order)
 packed=bytearray(src)
 label=Grid(src[21*32:48*32],27)
 for y,line in enumerate(masks['licence']):
  label.rows[y][:79]=list('0'*5+line+'0'*(74-len(line)))
 packed[21*32:48*32]=b''.join(label.tiles())
 packtitle(packed)
 press=Grid(bytes(40*32),20)
 for y,line in enumerate(masks['press']):
  press.rows[y][:86]=list(line)
  press.rows[y][92:]=original.rows[y][60:]
 tiles=press.tiles()
 assert len(tiles)==40
 assert all(int.from_bytes(rom[p:p+2],'big')<0x4400+330 for p in range(0x760a6,0x7637e,2))
 packed[330*32:370*32]=b''.join(tiles)
 put(0xbb100,b''.join(word(0x4400+330+i) for i in range(40)),True)
 # Same animation after the intro or if START skips the intro.
 for p in (0x3c91a,0x3ca26):
  assert base[p:p+20]==u32(0x76066)+hx('4878 0002 4878 0010 4878 0014 4878 0009')
  put(p,u32(0xbb100))
  put(p+10,word(20));put(p+18,word(6))
 return packed
