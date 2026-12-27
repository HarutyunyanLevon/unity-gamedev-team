// node sheet.js out.png cols file...   a contact sheet on board cells; S = cell size, BG and CELL = colours
const fs=require('fs');const {Resvg}=require('@resvg/resvg-js');
const [,,out,cols,...fsn]=process.argv;const S=+process.env.S||150,C=+cols,R=Math.ceil(fsn.length/C);
fs.writeFileSync(out,new Resvg(`<svg xmlns="http://www.w3.org/2000/svg" width="${C*S+20}" height="${R*S+20}"><rect width="100%" height="100%" fill="${process.env.BG||"#4a2370"}"/>${fsn.map((f,i)=>{const x=10+i%C*S,y=10+(i/C|0)*S;return `<rect x="${x+4}" y="${y+4}" width="${S-8}" height="${S-8}" rx="22" fill="${process.env.CELL||"#5f348a"}"/><image x="${x+9}" y="${y+7}" width="${S-18}" height="${S-18}" href="data:image/png;base64,${fs.readFileSync(f).toString('base64')}"/>`}).join('')}</svg>`).render().asPng());
