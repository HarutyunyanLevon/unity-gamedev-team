// node scene.js file...   a picture made of many things, cut into layers for Unity, with how well each thing can be found.
// A file exports { name, size: [w,h], dp: 360, back: () => svg, things: [{ name, draw, x, y, s, r, find }] }, things from back to front.
// draw() fills a 256 square, x y is its middle in the scene, s its scale, r its turn. find: true = the player can tap it.
// dp = how wide the scene is on a phone at the widest zoom. A shadow drawn in draw() turns with r: turn inside draw() instead.
// out/<name>.png is the whole picture. out/<name>/ has one PNG per layer (what lies over nothing that can be taken is part of back) and scene.json.
const {svg,at}=require('./lib');const {Resvg}=require('@resvg/resvg-js');const fs=require('fs');
// shortcut: first guesses for "too hard to see", change them after somebody has played
const MIN={visible:.4,contrast:.08,dp:18};
const {deflateSync,crc32}=require('zlib');
function save(file,px,w,h){ // premultiplied RGBA to PNG
  const raw=Buffer.alloc((w*4+1)*h);
  for(let y=0,i=0,o=0;y<h;y++){o++;for(let x=0;x<w;x++,i+=4,o+=4){const a=px[i+3];if(a)for(let k=0;k<3;k++)raw[o+k]=Math.min(255,Math.round(px[i+k]*255/a));raw[o+3]=a;}}
  const chunk=(t,d)=>{const b=Buffer.concat([Buffer.from(t),d]),n=Buffer.alloc(4),e=Buffer.alloc(4);n.writeUInt32BE(d.length);e.writeUInt32BE(crc32(b));return Buffer.concat([n,b,e]);};
  const head=Buffer.alloc(13);head.writeUInt32BE(w,0);head.writeUInt32BE(h,4);head[8]=8;head[9]=6;
  fs.writeFileSync(file,Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',head),chunk('IDAT',deflateSync(raw)),chunk('IEND',Buffer.alloc(0))]));
}
function layer(draw,[W,H]){ // drawn alone, cut to what is not empty
  const px=new Resvg(svg(draw,[W,H],false,[W,H])).render().pixels;let l=W,t=H,r=-1,b=-1;
  for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(px[(y*W+x)*4+3]){if(x<l)l=x;if(x>r)r=x;if(y<t)t=y;if(y>b)b=y;}
  if(r<0)throw Error('nothing drawn inside the scene');
  const w=r-l+1,h=b-t+1,cut=Buffer.alloc(w*h*4);for(let y=0;y<h;y++)px.copy(cut,y*w*4,((y+t)*W+l)*4,((y+t)*W+l+w)*4);
  return {x:l,y:t,w,h,px:cut};
}
function mix(layers,x0,y0,w,h,skip){const out=new Float32Array(w*h*4);
  for(const a of layers){if(a===skip)continue;
    for(let y=Math.max(y0,a.y);y<Math.min(y0+h,a.y+a.h);y++)for(let x=Math.max(x0,a.x);x<Math.min(x0+w,a.x+a.w);x++){
      const i=((y-a.y)*a.w+x-a.x)*4,o=((y-y0)*w+x-x0)*4,k=1-a.px[i+3]/255;for(let c=0;c<4;c++)out[o+c]=a.px[i+c]+out[o+c]*k;}}
  return out;}
function touch(a,b){for(let y=Math.max(a.y,b.y);y<Math.min(a.y+a.h,b.y+b.h);y++)for(let x=Math.max(a.x,b.x);x<Math.min(a.x+a.w,b.x+b.w);x++)
  if(a.px[((y-a.y)*a.w+x-a.x)*4+3]&&b.px[((y-b.y)*b.w+x-b.x)*4+3])return true;return false;}
function measure(layers,i,unit){const a=layers[i],over=mix(layers.slice(i+1),a.x,a.y,a.w,a.h),full=mix(layers,a.x,a.y,a.w,a.h),without=mix(layers,a.x,a.y,a.w,a.h,a);
  let all=0,seen=0,diff=0,l=a.w,r=0,t=a.h,b=0;
  for(let y=0;y<a.h;y++)for(let x=0;x<a.w;x++){const o=(y*a.w+x)*4,al=a.px[o+3]/255,v=al*(1-over[o+3]/255);all+=al;seen+=v;
    if(v>.5){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y);}
    if(v)diff+=v*(Math.abs(full[o]-without[o])+Math.abs(full[o+1]-without[o+1])+Math.abs(full[o+2]-without[o+2]))/765/al;}
  const round=n=>Math.round(n*100)/100;
  return {visible:round(seen/all),contrast:round(seen?diff/seen:0),dp:Math.max(0,Math.round(Math.sqrt(Math.max(0,r-l)*Math.max(0,b-t))*unit))};}
function build(scene){const {name,size,dp=360,back,things}=scene,[W,H]=size,dir=`out/${name}`;
  const names=things.filter(t=>t.find).map(t=>t.name);if(new Set(names).size<names.length)throw Error('two things to find share a name');
  fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
  const put=t=>()=>at(at(t.draw(),-128,-128),t.x,t.y,t.s??1,t.r??0);
  const under=[layer(back,size)],lifted=[];
  for(const t of things){const a={name:t.name,find:t.find,...layer(put(t),size)};(t.find||lifted.some(b=>touch(a,b))?lifted:under).push(a);}
  lifted.filter(a=>!a.find).forEach((a,i)=>a.name=`over${i}`);
  const layers=[{name:'back',x:0,y:0,w:W,h:H,px:Buffer.from(mix(under,0,0,W,H).map(Math.round))},...lifted];
  const rows=layers.map((a,i)=>{save(`${dir}/${a.name}.png`,a.px,a.w,a.h);const {px,...row}=a;return a.find?{...row,...measure(layers,i,dp/W)}:row;});
  save(`out/${name}.png`,Buffer.from(mix(layers,0,0,W,H).map(Math.round)),W,H);
  fs.writeFileSync(`${dir}/scene.json`,JSON.stringify({name,size,layers:rows},null,1));
  const hard=rows.filter(r=>r.find&&Object.keys(MIN).some(k=>r[k]<MIN[k]));
  console.log(`${name}: ${names.length} to find, ${layers.length} layers with ${(layers.reduce((n,a)=>n+a.w*a.h,0)/W/H).toFixed(1)} times the scene's pixels`);
  for(const r of rows)if(r.find)console.log(`  ${r.name}: visible ${r.visible} contrast ${r.contrast} ${r.dp} dp${hard.includes(r)?' HARD TO SEE':''}${r.x<=0||r.y<=0||r.x+r.w>=W||r.y+r.h>=H?' CUT BY THE EDGE':''}`);
  return rows;}
module.exports={build};
if(require.main===module)for(const f of process.argv.slice(2))build(require(require('path').resolve(f)));
