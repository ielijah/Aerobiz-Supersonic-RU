from source import *
import json
rom=bytearray(base)
ABC='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'
letters=ABC+ABC.lower()
def encode(s):
 return bytes(128+letters.index(c) if c in letters else ord(c) for c in s)
def decode(s):
 return ''.join(letters[c-128] if c>=128 else chr(c) for c in s)
font={c:donor[0x65bae+32*i:0x65bce+32*i] for i,c in enumerate(ABC.replace("Ь",""))}
font['Ь']=bytes(v&240 if i%4==3 else v for i,v in enumerate(font['Ы']))
def draw(rows):
 return bytes.fromhex(''.join(f'{(v<<1):08b}'.replace('1','7') for v in rows))
# Five-pixel x-height, one pixel for descenders.
patterns=[
[30,1,31,33,31],[30,32,62,33,33,30],[62,33,62,33,62],[63,32,32,32,32],[0,0,30,18,18,34,63,33],
[30,33,63,32,30],[18,0,30,33,63,32,30],[73,42,28,42,73],[62,1,14,1,62],[33,35,45,49,33],[18,12,33,35,45,49,33],
[34,36,56,36,34],[15,17,17,17,33],[65,99,85,73,65],[33,33,63,33,33],[30,33,33,33,30],
[63,33,33,33,33],[0,0,62,33,33,62,32,32],[31,32,32,32,31],[63,8,8,8,8],[0,0,33,33,33,31,1,30],
[0,8,62,73,73,73,62,8],[33,18,12,18,33],[0,0,34,34,34,34,63,1],[33,33,31,1,1],[73,73,73,73,127],
[0,0,73,73,73,73,127,1],[56,8,14,9,14],[33,33,57,37,57],[32,32,62,33,62],[62,1,15,1,62],[78,81,113,81,78],[31,33,31,9,49]]
for c,pat in zip(ABC.lower(),patterns):
 font[c]=draw(([0]*(7-len(pat))+pat+[0])[:8])
def tall(f):
 return b''.join(f[i:i+4]*2 for i in range(0,32,4))
compact={'Буэнос-Айрес':'Буэно[с-]Айр[ес]','Рио-де-Жанейро':'Р[ио][-д][е-]Ж[ан]ейро',
 'Филадельфия':'Ф[ил]адельфия','Сан-Франциско':'С[ан]-Фр[ан]цис[ко]',
 'Куала-Лумпур':'Ку[ал]а-Лум[пу]р','Аддис-Абеба':'Адди[с-]Абеба','Лос-Анджелес':'Ло[с-]Анджел[ес]'}
# Share ес between Буэнос-Айрес and Лос-Анджелес, leaving a slot for ст.
# Keep the tile numbers unchanged for every other city.
pairs=['с-','ст','ио','-д','е-','ан','ил','ко','ал','пу','ес']
assert set(pairs)==set(re.findall(r'\[(..)\]',''.join(compact.values())))|{'ст'}
def tight(s):
 t=compact.get(s,s)
 assert t.replace('[','').replace(']','')==s
 return encode(re.sub(r'\[(..)\]',lambda m:chr(194+pairs.index(m.group(1))),t))
def expand(t):
 return ''.join(pairs[c-194] if c>=194 else decode(bytes([c])) for c in t)
def duo(s):
 if s=='ст':return draw([0,0,0x37,0x42,0x42,0x42,0x32,0])
 bits={'с':'0344430','-':'0007000','р':'0655644','е':'0257430','и':'0557750','о':'0255520',
       'д':'0333575','а':'0617530','н':'0557550','л':'0333550','к':'0556550','п':'0755550','у':'0555316'}
 return draw([int(u)*16+int(v) for u,v in zip(bits[s[0]]+'0',bits[s[1]]+'0')])
assert len(font)==66 and len(set(font.values()))==66
def word(w):return struct.pack('>H',w&65535)
def put(p,d,free=False):
 if free:assert rom[p:p+len(d)]==b'\xff'*len(d),(hex(p),len(d))
 rom[p:p+len(d)]=d
