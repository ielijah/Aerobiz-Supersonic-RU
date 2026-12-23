from pathlib import Path
import struct,re,hashlib,sys
D=Path(__file__).parent
base,donor=[next(Path('.').glob('Aerobiz Supersonic (USA).'+e)).read_bytes() for e in ('gen','md')]
assert hashlib.sha1(base).hexdigest()=='f29b148c052f50a89e3b877ce027a0d5aaa387d1'
assert hashlib.sha1(donor).hexdigest()=='cdf10a1e179ad495b38245a792b879cfd00a07f5'
def u32(x):return struct.pack('>I',x)
def find(p):return [m.start() for m in re.finditer(re.escape(u32(p)),base) if m.start()%2==0]
strings=[]
for st,en in [(0x3e182,0x4684c),(0x47dc0,0x4825c)]:
 p=st
 while p<en:
  e=base.index(0,p)
  s=base[p:e].decode('latin1')
  strings.append((p,s))
  p=(e+2)&~1
 assert p==en,(p,en)
if __name__=='__main__':
 lines=[]
 for i,(p,s) in enumerate(strings):
  pp=find(p)
  lines.append(f'{i} {p:X} {len(pp)} '+s.replace('\x1b','~').replace('\n','|'))
 (D/'strings.txt').write_text('\n'.join(lines),encoding='utf8')
 print(len(lines),sum(len(s) for p,s in strings),len(set(s for p,s in strings)))
