// Editable local PPTX from the same measured content as the companion PDF.
// Set ARTIFACT_TOOL_ROOT to an existing @oai/artifact-tool installation.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=path.resolve(import.meta.dirname,'..');
const moduleRoot=process.env.ARTIFACT_TOOL_ROOT;
if(!moduleRoot)throw new Error('Set ARTIFACT_TOOL_ROOT to the installed @oai/artifact-tool directory.');
const {Presentation,PresentationFile}=await import(pathToFileURL(path.join(moduleRoot,'dist/artifact_tool.mjs')).href);
const presentation=Presentation.create({slideSize:{width:1280,height:720}});
const content=JSON.parse(await fs.readFile(path.join(root,'peptide_dp/deliverables/slide_content.json'),'utf8'));
const out=path.join(root,'peptide_dp/deliverables');const build=path.join(root,'build/slides');await fs.mkdir(build,{recursive:true});
function text(slide,name,value,left,top,width,height,size=20,bold=false,color='#153e56'){
 const sh=slide.shapes.add({name,geometry:'textbox',position:{left,top,width,height},fill:'none',line:{style:'solid',fill:'none',width:0}});
 sh.text=value;sh.text.style={fontFamily:'Arial',fontSize:`${size}pt`,bold,color};return sh;
}
function line(slide,name,x,y,width,color='#bb4e32'){
 slide.shapes.add({name,geometry:'rect',position:{left:x,top:y,width,height:3},fill:color,line:{style:'solid',fill:'none',width:0}});
}
for(const [i,s] of content.entries()){
 const slide=presentation.slides.add();slide.background.fill='#f6fafb';
 text(slide,'Title',s.title,60,55,1160,105,32,true);
 const body=Array.isArray(s.body)?s.body.join('\n\n'):s.body;
 const visual=Boolean(s.figure||['table','graph','recurrence','scored'].includes(s.kind));
 text(slide,'Body',body,60,190,visual?535:1120,420,20);
 text(slide,'Footer','SBES 252 - Dynamic programming in biomedical applications',60,677,1100,20,10);
 if(i)text(slide,'Page number',String(i+1),1200,677,40,20,10);
 if(s.figure){
  const bytes=await fs.readFile(path.join(root,'peptide_dp',s.figure));
  slide.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/png',fit:'contain',position:{left:640,top:205,width:585,height:390}});
 }else if(s.kind==='table'){
  const cells=[['i / j','0','1','2'],['0','1','0','0'],['1','1','0','1'],['2','0','0','0']];
  for(let r=0;r<4;r++)for(let c=0;c<4;c++){
   slide.shapes.add({name:`Cell ${r} ${c}`,geometry:'rect',position:{left:660+c*115,top:240+r*70,width:115,height:70},fill:r===0?'#dcebf2':'#ffffff',line:{style:'solid',fill:'#9aafb9',width:1}});
   text(slide,`Cell text ${r} ${c}`,cells[r][c],678+c*115,250+r*70,90,50,22);
  }
 }else if(s.kind==='graph'){
  const xs=[660,755,850,945,1040,1155];const names=['x0','x1','x2','y2','y1','y0'];
  line(slide,'Coordinate axis',650,400,540,'#76939f');
  for(let j=0;j<6;j++){
   slide.shapes.add({name:`Node ${names[j]}`,geometry:'ellipse',position:{left:xs[j],top:393,width:14,height:14},fill:'#153e56',line:{style:'solid',fill:'none',width:0}});
   text(slide,`Node label ${j}`,names[j],xs[j]-7,420,65,40,16);
  }
  for(const [a,b,aa] of [[0,1,'A'],[1,3,'C'],[3,5,'D']]){line(slide,`Path ${aa}`,xs[a]+7,350,xs[b]-xs[a]);text(slide,`Residue ${aa}`,aa,(xs[a]+xs[b])/2,310,55,40,20,true);}
 }else if(['recurrence','scored'].includes(s.kind)){
  const values=s.kind==='recurrence'?['M(i,j-1) & E(xi,xj) => M(j,j-1)','M(i,j-1) & E(yj,yj-1) => M(i,j)','M(j-1,i) & E(xj-1,xj) => M(j,i)','M(j-1,i) & E(yj,yi) => M(j-1,j)']:['Q(i,j)=max Q(i,p)+s(yj,yp)','Q(j,i)=max Q(p,i)+s(xp,xj)','Final: max Q(p,q)+s(xp,yq)','Reachable predecessor states only'];
  values.forEach((v,n)=>text(slide,`Equation ${n}`,v,640,220+n*85,580,70,16));
 }
 slide.speakerNotes.text='Notes\n'+s.notes+'\n\nSources\nFinal source: peptide_dp/deliverables/slide_content.json and PROJECT_GUIDE.md. Experiment values: results/parameter_sweeps.csv and ml/evaluation.json.';
 const png=await presentation.export({slide,format:'png',scale:1});await fs.writeFile(path.join(build,`slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
const draft=path.join(build,'presentation-draft.pptx');
await (await PresentationFile.exportPptx(presentation)).save(draft);
await fs.copyFile(draft,path.join(out,'presentation.pptx'));
console.log('Exported',content.length,'editable slides and per-slide renders.');
