from build import *
# All addresses below belong to the USA revision checked in source.py.
# The list cursor is sprite 0, hidden by the stock route viewer.
def install():
 origin=0xbb300
 init=0xbb340
 update=0xbb380
 leave=0xbb400
 marker=0xbb480
 regions=0xbb500
 sprites=0xbb600
 def jsr(p):return hx('4eb9')+u32(p)
 def hook(p,expect,code):
  assert len(code)==len(hx(expect)) and base[p:p+len(code)]==hx(expect)
  put(p,code)
 def routine(p,code,limit):
  assert p+len(code)<=limit
  put(p,code,True)
 # Save the hidden cursor's original attributes below the caller's saved registers.
 hook(0x14dc8,'3006 c0fc 0024',jump(origin))
 routine(origin,hx('2f39 00fff08e 2f39 00fff08a 3006 c0fc 0024')+jump(0x14dce),init)
 # Only the list display needs this tile. The aircraft catalogue reuses that VRAM.
 hook(0x14eb2,'4eb9 00019660',jsr(init))
 hook(0x14f20,'4eb9 00019660',jsr(update))
 routine(init,hx('4878 0001 4878 07bb 4879')+u32(marker)+jsr(0x45e6)+hx('4fef000c')+jump(update),update)
 # Game sprite service $0F: first entry, count, source, x and y offsets.
 def show(src):
  return hx('42a7 42a7')+src+hx('4878 0001 42a7 4878 000f')+jsr(0xd64)+hx('4fef 0018')
 # a2 holds the route pair, and 14(a6) the initially selected city.
 # Mark the opposite endpoint unless it is outside the visible region.
 route=hx('7000 1012 b06e 000e 6604 102a 0001 41f9')+u32(regions)
 route+=hx('1230 0000 b239 00ff9a1d 6704 302e 000e e748 41f9')+u32(sprites)
 routine(update,route+show(hx('4870 0000'))+jump(0x19660),leave)
 # Both confirm and cancel return here. Preserve D0, the selected route or $ff.
 hook(0x15036,'4cee 3cfc ff84',jump(leave))
 routine(leave,hx('2f00')+show(hx('486e ff7c'))+hx('201f')+base[0x15036:0x15040],marker)
 put(marker,hx('66666666 67777776 06444460 06744760 00677600 00644600 00066000 00000000'),True)
 zones=bytearray([255]*89)
 for j in range(7):
  h,n,l,m=base[0x5ecbc+j*4:0x5ecc0+j*4]
  zones[h:h+n]=bytes([j])*n
  zones[l:l+m]=bytes([j])*m
 assert 255 not in zones
 put(regions,zones,True)
 for j in range(89):
  x,y=base[0x5e9fa+j*2:0x5e9fc+j*2]
  assert 0<=x<=248 and 8<=y<=144
  put(sprites+j*8,struct.pack('>HHHH',128+y-8,1,0xe7bb,128+x),True)