def jump(x):return bytes.fromhex('4ef9')+u32(x)
hx=bytes.fromhex
def fonts():
 ops=b''
 src=0xb8500
 def segment(tile,data):
  nonlocal ops,src
  put(src,data,True)
  ops+=hx('4878')+word(len(data)//32)+hx('4878')+word(tile)+hx('4879')+u32(src)+hx('4e94 4fef000c')
  src+=len(data)
 same=dict(zip('АВЕКМНОРСТХ','ABEKMHOPCTX'))
 pool=iter(list(range(0x444,0x45f))+[0x3e4+ord(c) for c in '+;<=>@']+list(range(0x4d3,0x4e9)))
 small=[0x3e4+ord(same[c]) if c in same else next(pool) for c in letters]
 big=list(range(0x4e9,0x513,2))+list(range(0x54a,0x560,2))
 large={}
 for c in ABC:
  if c in same:large[c]=0x41d+ord(same[c])*2
  else:large[c]=big.pop(0)
 freebig=list(range(0x5f6,0x600,2))+big+[0x41d+ord(c)*2 for c in "'+;<=>@FGINQRUVWYZ"]
 assert len(freebig)==33
 for j,c in enumerate(ABC.lower()):large[c]=freebig[j]
 segments={tile:font[c] for tile,c in zip(small,letters)}
 segments[0x405]=draw([0,8,8,8,8,0,8,0])
 assert max(large.values())<0x600 and all(not 0x513<=x<=0x526 for x in large.values())
 for c in letters:
  if c not in same:segments[large[c]]=tall(font[c])
 # Avoid both portrait buffers and the H-scroll table used by the weather effects.
 narrow=list(range(0x43f,0x444))+[0x435,0x43b,0x40b,0x43e,0x7bc,0x7bd]
 wide=list(range(0x7d0,0x7e0,2))+[0x46d,0x46f,0x7be]
 for s,x,y in zip(pairs,narrow,wide):
  assert x not in segments and y not in segments
  segments[x]=duo(s)
  segments[y]=tall(duo(s))
 blobs=[]
 for t,blob in sorted(segments.items()):
  if blobs and blobs[-1][0]+len(blobs[-1][1])//32==t:blobs[-1][1]+=blob
  else:blobs.append([t,blob])
 for t,blob in blobs: segment(t,blob)
 assert base[0x3a8d0:0x3a8d6]==hx('4cdf 3c04 4e75')
 put(0xb7800,ops+base[0x3a8d0:0x3a8d6],True)
 put(0x3a8d0,jump(0xb7800))
 put(0xb8200,b''.join(word(t-0x404) for t in small+narrow),True)
 put(0xb8300,b''.join(word(t-0x404) for t in list(large.values())+wide),True)
 code=hx('0c03 0080 6406')+jump(0x3ae74)+hx('7800 1803 d844 0444 0100 41f9 000b8200 4a79 00ff1800 6706 41f9 000b8300 3830 4000')+jump(0x3ae90)
 put(0xb8100,code,True)
 put(0x3ae6e,jump(0xb8100))
 return segments
def translate():
 raw=json.loads((D/'ru.json').read_text('utf8'))
 if (D/'fix.json').exists():raw.update(json.loads((D/'fix.json').read_text('utf8')))
 defaults={}
 for i,v in raw.items():defaults.setdefault(strings[int(i)][1],v)
 out=[];pos=0xc0000;regionpos=0xbb180
 for i,(p,s) in enumerate(strings):
  t=raw.get(str(i),defaults.get(s,s)).replace('~','\x1b').replace('|','\n')
  for pat in [r'%[-$0-9.]*l?[sduxc%]',r'\x1b[PGE][01]?']:
   assert re.findall(pat,s)==re.findall(pat,t),(i,s,t)
  ascii_text=re.sub(r'%[-$0-9.]*l?[sduxc%]','',t)
  assert not re.search('[a-z]',ascii_text),(i,t)
  size=(len(s)+2)&~1
  data=encode(t)+b'\0'
  if i==237:
   data=data.replace(encode('ст'),bytes([194+pairs.index('ст')]))
  dst=p;ptr=[]
  if len(data)>size:
   pp=find(p)
   ptr=[r for r in pp if r>0x3e180 and r<0x70000 or base[r-2:r] in [hx('4879'),hx('2f3c'),hx('41f9'),hx('43f9'),hx('45f9'),hx('47f9'),hx('49f9'),hx('4bf9'),hx('207c'),hx('227c'),hx('247c'),hx('267c'),hx('287c'),hx('2a7c'),hx('203c')]]
   if len(ptr)!=1: print('review',i,s,t,[(hex(r),base[r-2:r].hex()) for r in pp][:6])
   assert len(ptr)==1
   if i in (236,237,740,982,1338,1339,1341,1342):
    dst=regionpos;regionpos+=(len(data)+1)&~1
    assert regionpos<=0xbb300
   else:
    dst=pos;pos+=(len(data)+1)&~1
   put(dst,data,True)
   put(ptr[0],u32(dst))
  else:put(p,data.ljust(size,b'\0'))
  assert expand(rom[dst:rom.index(0,dst)])==t
  out.append([i,p,dst,t,ptr])
 assert pos<0xf0000
 # Ten-cell columns use paired glyphs. Full size city labels are retained for the cursor.
 pos2=0xba200
 for j in range(89):
  txt=out[1241-j][3]
  assert txt==out[1152-j][3]
  data=tight(txt)
  assert len(data)<=10 and expand(data)==txt,(txt,data)
  put(0xba000+j*4,u32(pos2),True)
  put(pos2,data+b'\0',True)
  pos2+=(len(data)+2)&~1
 assert pos2<0xbac00
 for p in find(0x5e7e4):
  if p!=0x8a2c:put(p,u32(0xba000))
 print(len(out),'records,',sum(p!=dst for i,p,dst,t,ptr in out),'relocated, end',hex(pos))
 (D/'ledger.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
def finish():
 assert len(rom)==len(base)
 put(0x18e,word(sum(struct.unpack('>523?H'.replace('523?','524032'),rom[512:]))))
 (D/'ru.bin').write_bytes(rom)
 print(hashlib.sha1(rom).hexdigest())
if __name__=='__main__':
 fonts()
 translate()
 finish()
