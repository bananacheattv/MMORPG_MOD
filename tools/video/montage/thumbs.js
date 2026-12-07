// node thumbs.js config.json : une miniature par entree {out, clip, in, l1, l2, chip}
const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
(async()=>{const cfg=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const b=await chromium.launch();
for(const c of cfg){const W=c.w||1080,H=c.h||1920;const p=await b.newPage({viewport:{width:W,height:H}});
await p.goto('file://'+path.resolve(__dirname,'index.html'));
const big=c.size||150, y=c.y||(H>W?990:560);
const tl={w:W,h:H,segments:[{clip:c.clip,in:c.in,speed:0,dur:2,punch:0,flash:false,zoom:[1.1,1.1],frames:fs.readdirSync(path.join(__dirname,'frames',c.clip)).length}],
 captions:[{t0:0,t1:2,text:c.l1,size:big,y,all:true},{t0:0,t1:2,text:c.l2||'',size:Math.round(big*.44),y:y+big*2.3,all:true},
           {t0:0,t1:2,text:'',y,all:true,chip:c.chip,chipY:y+big*3.35}]};
await p.evaluate(tl=>window.setTimeline(tl),tl);await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>window.renderFrame(15));
await p.evaluate(H=>{const w=document.getElementById('wm');w.style.height=(H>1200?190:130)+'px';w.style.top=(H>1200?190:60)+'px';w.style.opacity=1;document.getElementById('grade').style.opacity=.3},H);
await p.screenshot({path:c.out});await p.close();console.log(c.out)}
await b.close();})();
