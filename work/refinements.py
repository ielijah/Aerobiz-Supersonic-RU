from build import *
# One extra pixel over the 8px tile, both selections. The top strip is transparent
# except for its last scanline, so the existing window underneath stays visible.
def buttons():
 def check(p,a,b):
  assert base[p:p+len(hx(a))]==hx(a),(hex(p),base[p:p+8].hex(),a)
  put(p,hx(b))
 start=0xbac00
 for n in range(2):
  l,r='12'[n],'21'[n]
  mat=['0'*48 for _ in range(7)]+['0000'+'a'*40+'0000']
  for y,k in enumerate([4,3,2,2,2,3,4]):
   row=list('b'*(k-1)+'a'+l*(23-k)+'b'+r*(24-k)+('a' if y<3 else 'c')+'b'*(k-1))
   for x,shape in [(7,[30,18,18,18,34,63,33]),(14,[0,0,14,1,15,17,15]),(26,[0,17,17,31,17,17,17]),(32,[0,0,14,17,31,16,15]),(38,[0,0,31,4,4,4,4])]:
    for j in range(6):
     if shape[y]&(32>>j):row[x+j]='7'
   assert len(row)==48
   mat.append(''.join(row))
  mat.append('a'*48)
  data=b''.join(bytes.fromhex(''.join(row[x:x+8] for row in mat[y:y+8])) for y in [0,8] for x in range(0,48,8))
  put(start+384*n,data,True)
 check(0x7796,'0004745c','000bac00')
 for p in (0x7872,0x78c6):check(p,'000000c0','00000180')
 for p in (0x77c6,0x77d2,0x7854,0x787a,0x78ce):check(p,'0006','000c')
 check(0x7786,'fff4','ffe8')
 check(0x77be,'00f4','00e8')
 check(0x77de,'fff4','ffe8')
 check(0x790c,'ffd0','ffc4')
 check(0x77e2,'0001','0002')
 check(0x77e8,'3006 48c0 2f00','5386 2f06 4e71')
 # Erase extra top row before the routine restores the original lower strip.
 check(0x78e6,'4878 02ec 4878 0001','4ef9 000baf00 4e71')
 put(0xbaf00,hx('42a7 4878 0001 4878 0006 2f06 2f07 42a7 4878 001a 4e94 4fef 001c 5286 4878 02ec 4878 0001')+jump(0x78ee),True)
 for p in (0x39736,0x39b80,0x39b9e,0x39c06,0x39c24):
  check(p,'4878 001e 4878 000e 4878 0001','4878 0020 4878 000e 4878 0000')
 for p in (0x39840,0x3986a,0x398b4):check(p,'4878 000f','4878 000e')
 # Do not let the city selection label use the abbreviated variant.
 check(0x8a2c,'0005e7e4','0005e680')
 check(0x2603a,'0011','0013')
 # The factory name and role together occupy columns 8 through 28.
 check(0x2d1cc,'4878 0014','4878 0016')
 check(0xc2da,'4878 001c','4878 001a')
 check(0xc2f4,'4878 0008 4878 001a','4ef9 000baf50 4e71')
 put(0xbaf50,hx('4878 0007 4878 0019 4e94 4879 000baf90 4e93 4fef000c 4878 0009 4878 001b')+jump(0xc2fc),True)
 put(0xbaf90,encode('Класс')+b'\0',True)
 # VDP plane A has 128 rows. Negative scroll in the credits exposes rows 106..127.
 # Clear the entire plane before each of the three outcomes.
 for p in (0x3dcca,0x3df8a):check(p,'0040','0080')
 check(0x3da16,'42a7 4878 ff51','4ef9 000bb000')
 put(0xbb000,hx('2f3c 0000 8000 4878 0080 4878 0020 42a7 42a7 42a7 4878 001a 4e93 4fef 001c 42a7 4878 ff51')+jump(0x3da1c),True)
