const {chromium}=require('playwright');
const {spawn,execFileSync}=require('node:child_process');const fs=require('node:fs');const os=require('node:os');const path=require('node:path');const assert=require('node:assert/strict');
(async()=>{
 const server=spawn('python3',['-m','brainhub','--port','18768','--ao-lab','.brainhub/bin/ao']);let browser;let records=[];server.stderr.pipe(process.stderr);
 try{
 await new Promise((resolve,reject)=>{server.stdout.once('data',resolve);server.once('exit',c=>reject(Error('server '+c)));});
 browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
 const page=await browser.newPage();await page.goto('http://127.0.0.1:18768');await page.waitForFunction(()=>online&&!busy);
 const snapshot=()=>page.evaluate(()=>JSON.parse(JSON.stringify(state)));
 const send=async(label)=>{await page.locator(`[data-signal="${label}"]`).click();await page.waitForFunction(()=>!busy);let s=await snapshot();assert(!s.unresolved,s.note);return s;};
 const choose=async(id)=>{let s=await snapshot();let ids=s.menu.map(m=>m.id);assert(ids.includes(id),JSON.stringify({id,ids,note:s.note}));let steps=(ids.indexOf(id)-s.cursor+ids.length)%ids.length;for(let i=0;i<steps;i++){await send('neutral');await send('next');}await send('neutral');return send('select');};
 const confirm=async(id)=>{await choose(id);return choose('confirm');};
 const switchTo=async(id)=>{await choose('sessions');await choose(id);};
 const planner=(await snapshot()).selected;
 const completed=Number(process.env.COMPLETED_SESSIONS||0);
 for(let i=0;i<completed;i++){await confirm('delegate');await choose('advance');await switchTo(planner);}
 const resources=()=>{
  const rows=execFileSync('ps',['-axo','pid=,ppid=,%cpu=,rss='],{encoding:'utf8'}).trim().split('\n').map(l=>l.trim().split(/\s+/).map(Number));
  const owned=new Set([process.pid]);for(let pass=0;pass<10;pass++)for(const [pid,parent] of rows)if(owned.has(parent))owned.add(pid);
  const used=rows.filter(r=>owned.has(r[0]));return {cpu_percent:used.reduce((n,r)=>n+r[2],0),rss_kib:used.reduce((n,r)=>n+r[3],0),processes:used.length};
 };
 let workers=0;
 for(const count of [1,2,4]){
 while(workers<count){await confirm('delegate');workers++;await switchTo(planner);}
 for(const tabs of [1,2]){
 let other;
 if(tabs===2){other=await browser.newPage();await other.goto('http://127.0.0.1:18768');await other.waitForFunction(()=>online&&!busy);await page.evaluate(()=>reconnect());}
 const times=[];
 for(let i=0;i<100;i++){
 await send('neutral');
 times.push(await page.evaluate(async()=>{const t=performance.now();await input('next');await new Promise(requestAnimationFrame);return performance.now()-t;}));
 }
 times.sort((a,b)=>a-b);records.push({...resources(),completed,tabs,phase:'intent',workers:count,n:100,p95_ms:times[94],max_ms:times[99],status:times[94]<250?'pass':'fail'});
 assert(times[94]<250,JSON.stringify(records.at(-1)));
 await page.locator('#source').selectOption('stream');await page.waitForFunction(()=>!busy);await page.evaluate(()=>document.querySelector('#experiment').open=true);await page.locator('#stimulus').click();await page.waitForTimeout(5000);
 records.push({...resources(),completed,tabs,workers:count,phase:'stream and stimulus',status:'measured'});
 await page.locator('#source').selectOption('intent');await page.waitForFunction(()=>!busy);
 if(other)await other.close();
 }
 }
 }finally{if(browser)await browser.close();const stopped=(server.exitCode!==null||server.signalCode!==null)?Promise.resolve():new Promise(r=>server.once('exit',r));if(server.exitCode===null&&server.signalCode===null)server.kill('SIGINT');await stopped;fs.writeFileSync('output/testing/browser-load-'+(process.env.COMPLETED_SESSIONS||0)+'-results.json',JSON.stringify(records,null,2));}
})().catch(e=>{console.error(e);process.exitCode=1});
