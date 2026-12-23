from maps import *
from collections import Counter
import build
class Grid:
 def __init__(self,t,w,idx=None):
  self.w=w
  if idx==None:idx=list(range(len(t)//32))
  self.h=len(idx)//w
  self.rows=[list(''.join(t[32*j+4*(y%8):32*j+4*(y%8)+4].hex() for j in idx[y//8*w:y//8*w+w])) for y in range(self.h*8)]
 def tiles(self):
  return [bytes.fromhex(''.join(''.join(row[x:x+8]) for row in self.rows[y:y+8])) for y in range(0,len(self.rows),8) for x in range(0,self.w*8,8)]
 def fill(self,x,y,w,h,bg):
  for row in self.rows[y:y+h]:row[x:x+w]=[bg]*w
 def text(self,x,y,w,h,s,ink='7',bg=None,mx=8,my=12,style='mid',shadow=None):
  if bg:self.fill(x,y,w,h,bg)
  if not s:return
  cx=min(mx,w//len(s));cy=min(my,h)
  assert cx>=4,(s,w)
  x0=x+(w-cx*len(s))//2 if style=='mid' else x
  y0=y+(h-cy)//2
  for i,c in enumerate(s):
   if c==' ':continue
   f=font[c].hex()
   for dy in range(cy):
    for dx in range(cx):
     xx=x0+i*cx+dx;yy=y0+dy
     x1=dx*8//cx;x2=max(x1+1,(dx+1)*8//cx)
     y1=dy*8//cy;y2=max(y1+1,(dy+1)*8//cy)
     if cx<8 and dx==0:continue
     if any(f[8*j+k]=='7' for j in range(y1,y2) for k in range(x1,x2)):
      self.rows[yy][xx]=ink
      if shadow and xx<x+w-1 and yy<y+h-1:self.rows[yy+1][xx+1]=shadow
def packart(p,t,ptr=None):
 global loc
 data=literals(t)
 assert unpack(0,data)==t
 put(loc,data,True)
 if p==0x490a2:put(0xa1ee,hx('203c')+u32(loc)+hx('4e71'))
 else:
  if ptr==None:ptr=base.index(u32(p),0x90000)
  assert base[ptr:ptr+4]==u32(p)
  put(ptr,u32(loc))
 loc+=len(data);loc+=loc%2
def render(n):
 p,first,m,w,h=maps[n]
 t,idx=tilemap(*maps[n])
 g=Grid(t,w,idx)
 tx=g.text
 if n==0:
  import menuart
  menuart.menu(g)
 if n==1:
  g.fill(1,1,54,22,'b')
  tx(1,1,54,7,'Слоты','7','b',8,7)
  tx(57,1,30,22,'А/К','7','b',8,12)
  tx(87,1,24,10,'Рей','7','b',7,8)
  tx(87,13,24,10,'Сл','7','b',7,8)
 if n==2:
  tx(40,18,26,10,'Лиз','7','d',7,8)
 if n==3:
  ranges=[ABC[:17],ABC[17:],ABC.lower()[:16]+' 0123456',ABC.lower()[16:]+' 789-']
  for i,s in enumerate(ranges):
   l=19 if i<2 else 25 if i==2 else 21
   if i==3:s=s.replace(' ','')
   s=s.ljust(l)
   assert len(s)==l
   put(0x47a9d+i*28,encode(s))
   y=[8,28,48,68][i]
   g.fill(16,y,152 if i<2 else 208,8,'a')
   tx(16,[8,24,48,64][i],8*len(s),8,s,'f','a',8,8)
  tx(184,64,32,8,'Ввод','f','a',8,8)
 if n==4:
  tx(24,8,96,16,'Игроки','f','1',11,15)
  tx(56,32,32,16,'Демо','f','9',8,15)
 if n==5:tx(1,1,30,14,'Инф','f','2',8,12)
 if n in [6,7,8,11,12]:
  labels={6:['Куплю','Прод.'],7:['Взять','Сдать'],8:['Откр.','Закр.'],11:['Новые','Правка','Парк','Бизнес'],12:['Рег','Вид','Жду']}[n]
  for j,label in enumerate(labels):
   col=('1234'[j] if n==11 else 'b' if n==12 else '13'[j])
   tx(1,16*j+1,w*8-2,14,label,'7',col,8,12)
 if n==9:
  for j,label in zip([0,2,5,7,10,12,14,17,19,21],['Билеты','Полеты','Выручка','Затраты','Слоты','Узлы','Переговоры','Ремонт','Реклама','Сервис']):
   tx(1,j*8+1,110,14,label,'7','b',8,12,'left')
 if n==10:
  for j in (0,40):tx(49,j+26,21,13,'Гор','f','3',7,10)
 if n==13:
  for j,s in enumerate(['Ремонт','Реклама','Сервис']):
   g.fill(9+j*72,9,62,14,'123'[j])
   tx(16+j*72,16,48,7,s,'d',None,8,7)
 if n==15:tx(0,0,128,24,'КОНЕЦ','f','0',18,24)
 if n==18:
  for j,s in enumerate(['Миль','Мест']):
   g.fill(1,16*j,46,16,'6')
   tx(3,16*j+8,40,8,s,'7','6',8,8)
  for j,c in enumerate('МСТ'):tx(104,j*16,8,16,c,'7','5',8,10)
 result=g.tiles()
 if n in [6,7,8,12]:
  assert idx==list(range(len(result)));out=result
 else:
  out=list(dict.fromkeys(result))
  for j,q in enumerate(result):
   val=int.from_bytes(base[m+2*j:m+2*j+2],'big')
   put(m+2*j,word((val&0xf800)|(first+out.index(q))))
 print(hex(p),len(out),len(t)//32,end='; ')
 assert len(out)<=len(t)//32,n
 packart(p,b''.join(out).ljust(len(t),b'\0'))
 return b''.join(result),w
def simple():
 import regionart
 regionart.controls()
 import routepointer
 routepointer.install()
 for i,s in enumerate(regionart.regions):
  p=struct.unpack_from('>I',base,0xa1ac8+i*4)[0]
  g=Grid(unpack(p),8)
  regionart.label(g,s)
  packart(p,b''.join(g.tiles()))
 from refinements import buttons,fast_fades
 buttons()
 fast_fades()
def graphics():
 global loc
 loc=0xc2000
 for c in './-0123456789START':
  font[c]=unpack(struct.unpack_from('>I',base,0x780bc+(ord(c)-33)*4)[0])
 simple()
 for n in [0,1,2,3,4,5,6,7,8,9,10,11,12,13,15,18]:render(n)
 extra();captions()
 import citypanel
 citypanel.install()
 print('end',hex(loc))
def extra():
 global loc
 put(0x47a5e,encode('Что будем делать?')+b'\0')
 p=0xb64f0
 import menuart
 packed=menuart.title(Grid)
 packart(p,packed)
 for j in range(2):
  p=0x4c734+288*j
  g=Grid(base[p:p+288],3)
  g.text(7 if j==0 else 0,15,17,9,'Ср','4','5',7,8)
  put(p,b''.join(g.tiles()))
 for p,s in zip([0x9fe6c,0x9ff26,0x9ffd6,0xa0094,0xa0140],['Максимум','Поднять','Оставить','Снизить','Стоп']):
  t=unpack(p);g=Grid(t,7)
  g.text(1,1,54,14,s,'f','c',8,12,shadow='b')
  packart(p,b''.join(g.tiles()))
 p=0x94dd8
 t,idx=tilemap(p,0x640,0x70e58,12,8)
 g=Grid(t,12,idx)
 import regionart
 regionart.heading(g)
 out=list(dict.fromkeys(g.tiles()));assert len(out)<=81
 for i,q in enumerate(g.tiles()):put(0x70e58+i*2,word(0x4640+out.index(q)))
 packart(p,b''.join(out).ljust(len(t),b'\0'))
 p=0x9cc24;g=Grid(unpack(p),4)
 for j,s in enumerate(['Сбыт','Загр','Цена','Рейсы']):
  g.text(1,j*16,30,15,s,'7','6',7,11)
 packart(p,b''.join(g.tiles()))
 for p in (0x4dfb8,0x4e28a):
  t=unpack(p)
  if p==0x4dfb8:
   g=Grid(t,5);g.text(16,9,16,14,'ДС','7','b',8,10)
  else:
   g=Grid(t,4);g.text(2,2,28,12,'Нов','7','0',8,11)
  for ptr in find(p):put(ptr,u32(loc))
  data=literals(b''.join(g.tiles()))
  put(loc,data,True)
  loc+=len(data);loc+=loc%2
def captions():
 global loc
 for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ,.':font[c]=unpack(struct.unpack_from('>I',base,0x780bc+(ord(c)-33)*4)[0])
 p=0xae274
 raw=bytearray(unpack(p))
 new=[]
 for m,w,h,s in [(0x737fa,28,2,'Проект Ко Сибусавы'),(0x7386a,14,2,'KOEI представляет'),(0x738a2,8,3,'Из серии'),(0x738d2,20,3,'Деловые игры')]:
  g=Grid(bytes(w*h*32),w)
  g.text(0,0,w*8,h*8,s,'f','0',9,14,shadow='1')
  for i,q in enumerate(g.tiles()):
   if q==bytes(32):n=217
   else:
    if q not in new:new.append(q)
    n=133+new.index(q)
    if n>=217:n+=1
    if n>=231:n+=1
    assert n<276
    raw[n*32:n*32+32]=q
   put(m+i*2,word(0x8200+n))
 packart(p,raw)
 for i,(label,side,W) in enumerate([('Авария','br',50),('Сбой','br',46),('Война','tl',42),('Гражданская война','tl',94),('Туризм','tr',62),('Олимпиада','tl',76),('Экспо','tl',64),('Землетрясение','tr',94),('Извержение','tr',84),('Потоп','br',44),('Смерч','tr',50),('Непогода','bl',82),('Непогода','bl',82),('Забастовка','tl',82),('Революция','bl',76),('Объединение','bl',90),('Авария','br',50),('Сбой','br',46)]):
  ptr=0x88c90+4*i
  p=int.from_bytes(base[ptr:ptr+4],'big')
  g=Grid(unpack(p),12)
  g.text(1 if side[1]=='l' else 95-W,1 if side[0]=='t' else 66,W,13,label,'7','1',8,12)
  packart(p,b''.join(g.tiles()),ptr)
 p=0x876f4
 g=Grid(unpack(p),12)
 g.text(30,48,30,9,'Закр','4','7',7,8)
 packart(p,b''.join(g.tiles()),0x88cec)
 p=0x9cfc2
 raw=bytearray(unpack(p))
 for j,s in enumerate(['Нас','Экон','Тур','Связ']):
  start=j*256
  order=[0,2,4,6,1,3,5,7]
  g=Grid(raw[start:start+256],4,order)
  g.text(2,2,28,13,s,'7','d',7,11)
  tiles=g.tiles()
  for k,idx in enumerate(order):raw[start+idx*32:start+idx*32+32]=tiles[k]
 packart(p,raw)
 for j,p in enumerate([0xa022c,0xa02d8]):
  g=Grid(unpack(p),16)
  g.text(56,0,40,7,'Слоты','7','12'[j],8,7)
  packart(p,b''.join(g.tiles()))
 p=0x9dfe4
 raw=bytearray(unpack(p))
 g=Grid(raw[:120*32],30)
 for j,(left,right,s) in enumerate([(0,32,'Стоп'),(32,64,'Закр'),(64,128,'Модель'),(128,160,'Борт'),(160,192,'Рейс'),(192,232,'Тариф')]):
  g.text(left+1,1,right-left-2,14,s,'7','9abcde'[j],8,12,shadow='2')
 g.text(1,17,62,14,'Было','7','8',8,12,shadow='2')
 g.text(169,17,22,14,'Р','7','d',7,12)
 g.text(233,1,6,29,'','7','f')
 for i,c in enumerate('ОК'):g.text(233,4+i*12,6,10,c,'7','f',6,10)
 r=Grid(raw[120*32:],4)
 r.text(1,1,30,14,'Пуск','7','9',7,11,shadow='2')
 packart(p,b''.join(g.tiles()+r.tiles()))
 for i in (0,1):
  p=0xa0740+7*192 if i else 0xa0384
  t=base[p:p+192] if i else unpack(p)
  g=Grid(t,3,[0,2,4,1,3,5]) if i else Grid(t+bytes(32),18)
  x=5 if i else 29;y=3 if i else 19
  g.fill(x,y,11,8,'9' if i else 'd')
  for j,line in enumerate(['11100101','10010110','11100100','10000110','10000101']):
   for k,b in enumerate(line):
    if b=='1':g.rows[y+j+1][x+k+1]='7'
  if i:
   tt=g.tiles();put(p,b''.join(tt[j] for j in [0,3,1,4,2,5]))
  else:packart(p,b''.join(g.tiles()[:-1]))
 assert loc<0xf0000
if __name__=='__main__':
 fonts();translate();graphics();finish()
