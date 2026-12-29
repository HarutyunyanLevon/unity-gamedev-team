// Small helpers for drawing game pictures as SVG. 256 units a picture. Needs @resvg/resvg-js.
const { Resvg } = require('@resvg/resvg-js'); const fs = require('fs');
const SHADOW = process.env.SHADOW || "#1c0f33"; // the game's darkest colour
let n = 0, defs = [], deep = 0;
const id = () => 'lib' + n++; // your own ids can't meet these
const lin = (stops, x1=0,y1=0,x2=0,y2=1) => { const i=id(); defs.push(`<linearGradient id="${i}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}">${st(stops)}</linearGradient>`); return `url(#${i})`; };
const rad = (stops, cx=.4,cy=.32,r=.75) => { const i=id(); defs.push(`<radialGradient id="${i}" cx="${cx}" cy="${cy}" r="${r}">${st(stops)}</radialGradient>`); return `url(#${i})`; };
const st = s => s.map((c,k)=>Array.isArray(c)?`<stop offset="${c[0]}" stop-color="${c[1]}" ${c[2]!=null?`stop-opacity="${c[2]}"`:''}/>`:`<stop offset="${k/(s.length-1)}" stop-color="${c}"/>`).join('');
const p = (d, fill, x='') => `<path d="${d}" fill="${fill}" ${x}/>`;
const line = (d, c, w, x='') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
const c = (x,y,r,fill,e='') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" ${e}/>`;
const el = (x,y,rx,ry,fill,e='') => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill}" ${e}/>`;
const rr = (x,y,w,h,r,fill,e='') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" ${e}/>`;
const g = (inner, t='', x='') => `<g transform="${t}" ${x}>${inner}</g>`;
const at = (inner,x,y,s=1,r=0) => g(inner,`translate(${x} ${y}) rotate(${r}) scale(${s})`);
// Seeded, so that a picture is the same each time.
const rng = s => () => (s = Math.imul(s ^ s>>>15, 2246822519) + 0x9e3779b9 | 0, ((s ^ s>>>13)>>>0)/4294967296);
// size and view: a number for a square, or [width, height]
function svg(draw, size=256, shadow=true, view=256) {
  const [w,h]=[size].flat().length>1?size:[size,size], [vw,vh]=[view].flat().length>1?view:[view,view];
  const outer = defs; if (!deep++) n = 0; // a picture inside a picture goes on counting
  defs = []; let body, own; try { body = draw(); own = defs; } finally { defs = outer; deep--; }
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${vw} ${vh}"><defs>${own.join('')}<filter id="libsh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="5" flood-color="${SHADOW}" flood-opacity=".45"/></filter></defs>${shadow?`<g filter="url(#libsh)">${body}</g>`:body}</svg>`;
}
// The same light on everything, from the upper left: rim light, shade inside the outline, shadow on what is behind. far 0..1 = how deep in the shade.
// Give it a thing that is already turned, or its light turns too.
const lit=(q,{far=0,drop=[9,12],soft=6,sh=.5,k=1,cool=0}={})=>{const i='libL'+n++,a=1-far*.52,f=n=>n.toFixed(3);
 return `<filter id="${i}" x="-25%" y="-25%" width="160%" height="165%" color-interpolation-filters="sRGB">
<feColorMatrix in="SourceGraphic" type="matrix" values="${f(a)} 0 0 0 ${f(far*.075)} 0 ${f(a*(1-far*.12))} 0 0 ${f(far*.02)} 0 0 ${f(a*(1-far*.02))} 0 ${f(far*.11)} 0 0 0 1 0" result="G"/>
<feMorphology in="SourceAlpha" operator="erode" radius="${3.6*k}" result="N"/><feGaussianBlur in="N" stdDeviation="${4.5*k}" result="B"/><feOffset in="B" dx="${-9*k}" dy="${-10*k}" result="O"/><feComposite in="N" in2="O" operator="out" result="C"/><feFlood flood-color="${SHADOW}" flood-opacity=".5"/><feComposite in2="C" operator="in" result="D"/>
<feOffset in="B" dx="${7*k}" dy="${8*k}" result="P"/><feComposite in="N" in2="P" operator="out" result="Q"/><feFlood flood-color="#ffe3a0" flood-opacity="${f(.5*(1-far*.75))}"/><feComposite in2="Q" operator="in" result="R"/>
<feGaussianBlur in="SourceAlpha" stdDeviation="${soft}"/><feOffset dx="${drop[0]}" dy="${drop[1]}" result="T"/><feFlood flood-color="${SHADOW}" flood-opacity="${sh}"/><feComposite in2="T" operator="in" result="U"/>
<feMerge><feMergeNode in="U"/><feMergeNode in="G"/><feMergeNode in="D"/><feMergeNode in="R"/></feMerge></filter><g filter="url(#${i})">${q}</g>`;};
const save = (file, draw, size, shadow, view) => fs.writeFileSync(file, new Resvg(svg(draw,size,shadow,view)).render().asPng());
module.exports = { lin,rad,p,line,c,el,rr,g,at,rng,svg,lit,save };
