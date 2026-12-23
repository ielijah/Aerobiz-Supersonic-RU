"""City profile in the 28 by 6 tile map window, USA revision."""
from build import *
from gfx import unpack

def install():
 # Keep the original cursor, sprite 55 (flag) and money line. Render the
 # rest on plane A, so the existing window clear also removes the icons.
 entry=0xbb960
 data=0xbbc00
 tile=0x368
 def store(blob):
  nonlocal data
  p=data
  assert not p%2 and p+len(blob)<=0xc0000
  put(p,blob,True)
  data+=len(blob)
  return p
 def patch(p,old,new):
  assert len(old)==len(new) and rom[p:p+len(old)]==old,hex(p)
  put(p,new)
 def ptr(p):return int.from_bytes(rom[p:p+4],'big')
 def read(p):
  i=ptr(p)
  return expand(rom[i:rom.index(0,i)])
 def text(s,width,tall=False):
  assert len(s)<=width,s
  ids=[]
  for b in encode(s.ljust(width)):
   if b==32:ids.append(0x77e)
   elif b>=128:
    i=(0xb8300 if tall else 0xb8200)+2*(b-128)
    ids.append(0x8404+int.from_bytes(rom[i:i+2],'big'))
   else:ids.append(0x8000+(0x41d+b*2 if tall else 0x3e4+b))
  if tall:ids+=[n+1 if n!=0x77e else n for n in ids]
  return b''.join(map(word,ids))
 # The four labels and the four relationship symbols come from the same
 # translated tiles as the original city screen. Sprite tiles are column-major.
 labels=unpack(ptr(0xa1aec),rom)[:32*32]
 symbols=unpack(ptr(0xa1af4),rom)
 assert len(symbols)==24*32
 graphics=store(labels+symbols)
 def layout(level):
  grid=[0x77e]*(28*4)
  def block(x,y,w,first):
   for col in range(w):
    for row in range(2):grid[(y+row)*28+x-2+col]=0x8000+tile+first+col*2+row
  block(2,2,4,0)
  block(13,2,4,8)
  block(22,2,4,16)
  block(22,0,4,24)
  if level<4:block(27,0,3,32+6*level)
  else:
   dash=0x8000+0x41d+ord('-')*2
   grid[26],grid[54]=dash,dash+1
  return b''.join(map(word,grid))
 templates=store(b''.join(layout(n) for n in range(5)))
 cities=store(b''.join(text(read(0x5e680+4*i),16) for i in range(89)))
 nations=store(b''.join(text(read(0x5eb2c+4*i),16) for i in range(57)))
 population=store(b''.join(text(f'{i//10}.{i%10}М',5,True) for i in range(256)))
 numbers=store(b''.join(text(f'{i:3}',3,True) for i in range(256)))
 # Assemble one tile map on the 68000 stack. The live record at FF1298 is
 # country, population in tenths of a million, tourism, economy. Read only.
 jsr=lambda p:hx('4eb9')+u32(p)
 arg=lambda i:hx('4878')+word(i)
 code=hx('4e56 ff20 48e7 3838 7400 342e 000a 3002 e548 267c 00ff1298 d6c0')
 code+=arg(1)+arg(0x690)+arg(55)+arg(160)+arg(16)+hx('2f02')+jsr(0x883a)
 code+=arg(56)+arg(tile)+hx('4879')+u32(graphics)+jsr(0x45e6)+hx('4fef 0024')
 # During new-game base selection no diplomatic relationship exists yet.
 # Otherwise use the same company byte and lookup as the city screen.
 rel=hx('7000 1039 00ff0016 2f02 2f00')+jsr(0x9d92)+hx('508f 0240 0003')
 code+=hx('7004 2056 0ca8 0000b560 0004')+bytes([0x67,len(rel)])+rel
 # A0 = source table row, A1 = destination. DBRA copies 112 tile words.
 code+=hx('c0fc 00e0 207c')+u32(templates)+hx('d0c0 45ee ff20 224a 726f 32d8 51c9 fffc')
 def copy(src,load,stride,x,y,cols,rows=1):
  nonlocal code
  code+=hx(load)+hx('c0fc')+word(stride)+hx('207c')+u32(src)+hx('d0c0')
  for j in range(rows):
   code+=hx('43ea')+word(2*(28*(y+j)+x-2))+hx('32d8')*cols
 copy(cities,'3002',32,6,0,16)
 copy(nations,'7000 1013',32,6,1,16)
 copy(population,'7000 102b 0001',20,6,2,5,2)
 copy(numbers,'7000 102b 0003',12,18,2,3,2)
 copy(numbers,'7000 102b 0002',12,27,2,3,2)
 code+=hx('2f0a')+arg(4)+arg(28)+arg(20)+arg(2)+hx('42a7')+arg(0x1b)+jsr(0xd64)
 code+=hx('4fef 001c 4cdf 1c1c 4e5e 4e75')
 assert entry+len(code)<=graphics
 put(entry,code,True)
 # Initial selection and subsequent cursor movement in the single-city picker.
 for p,branch in [(0x8e74,'fa6e'),(0x9096,'f84c')]:
  patch(p,hx('3003 48c0 2f00 6100 '+branch),hx('2f03')+jsr(entry)+hx('4e71'))
 for p in (0x8e90,0x902a,0x90b2):
  patch(p,arg(2)+arg(13)+arg(19)+arg(4),arg(6)+arg(28)+arg(19)+arg(2))
 # The free map (A) uses a separate picker. When the user pins the first
 # endpoint, restore the standard two-city view before drawing a distance.
 patch(0x1bdc2,jsr(0x88ea),jsr(entry))
 for p,w in [(0x1bdd0,13),(0x1bf74,23),(0x1c264,25)]:
  patch(p,arg(2)+arg(w),arg(6)+arg(28))
 for p in (0x1bddc,0x1c270):patch(p,arg(4),arg(2))
 # On cancellation clear both endpoints even when the cursor is still
 # over the first city. Resetting the previous ID triggers a fresh profile.
 patch(0x1c1ec,hx('6624'),hx('6024'))
 pin=0xbbb00
 original=hx('4fef 001c 3602')
 patch(0x1c0a4,original,jump(pin))
 clear=hx('42a7')+arg(6)+arg(28)+arg(19)+arg(2)+hx('42a7')+arg(0x1a)
 code=original+clear+jsr(0xd64)+hx('4fef 001c')
 code+=arg(55)+arg(19)+hx('42a7')+arg(1)+hx('2f03')+jsr(0x88ea)
 code+=hx('4fef 0014')+jump(0x1c0aa)
 assert pin+len(code)<=graphics
 put(pin,code,True)
 # In comparison mode "%5u миль" previously wrapped into the left border.
 # Keep the fields within columns 10..29 and clear those same columns.
 for p,was,now in [(0x1d140,13,10),(0x1d152,22,20),(0x1d166,13,10),
                   (0x1be92,17,20),(0x1be9a,13,10)]:
  patch(p,arg(was),arg(now))
 # START replaces the panel with the world map. Re-evaluate the cursor
 # even if the player cancels or picks the same region without moving.
 resume=0xbbb70
 patch(0x904a,hx('4878 0002 6000 feba'),jump(resume)+hx('4e71'))
 put(resume,arg(2)+arg(14)+hx('4e94 508f 383c 00ff')+jump(0x8e4a),True)
 refresh=0xbbb90
 patch(0x1c02a,hx('6726'),hx('6702'))
 patch(0x1c052,hx('3e3c 00ff 6000 fd2c'),jump(refresh)+hx('4e71'))
 put(refresh,hx('3e3c 00ff 3d47 fffe')+jump(0x1bd84),True)
 # A pinned city is not a second destination. This also handles cancelling
 # START while the cursor is still over the pinned city.
 compare=0xbbba0
 patch(0x1be0c,hx('0c42 00ff 6754'),jump(compare))
 put(compare,hx('0c42 00ff 670a b642 6706')+jump(0x1be12)+jump(0x1be66),True)
 patch(0x1be70,arg(16)+arg(19)+arg(14),arg(14)+arg(19)+arg(16))
