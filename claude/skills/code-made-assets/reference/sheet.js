// node sheet.js out.png cols file...    a contact sheet on board cells; S = cell size, BG and CELL = colours
// node sheet.js out.png proof file...   one column a picture: small, black shape, dark, grey, without red, without green, half covered
const fs=require('fs');const {Resvg}=require('@resvg/resvg-js');
const [,,out,cols,...fsn]=process.argv,BG=process.env.BG||"#4a2370",CELL=process.env.CELL||"#5f348a",N=fsn.length;
const href=f=>`data:image/png;base64,${fs.readFileSync(f).toString('base64')}`,img=(f,x,y,s,e='')=>`<image x="${x}" y="${y}" width="${s}" height="${s}" href="${href(f)}" ${e}/>`;
const save=(w,h,body)=>fs.writeFileSync(out,new Resvg(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}"><rect width="100%" height="100%" fill="${BG}"/>${body}</svg>`).render().asPng());
if(cols!=='proof'){const S=+process.env.S||150,C=+cols;save(C*S+20,Math.ceil(N/C)*S+20,fsn.map((f,i)=>{const x=10+i%C*S,y=10+(i/C|0)*S;return `<rect x="${x+4}" y="${y+4}" width="${S-8}" height="${S-8}" rx="22" fill="${CELL}"/>`+img(f,x+9,y+7,S-18);}).join(''));}
else{const S=+process.env.S||90,P=S+10,m=(...r)=>r.map(q=>q.join(' ')+' 0 0').join(' ')+' 0 0 0 1 0',g=[.3,.59,.11];let y=10;
 const F={black:'0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0',dark:m([.55,0,0],[0,.5,0],[0,0,.6]),grey:m(g,g,g),nored:m([.152,1.053,-.205],[.115,.786,.099],[-.004,-.048,1.052]),nogreen:m([.367,.861,-.228],[.28,.673,.047],[-.012,.043,.969])};
 const row=(f,h=P)=>{const r=fsn.map((n,i)=>f(n,10+i*P,y)).join('');y+=h;return r;};
 const body=Object.entries(F).map(([k,v])=>`<filter id="${k}" ${k[0]==='n'?'':'color-interpolation-filters="sRGB"'}><feColorMatrix values="${v}"/></filter>`).join('')
  +row((n,x,y)=>img(n,x,y,S))+row((n,x,y)=>img(n,x+S/4,y,S/2),S/2+10)+row((n,x,y)=>`<rect x="${x}" y="${y}" width="${S}" height="${S}" fill="#eee"/>`+img(n,x,y,S,'filter="url(#black)"'))
  +['dark','grey','nored','nogreen'].map(k=>row((n,x,y)=>img(n,x,y,S,`filter="url(#${k})"`))).join('')
  +[[0,0,.5,1],[.5,0,.5,1],[0,0,1,.5],[0,.5,1,.5]].map(([a,b,w,h])=>row((n,x,y)=>img(n,x,y,S)+`<rect x="${x+a*S}" y="${y+b*S}" width="${w*S}" height="${h*S}" fill="${CELL}"/>`)).join('');
 save(N*P+10,y,body);}
