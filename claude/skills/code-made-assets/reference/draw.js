// node draw.js file...   every file exports { all: { name: () => svg } }; pictures land in out/
const {save}=require('./lib');const fs=require('fs');fs.mkdirSync('out',{recursive:true});
for(const f of process.argv.slice(2))for(const [k,d] of Object.entries(require('./'+f).all))save(`out/${k}.png`,d);
