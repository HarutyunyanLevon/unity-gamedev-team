// Writes pictures with their .meta, folders and atlases straight into a Unity project, with guids that stay the same. Usage from your script in Tools/<game>:
//   const u=require('./unity')('../..','Assets/UI/Icons/coin.png');                 // a sprite with the right import settings, made by Unity: its .meta is the pattern
//   u.picture('Assets/Game/Art/Pieces/bee.png',[256,256,()=>'...svg...',[128,119]]); // size, draw function, pivot in px from the top left (or none); 4th argument true = may touch its border
//   u.atlas('Assets/Game/Art/Game.spriteatlasv2',['Assets/Game/Art/Pieces'],'Assets/UI/UI.spriteatlasv2'); u.done();
// A .meta that exists stays as it is: import settings changed in Unity are kept. The pivot is then checked, not written.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),{Resvg}=require('@resvg/resvg-js'),{svg}=require('./lib');
module.exports=(root,like)=>{
 const abs=p=>path.join(root,p),read=p=>fs.readFileSync(abs(p),'utf8'),md5=s=>crypto.createHash('md5').update(s).digest('hex'),area={};
 const guid=p=>fs.existsSync(abs(p+'.meta'))?/^guid: (\w+)/m.exec(read(p+'.meta'))[1]:md5(path.basename(path.resolve(root))+':'+p);
 const write=(p,data)=>{fs.mkdirSync(path.dirname(abs(p)),{recursive:true});fs.writeFileSync(abs(p),data);};
 const meta=(p,text)=>{if(!fs.existsSync(abs(p+'.meta')))write(p+'.meta',text.replace(/^guid: \w+/m,'guid: '+guid(p)));};
 const folders=p=>{for(let d=path.posix.dirname(p);d!=='Assets';d=path.posix.dirname(d)){fs.mkdirSync(abs(d),{recursive:true});meta(d,'fileFormatVersion: 2\nguid: 0\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n');}};
 return {guid,
  picture(p,[w,h,draw,pivot],touches=false,options={}){ // options go to resvg, such as {font:{fontFiles:[...],loadSystemFonts:false}}
   if(Math.max(w,h)>2048)throw Error(p+': over 2048 px, Unity would shrink it');
   const im=new Resvg(svg(draw,[w,h],false,[w,h]),options).render(),px=im.pixels;
   if(!touches)for(let y=0;y<h;y++)for(let x=0;x<w;x+=y%(h-1)?w-1:1)if(px[(y*w+x)*4+3]>8)throw Error(`${p} is cut at ${x},${y}`);
   const at=pivot?`{x: ${+(pivot[0]/w).toFixed(5)}, y: ${+(1-pivot[1]/h).toFixed(5)}}`:null;
   folders(p);write(p,im.asPng());area[p]=(w+4)*(h+4);
   meta(p,read(like+'.meta').replace(/spriteID: \w+/,'spriteID: '+md5(p+'#sprite').slice(0,16)+'0800000000000000').replace(/^(  alignment: ).*/m,'$1'+(at?9:0)).replace(/^(  spritePivot: ).*/m,'$1'+(at||'{x: 0.5, y: 0.5}')));
   if(at&&!read(p+'.meta').includes('spritePivot: '+at))console.log(`${p}: the pivot in its .meta is not ${at}`);},
  atlas(p,parts,pattern){ // parts = folders or pictures, pattern = an atlas that Unity made
   const fill=Object.keys(area).filter(q=>parts.some(d=>q===d||q.startsWith(d+'/'))).reduce((s,q)=>s+area[q],0)/2048**2;
   if(fill>.9)console.log(`${p}: about ${fill.toFixed(1)} pages of 2048`); // shortcut: by area only, Unity's packing preview shows the truth
   if(!/    packables:\r?\n    - /.test(read(pattern)))throw Error(pattern+' packs nothing itself, take another pattern');
   folders(p);write(p,read(pattern).replace(/(    packables:\r?\n)(?:    - .*\r?\n)+/,(_,h)=>h+parts.map(f=>`    - {fileID: ${f.endsWith('.png')?21300000:102900000}, guid: ${guid(f)}, type: 3}\n`).join('')));meta(p,read(pattern+'.meta'));},
  done(){const seen={},walk=d=>fs.readdirSync(d,{withFileTypes:true}).forEach(f=>{const q=path.join(d,f.name);if(f.isDirectory())return walk(q);if(!q.endsWith('.meta'))return;
    const g=/^guid: (\w+)/m.exec(fs.readFileSync(q,'utf8'))[1];if(seen[g])throw Error(`one guid twice: ${q}, ${seen[g]}`);seen[g]=q;});
   walk(abs('Assets'));console.log(Object.keys(area).length,'pictures, nothing cut, all guids different');}};
};
