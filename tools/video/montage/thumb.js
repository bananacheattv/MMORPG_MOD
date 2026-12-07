const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.resolve(__dirname,'index.html'));
const tl={segments:[{clip:'boss',in:+process.argv[3]||2.2,speed:0,dur:2,punch:0,flash:false,zoom:[1.12,1.12],frames:fs.readdirSync(path.join(__dirname,'frames/boss')).length}],
 captions:[{t0:0,t1:2,text:"Un *vrai *MMORPG",size:150,y:990,all:true},{t0:0,t1:2,text:"dans Minecraft",size:86,y:1335,all:true},
           {t0:0,t1:2,text:"",y:1250,all:true,chip:"Boss · Donjons · Montures · Classes",chipY:1470}]};
await p.evaluate(tl=>window.setTimeline(tl),tl);await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>window.renderFrame(15));
await p.evaluate(()=>{const w=document.getElementById('wm');w.style.height='190px';w.style.top='190px';w.style.opacity=1;document.getElementById('grade').style.opacity=.3});
await p.screenshot({path:process.argv[2]});await b.close();})();
