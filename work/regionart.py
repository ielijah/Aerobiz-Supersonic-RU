from build import *
regions=['Европа','Африка','Ближний Восток','Юго-Восточная Азия','Океания','Северная Америка','Южная Америка']
# Width and scanlines, aligned on the sixth scanline. "р" may use its descender.
glyph={
 'А':(5,14,17,17,31,17,17),'Б':(5,31,16,30,17,17,30),
 'В':(5,30,17,30,17,17,30),'К':(5,17,18,28,20,18,17),
 'С':(5,15,16,16,16,16,15),'Ю':(7,78,81,113,81,81,78),
 'а':(5,0,30,1,31,17,31),'б':(5,7,8,30,17,17,14),
 'в':(5,0,30,17,30,17,30),'г':(4,0,15,8,8,8,8),
 'е':(5,0,14,17,31,16,15),'ж':(7,0,73,42,28,42,73),
 'з':(5,0,30,1,14,1,30),'и':(5,0,17,19,21,25,17),
 'й':(5,14,0,17,21,25,17),'к':(5,0,17,18,28,18,17),
 'л':(5,0,15,9,9,9,17),'м':(5,0,17,27,21,17,17),
 'н':(5,0,17,17,31,17,17),'о':(5,0,14,17,17,17,14),
 'р':(5,0,30,17,17,30,16,16),'с':(5,0,15,16,16,16,15),
 'т':(5,0,31,4,4,4,4),'ч':(5,0,17,17,15,1,1),
 'я':(5,0,15,17,15,9,17),' ':(5,0,0,0,0,0,0),
 '-':(3,0,0,0,7,0,0)}
narrow={
 'Ю':(6,38,41,57,41,41,38),'г':(3,0,7,4,4,4,4),
 'о':(3,0,2,5,5,5,2),'В':(4,14,9,14,9,9,14),
 'с':(3,0,3,4,4,4,3),'т':(3,0,7,2,2,2,2),
 'ч':(4,0,9,9,7,1,1),'н':(4,0,9,9,15,9,9),
 'а':(4,0,14,1,15,9,15),'я':(4,0,7,9,7,5,9)}
def line(g,s,y,ink,limit):
 chars=[narrow.get(c,glyph[c]) if len(s)>10 else glyph[c] for c in s]
 width=sum(ch[0]+1 for ch in chars)-1
 assert width<=limit,(width,s)
 x=(g.w*8-width)//2
 for w,*rows in chars:
  for j,bits in enumerate(rows):
   for k in range(w):
    if bits&(1<<(w-1-k)) and y+j<g.h*8-1:g.rows[y+j][x+k]=ink
  x+=w+1
def heading(g):
 g.fill(17,1,62,6,'7')
 # Leave the lower border at y=7 intact, even for the short descender of р.
 edge=g.rows[7][:]
 line(g,'Карта мира',1,'2',62)
 g.rows[7]=edge
 assert all(g.rows[y][54]=='2' for y in range(2,7))
def label(g,s):
 if ' ' not in s:
  g.text(1,1,62,14,s,'7','d',8,12)
 else:
  g.fill(1,1,62,14,'d')
  for y,part in zip((1,8),s.split()):line(g,part,y,'7',60)
def controls():
 def check(p,a,b):
  assert base[p:p+len(hx(a))]==hx(a),hex(p)
  put(p,hx(b))
 # Leave 18 cells and a gap in the regional rankings table.
 check(0x2b792,'4878 0018','4878 001a')
 check(0x2b79a,'4878 0004','4878 0003')
 check(0x2b7f4,'4878 0006','4878 0005')
 check(0x2b828,'4878 0016','4878 0018')
 # Wipe all 18 cells before writing a shorter name above the route details.
 check(0x30f54,'4878 0010','4878 0012')
 # Keep the animated selectors outside the first letter on the businesses tab.
 for p in (0x2539c,0x253ce,0x256b8,0x256ea):
  check(p,'4878 00b8','4878 00b0')
 check(0x25490,'4878 00b0','4878 00a8')
