// Sample the ImageGen lettering masks directly into the palette indices of each Mega Drive plane.
const { PNG } = require('pngjs'), fs=require('fs');
const src=f=>PNG.sync.read(fs.readFileSync(__dirname+'/../../release/artwork/Interface/'+f+'.png'));
const menu=src('Menu'),start=src('Start');
for(const img of [menu,start])if(img.width!==2172||img.height!==724) throw Error('New art needs recalibration');
function sample(img,x0,y0,x1,y1,w,h,mode) {
 const out=[]
 for(let y=0;y<h;y++){
  let row=''
  for(let x=0;x<w;x++){
   let c=0
   for(let dy=0;dy<10;dy++)for(let dx=0;dx<10;dx++){
    let xx=Math.floor(x0+(x+(dx+.5)/10)*(x1-x0)/w),yy=Math.floor(y0+(y+(dy+.5)/10)*(y1-y0)/h)
    const value=img.data[(yy*img.width+xx)*4]
    c+=Math.max(0,Math.min(1,(value-(img===menu?28:40))/(img===menu?180:190)))
   }
   if(mode==='menu')row+=c>=61?'f':c>=19?'e':'0'
   if(mode==='license')row+=c>=49?'f':c>=18?'2':'0'
   if(mode==='title')row+=c>=39?'7':'0'
  }
  out.push(row)
 }
 return out
}
function outline(ink){
 const empty='0'.repeat(ink[0].length+2)
 const mask=[empty,...ink.map(row=>'0'+row+'0'),empty,empty]
 return mask.map((row,y)=>row.split('').map((ch,x)=>ch==='7'?'7':(mask[y-1]?.[x]==='7'||mask[y+1]?.[x]==='7'||row[x-1]==='7'||row[x+1]==='7'?'1':'0')).join(''))
}
const data={
 top:sample(menu,554,261,1629,389,108,14,'menu'),
 bottom:sample(menu,519,415,1657,553,112,15,'menu'),
 press:outline(sample(start,219,351,1250,479,84,13,'title')),
 licence:sample(start,116,177,815,256,69,8,'license')
}
// Align thin stems to the 7-scanline grid of the USA licence line.
// Traced from the generated prefix. Keep the eighth scanline for the foot of Ц.
const tiny={
 П:[31,17,17,17,17,17,17], О:[14,17,17,17,17,17,14], Л:[15,9,9,9,9,9,17],
 И:[17,17,19,21,25,17,17], Ц:[17,17,17,17,17,17,31,1], Е:[31,16,16,30,16,16,31],
 Н:[17,17,17,31,17,17,17], З:[14,17,1,6,1,17,14]
}
data.licence=data.licence.map((sample,y)=>{
 const pixels=Array(69).fill('0')
 for(const [i,c] of [...'ПО ЛИЦЕНЗИИ'].entries()){
  if(c===' ')continue
  for(let col=0;col<5;col++)if(tiny[c][y]&(16>>col)){
   const x=i*6+col+Math.round(2-y/3)
   pixels[x]='f'
   const edge=x+(y%3===1?-1:1)
   if(y%3 && y<7 && pixels[edge]==='0' && sample[edge]!=='0')pixels[edge]='2'
  }
 }
 return pixels.join('')
})
// Break the shared bottom serif between А and Ж.
data.press[13]=data.press[13].slice(0,23)+'1'+data.press[13].slice(24)
for(let [n,arr] of Object.entries(data))if(n==='licence')console.log(n+'\n'+arr.map(t=>t.replace(/0/g,' ').replace(/1/g,'.').replace(/[7f]/g,'#').replace(/[2e]/g,'+')).join('\n'))
fs.writeFileSync(__dirname+'/md.json', JSON.stringify(data,null,1))
