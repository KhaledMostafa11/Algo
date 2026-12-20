// Real offline Edge/Chromium layout, navigation, fullscreen and DP checks.
// Set RUNTIME_NODE_MODULES to an installed Node packages directory with playwright.
import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const root=path.resolve(import.meta.dirname,'..');
const packages=process.env.RUNTIME_NODE_MODULES;
if(!packages)throw new Error('Set RUNTIME_NODE_MODULES to existing packages including playwright.');
const {chromium}=await import(pathToFileURL(path.join(packages,'playwright/index.mjs')).href);
const dir=path.join(root,'build/html-slides');await fs.mkdir(dir,{recursive:true});
const executablePath=process.env.BROWSER_EXE||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const browser=await chromium.launch({headless:true,executablePath,args:['--no-first-run']});
const context=await browser.newContext({viewport:{width:1600,height:1000},offline:true});
const page=await context.newPage();
const errors=[],requests=[];page.on('pageerror',e=>errors.push(e.message));
page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url());});
const report={html_sha256:createHash('sha256').update(await fs.readFile(path.join(root,'submission/Peptide_Sequencing_Presentation.html'))).digest('hex'),browser:browser.version(),offline:true,slide_count:0,slides:[],page_errors:errors,network_requests:requests};
try{
 await page.goto(pathToFileURL(path.join(root,'submission/Peptide_Sequencing_Presentation.html')).href);
 await page.evaluate(()=>document.fonts.ready);
 assert.equal(await page.locator('.slide').count(),16);report.slide_count=16;
 for(let i=0;i<16;i++){
  await page.evaluate(i=>window.deck.showSlide(i),i);await page.waitForTimeout(350);
  const measurement=await page.locator('.slide.active').evaluate(s=>{
   const footer=s.querySelector('footer').getBoundingClientRect();
   const rect=s.getBoundingClientRect();const issues=[];
   const body=s.querySelector('.slide-body').getBoundingClientRect();
   for(const e of s.querySelectorAll('.slide-body p,.slide-body li,.slide-body h3,.slide-body table,.slide-body svg,.slide-body img,.slide-body .strip,.slide-body .sequence,.slide-body .team,.slide-body .rules,.slide-body .pipeline')){
    const r=e.getBoundingClientRect();
    if(r.bottom>footer.top-4||r.right>rect.right-20||r.left<rect.left+20)
      issues.push({tag:e.tagName,text:e.textContent.trim().slice(0,75),bottom:r.bottom,footer:footer.top,right:r.right,edge:rect.right});
   }
   for(const e of s.querySelectorAll('h1,h2,.subtitle,.slide-body div,.slide-body p,.slide-body li')){
    if(e instanceof HTMLElement&&e.clientWidth&&e.scrollWidth>e.clientWidth+3)
      issues.push({tag:e.tagName,text:e.textContent.trim().slice(0,75),horizontal_overflow:e.scrollWidth-e.clientWidth});
   }
   return {title:s.querySelector('h1,h2').textContent,body_height:body.height,issues};
  });
  report.slides.push({slide:i+1,...measurement});
  await page.locator('#stage').screenshot({path:path.join(dir,`slide-${String(i+1).padStart(2,'0')}.png`)});
 }
 await page.evaluate(()=>window.deck.showSlide(0));await page.keyboard.press('ArrowRight');assert.equal(await page.evaluate(()=>deck.index),1);
 await page.keyboard.press('Space');assert.equal(await page.evaluate(()=>deck.index),2);
 await page.keyboard.press('ArrowLeft');assert.equal(await page.evaluate(()=>deck.index),1);
 await page.locator('#next').click();assert.equal(await page.evaluate(()=>deck.index),2);
 await page.locator('#prev').click();assert.equal(await page.evaluate(()=>deck.index),1);
 await page.keyboard.press('Home');assert.equal(await page.evaluate(()=>deck.index),0);
 await page.keyboard.press('End');assert.equal(await page.evaluate(()=>deck.index),15);report.keyboard_and_buttons='PASS';
 await page.keyboard.press('n');assert.equal(await page.locator('#notes').isVisible(),true);
 assert.match(await page.locator('#notes-title').textContent(),/Slide 16/);
 await page.locator('#closeNotes').click();assert.equal(await page.locator('#notes').isVisible(),false);report.presenter_notes='PASS';
 await page.evaluate(()=>{window.savedPrint=window.print;window.printCalls=0;window.print=()=>window.printCalls++;});
 await page.keyboard.press('p');await page.locator('#print').click();assert.equal(await page.evaluate(()=>window.printCalls),2);
 await page.evaluate(()=>{window.print=window.savedPrint;delete window.savedPrint;});report.print_keyboard_and_button='PASS';
 await page.evaluate(()=>window.deck.showSlide(9));
 for(let step=0;step<4;step++){
  const actual=await page.locator('#dp-table tbody').evaluate(body=>Array.from(body.rows,row=>Array.from(row.querySelectorAll('td'),c=>Number(c.textContent))));
  const expected=await page.evaluate(step=>deck.data.snapshots[step].table,step);assert.deepEqual(actual,expected);
  await page.locator('#stage').screenshot({path:path.join(dir,`dp-step-${step}.png`)});
  if(step<3)await page.locator('#dpNext').click();
 }
 const final=await page.locator('#dp-table tbody').evaluate(body=>Array.from(body.rows,row=>Array.from(row.querySelectorAll('td'),c=>Number(c.textContent))));
 assert.deepEqual(final,await page.evaluate(()=>deck.data.final_table));
 assert.equal(await page.locator('[data-dp-edge].edge-on').count(),3);
 assert.equal(await page.locator('#dpNext').isDisabled(),true);
 await page.locator('#dpPrev').click();assert.equal(await page.evaluate(()=>deck.dpStep),2);
 await page.locator('#dpReset').click();assert.equal(await page.evaluate(()=>deck.dpStep),0);report.dp_replay_and_final_table='PASS';
 await page.locator('#fullscreen').click();await page.waitForFunction(()=>!!document.fullscreenElement);report.fullscreen='PASS';
 await page.keyboard.press('f');await page.waitForFunction(()=>!document.fullscreenElement);
 report.viewports=[];
 for(const [width,height]of [[1280,720],[1920,1080],[1024,768],[390,844]]){
  await page.setViewportSize({width,height});await page.waitForTimeout(100);
  const b=await page.locator('#stage').boundingBox();assert.ok(b.x>=-1&&b.y>=-1&&b.x+b.width<=width+1&&b.y+b.height<=height+1,JSON.stringify(b));
  report.viewports.push({width,height,stage_fits:true});
 }
 await page.setViewportSize({width:1600,height:1000});
 await page.evaluate(()=>deck.renderDP(1));
 await page.pdf({path:path.join(root,'build/html-presentation-print.pdf'),printBackground:true,preferCSSPageSize:true});
 report.print_pdf='build/html-presentation-print.pdf';
 const images=await page.locator('img').evaluateAll(images=>images.every(i=>i.complete&&i.naturalWidth>0));assert.ok(images);report.embedded_images='PASS';
 assert.equal(requests.length,0);assert.equal(errors.length,0);
 report.transitions=await page.locator('.slide.active').evaluate(e=>getComputedStyle(e).transitionDuration);
 await page.emulateMedia({reducedMotion:'reduce'});
 assert.match(await page.locator('.slide.active').evaluate(e=>getComputedStyle(e).transitionDuration),/^0s/);report.reduced_motion='PASS';
 report.passed=report.slides.every(s=>s.issues.length===0);
}catch(error){report.failure=error.stack;report.passed=false;}
finally{await browser.close();}
await fs.writeFile(path.join(root,'peptide_dp/results/html_presentation_verification.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report,null,2));
if(!report.passed)process.exitCode=1;
