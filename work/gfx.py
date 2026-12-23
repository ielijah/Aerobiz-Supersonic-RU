from vram import *
def unpack(p,src=base):
 res=bytearray();end=p+0x20000
 def fetch():
  nonlocal p
  t=src[p]+(src[p+1]<<8);p+=2
  return t
 u=fetch();n=0;z=0
 def shift(k):
  nonlocal u,n,z
  if n<k:z=((z&((1<<n)-1))<<16)|fetch();n+=16
  n-=k;u=((u<<k)|((z>>n)&((1<<k)-1)))&65535
 while p<end and len(res)<65536:
  ctrl=src[p];p+=1
  for i in range(8):
   if ctrl&(128>>i):res.append(src[p]);p+=1;continue
   k=16-u.bit_length()
   if k>=7:
    size=((u>>2)&127)+128
    if size==255:return bytes(res)
    shift(13)
   else:size=u>>(15-2*k);shift(2*k)
   w=u&32767
   if w<0x800:j=7;d=w>>9
   elif w<0xc00:j=8;d=(w>>8)-4
   elif w<0x1800:j=9;d=((w-0xc00)>>7)+8
   elif w<0x3000:j=10;d=((w-0x1800)>>6)+32
   else:j=8+(w>>12);d=((w&4095)|4096)>>(16-j)
   shift(j)
   for _ in range(size+1):res.append(res[-d-1])
 raise ValueError()
def literals(t):
 return b'\xfc\x01'+b''.join(b'\xff'+t[i:i+8] for i in range(0,len(t),8))+b'\x00'
def catalog():
 res={}
 for i in range(0x70000,0xb7550,2):
  if base[i]!=0 or base[i+1] not in range(7,12):continue
  p=int.from_bytes(base[i:i+4],'big')
  if p<0x70000 or p>=0xb7550 or p in res:continue
  try:t=unpack(p)
  except (IndexError,ValueError):continue
  if len(t) and len(t)%32==0:res[p]=t
 return res
if __name__=='__main__':
 cat=catalog();print(len(cat))
 import pickle
 (D/'cat').write_bytes(pickle.dumps(cat))
 for p,t in sorted(cat.items()):
  try:other=unpack(p,donor)
  except:other=b''
  if other!=t or 0x9d000<=p<0x9ff00: print(hex(p),len(t)//32,len(other)//32,hex(base.find(u32(p))))
