const {chromium}=require('playwright');
const {spawn}=require('node:child_process');const fs=require('node:fs');const os=require('node:os');const path=require('node:path');const assert=require('node:assert/strict');
(async()=>{
 const server=spawn('python3',['-m','brainhub','--port','18768','--ao-lab','.brainhub/bin/ao']);let browser;let records=[];server.stderr.pipe(process.stderr);
 try{
 await new Promise((resolve,reject)=>{server.stdout.once('data',resolve);server.once('exit',c=>reject(Error('server '+c)));});
 browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
 const page=await browser.newPage();await page.goto('http://127.0.0.1:18768');await page.waitForFunction(()=>online&&!busy);
 const snapshot=()=>page.evaluate(()=>JSON.parse(JSON.stringify(state)));
 let selections=0;const began=Date.now();
 const send=async(label)=>{
  await page.keyboard.up('a');await page.keyboard.up('d');
  if(label==='neutral'){
   await page.waitForFunction(()=>state.armed&&!busy,{},{timeout:15000});
  }else{
   const key=label==='next'?'a':'d';await page.keyboard.down(key);
   await page.waitForFunction(()=>!state.armed&&!busy,{},{timeout:15000});
   await page.keyboard.up(key);selections++;
  }
  const s=await snapshot();assert(!s.unresolved,s.note);return s;
 };
 const choose=async(id)=>{let s=await snapshot();let ids=s.menu.map(m=>m.id);assert(ids.includes(id),JSON.stringify({id,ids,note:s.note}));let steps=(ids.indexOf(id)-s.cursor+ids.length)%ids.length;for(let i=0;i<steps;i++){await send('neutral');await send('next');}await send('neutral');return send('select');};
 const confirm=async(id)=>{await choose(id);return choose('confirm');};
 const switchTo=async(id)=>{await choose('sessions');await choose(id);};
 const planner=(await snapshot()).selected;
 for(let cycle=0;cycle<1;cycle++){
 await page.setViewportSize({width:Number(process.env.STREAM_WIDTH||1350),height:920});await page.locator('#source').selectOption('stream');await page.waitForFunction(()=>!busy);
 const first=(await confirm('delegate')).selected;await switchTo(planner);const second=(await confirm('delegate')).selected;await choose('stop');await switchTo(first);
 await choose('ask');await choose('allow');await choose('back');await confirm('allow');await choose('advance');await choose('diff');await choose('back');await confirm('review');await choose('advance');await switchTo(first);await confirm('revise');await choose('advance');await choose('diff');await choose('back');await confirm('review');await choose('advance');await switchTo(first);const s=await confirm('accept');assert(s.sessions.find(x=>x.id===first).accepted);assert.equal(s.sessions.find(x=>x.id===second).status,'dihentikan');records.push({cycle:cycle+1,status:'pass',selections,seconds:(Date.now()-began)/1000,width:Number(process.env.STREAM_WIDTH||1350)});console.log(JSON.stringify(records.at(-1)));await switchTo(planner);
 }
 }finally{if(browser)await browser.close();const stopped=(server.exitCode!==null||server.signalCode!==null)?Promise.resolve():new Promise(r=>server.once('exit',r));if(server.exitCode===null&&server.signalCode===null)server.kill('SIGINT');await stopped;fs.writeFileSync('output/testing/browser-stream-'+(process.env.STREAM_WIDTH||1350)+'-results.json',JSON.stringify(records,null,2));}
})().catch(e=>{console.error(e);process.exitCode=1});
