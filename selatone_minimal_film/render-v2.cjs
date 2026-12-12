const {chromium}=require('playwright-core');
const {spawn}=require('child_process');
const {once}=require('events');
const path=require('path');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/tmp/chromium',args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
 const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 await page.goto('file://'+path.join(__dirname,process.env.HTML||'index.html')); await page.evaluate(()=>document.fonts.ready); await page.evaluate(()=>window.seek(0));
 if(process.argv.includes('--probe')){const fs=require('fs');fs.mkdirSync(path.join(__dirname,'probe'),{recursive:true});for(let i=0;i<40;i++){await page.evaluate(t=>window.seek(t),i*.5+.25);await page.screenshot({path:path.join(__dirname,'probe',String(i).padStart(2,'0')+'.jpg'),type:'jpeg',quality:78});}await browser.close();return;}
 const ff=process.env.FFMPEG;if(!ff)throw Error('Set FFMPEG to an ffmpeg executable');
 const out=path.resolve(__dirname,process.env.OUTPUT||'../deliverables/selatone_minimal_silent.mp4');
 const proc=spawn(ff,['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate','180','-c:v','mjpeg','-i','pipe:0','-vf',"tmix=frames=3:weights='1 1 1',select='eq(mod(n,3),2)',setpts=N/(60*TB)",'-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','veryfast','-r','60','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
 const exited=new Promise((resolve,reject)=>{proc.on('error',reject);proc.on('close',code=>code===0?resolve():reject(Error('ffmpeg exit '+code)))});
 for(let i=0;i<1200;i++){for(let off of [-1/240,0,1/240]){let t=Math.max(0,Math.min(19.999999,i/60+off));await page.evaluate(t=>window.seek(t),t);let b=await page.screenshot({type:'jpeg',quality:90});if(!proc.stdin.write(b)) await once(proc.stdin,'drain');} if(i%120===0)console.log('rendered',i,'/1200');}
 proc.stdin.end();await exited;await browser.close();console.log('Saved',out);
})().catch(e=>{console.error(e);process.exit(1)});
