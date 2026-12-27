const {rr,c}=require('./lib');const box=k=>()=>rr(0,0,256,256,0,k);
const s={name:'t',size:[720,1000],back:()=>rr(0,0,720,1000,0,'#808080'),things:[
{name:'half',draw:box('#ff0000'),x:200,y:200,s:.5,find:true},{name:'cover',draw:box('#0000ff'),x:232,y:200,s:.5},
{name:'grey',draw:box('#848484'),x:500,y:500,s:.5,find:true},{name:'tiny',draw:()=>c(128,128,128,'#fff'),x:100,y:800,s:.1,find:true},
{name:'alone',draw:box('#00ff00'),x:80,y:950,s:.2},
{name:'free',draw:()=>c(128,128,128,'#fff'),x:500,y:800,s:1,find:true}]};
module.exports=s;
if(require.main===module){const assert=require('assert');const r=Object.fromEntries(require('./scene').build(s).map(x=>[x.name,x]));
assert.equal(r.half.visible,.25);assert(r.half.contrast>.45&&r.half.contrast<.55);assert(r.grey.contrast<.03);assert.equal(r.grey.visible,1);assert(r.tiny.dp<15);assert.deepEqual(Object.keys(r),['back','half','over0','grey','tiny','free']);assert.equal(r.free.x,372);assert.equal(r.free.w,256);console.log('ok',r)}
