import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";
import { bibliography, slides as full } from "../../presentation/final_canva/source/slides.mjs";
import { questions } from "../../presentation/final_canva/source/questions.mjs";

const short = process.argv.includes("--short");
const subset = [1,3,5,9,12,15,16,17,18,21,22,25,28,29,36];
const slides = full.map((s,i)=>({...s,order:i+1})).filter(s=>!short || subset.includes(s.order));
const work = "build/exam";
const output = "presentation/final_canva";
const W = 1280;
const H = 720;
const scaleFactor = process.argv.includes("--canva-uhd") ? 2 : 1;
const left = 65;
const right = 1215;
const width = right - left;
const color = {
  white: "#FFFFFF", paper: "#F5F9FF", frost: "#DCEEFF", sky: "#69A9E8", blue: "#2674C7",
  navy: "#123B70", line: "#D9E1EA", muted: "#536273", ink: "#151A21",
};
const sections = [
  {name:"Domanda e metodo", start:1, end:5},
  {name:"Modelli di Hall",end:9},
  {name:"Modello e dati",end:18},
  {name:"Analisi sistemistica",end:21},
  {name:"Controllo",end:31},
  {name:"Sicurezza e conclusioni",end:36},
];
const equationEntries = (slide, i) => (slide.equations ?? (slide.equation ? [slide.equation] : []))
  .map((formula, j) => [`eq-${slide.original??(i+1)}-${j+1}`, formula]);
await fs.mkdir(work, { recursive:true });
if (process.argv.includes("--equations")) {
  await fs.writeFile(path.join(work,"equations.json"), JSON.stringify(Object.fromEntries(slides.flatMap(equationEntries))));
  process.exit(0);
}


const pres = Presentation.create({slideSize:{width:W*scaleFactor,height:H*scaleFactor}});
const noLine = {fill:"none",width:0};
const formatNumber = (i) => String(i).padStart(2,"0");
const frame = (x,y,w,h) => ({left:x*scaleFactor, top:y*scaleFactor, width:w*scaleFactor, height:h*scaleFactor});

function block(slide, x, y, w, h, fill=color.paper, name="") {
  return slide.shapes.add({
    name, geometry:"rect", position:frame(x,y,w,h), fill, line:noLine,
  });
}

function txt(slide, value, x, y, w, h, opt={}) {
  const shape = slide.shapes.add({
    name:opt.name ?? "", geometry:"textbox", position:frame(x,y,w,h), fill:"none", line:noLine,
  });
  shape.text = value;
  shape.text.style = {
    typeface:"Arial", fontSize:(opt.size ?? 24)*scaleFactor, color:opt.color ?? color.ink,
    bold:opt.bold ?? false, alignment:opt.align ?? "left", verticalAlignment:opt.valign ?? "middle",
    insets:0, wrap:opt.wrap ?? "square", autoFit:"none",
  };
  return shape;
}

function arrow(slide, x, y, w, h, direction="right", name="") {
  slide.shapes.add({
    name, geometry:`${direction}Arrow`, position:frame(x,y,w,h),
    fill:color.blue, line:noLine,
  });
}

function graphicMeta(bytes) {
  return {width:bytes.readUInt32BE(16),height:bytes.readUInt32BE(20)};
}

async function picture(slide, stem, x, y, w, h, align="center") {
  const buf = await fs.readFile(stem.startsWith("results/") ? stem+".png" : path.join(output,"assets",`${stem}.png`));
  const size = graphicMeta(buf);
  const scale = Math.min(w / size.width, h / size.height);
  const width = size.width * scale;
  const height = size.height * scale;
  slide.images.add({
    blob:new Uint8Array(buf), contentType:"image/png", alt:stem, fit:"contain",
    position:frame(x+(align==="left"?0:(w-width)/2),y+(h-height)/2,width,height),
  });
}

function rowList(slide, rows, x, y, w, step, small=false) {
  const labelWidth = small ? Math.min(136,w*0.34) : Math.min(270,w*0.30);
  rows.forEach(([label,value], i) => {
    const top = y + i * step;
    block(slide,x,top,w,1,color.line);
    txt(slide,label,x,top+3,labelWidth-12,step-6,{size:small?18:24,bold:true,color:color.navy});
    txt(slide,value,x+labelWidth,top+3,w-labelWidth,step-6,{size:small?18:23});
  });
  block(slide,x,y+rows.length*step,w,1,color.line);
}

function table(slide, headers, rows, x, y, w, rowH, fontSize, colWeights) {
  const values = [headers, ...rows];
  const columns = headers.length;
  const weights = colWeights ?? (columns===2?[1.38,1]:[1.55,...Array(columns-1).fill(1)]);
  const total = weights.reduce((a,b)=>a+b,0);
  const item = slide.tables.add({
    rows:values.length, columns, ...frame(x,y,w,values.length*rowH), values,
    columnWidths:weights.map((v)=>w*v/total*scaleFactor),
  });
  item.styleOptions = {headerRow:false,bandedRows:false};
  item.borders.assign({style:"solid",fill:color.line,width:0.65*scaleFactor});
  values.forEach((row, ri) => {
    item.rows[ri].height = rowH*scaleFactor;
    row.forEach((_, ci) => {
      const cell = item.getCell(ri,ci);
      cell.fill = ri === 0 ? color.frost : (ri%2 ? color.white : color.paper);
      cell.text.style = {
        typeface:"Arial",fontSize:(ri===0?fontSize-1:fontSize)*scaleFactor,color:ri===0?color.navy:color.ink,
        bold:ri===0||ci===0,alignment:ci===0?"left":"center",verticalAlignment:"middle",
      };
    });
  });
}

function node(slide, label, subtitle, x, y, w, h, stage, emphasized=false) {
  block(slide,x,y,w,h,emphasized?color.frost:color.paper,`stage-${stage}-a`);
  block(slide,x,y,w,4,emphasized?color.navy:color.sky,`stage-${stage}-b`);
  txt(slide,label,x+5,y+11,w-10,30,{size:w<195?17:23,bold:true,align:"center",color:color.navy,name:`stage-${stage}-c`});
  txt(slide,subtitle,x+8,y+44,w-16,h-50,{size:w<195?15:18,align:"center",name:`stage-${stage}-d`});
}

function flow(slide, nodes, y, height=110) {
  const gap = 33;
  const w = (width-(nodes.length-1)*gap)/nodes.length;
  nodes.forEach(([title,body],i)=>{
    const x = left+i*(w+gap);
    if(i) arrow(slide,x-gap+4,y+height/2-7,gap-8,14,"right",`stage-${i+1}-0`);
    node(slide,title,body,x,y,w,height,i+1,i===nodes.length-1);
  });
}

function roadmap(slide) {
  const sequence = [
    ["Problema fisiologico","Recupero dopo l’ultima dose"],
    ["Modelli di Hall","Bilancio e appetito"],
    ["Riproduzione","Benchmark M02–M03"],
    ["Estensione PK/PD","Dose, esposizione ed effetto"],
    ["Sistema integrato","Metabolismo a retroazione"],
    ["Identificazione","STEP 1 e scelta PD0"],
    ["Confronto clinico","STEP 4 ed Extension"],
    ["Controllo","P, piano ottimo e NMPC"],
    ["Conclusioni","Persistenza e sicurezza"],
  ];
  const w=345, gap=(width-3*w)/2, stepY=149, y0=183, h=104;
  sequence.forEach(([title,body],i)=>{
    const row=Math.floor(i/3), col=row===1?2-i%3:i%3;
    const x=left+col*(w+gap), y=y0+row*stepY;
    const stage=i+1;
    if(i%3===0 && i>0) arrow(slide,x+w/2-8,y-36,16,28,"down",`stage-${stage}-0`);
    if(i%3!==0 && row!==1) arrow(slide,x-gap+10,y+45,gap-20,14,"right",`stage-${stage}-0`);
    if(i%3!==0 && row===1) arrow(slide,x+w+10,y+45,gap-20,14,"left",`stage-${stage}-0`);
    node(slide,title,body,x,y,w,h,stage,i===0||i===8);
  });
}

function architecture(slide) {
  const y=215, h=107, gap=33, w=(width-5*gap)/6;
  const nodes=[["Dose Dⱼ","Evento SC [mg]"],["Farmacocinetica","C [nmol/L]"],["Farmacodinamica","−P(C) [kcal/giorno]"],["Apporto EI","Nodo di somma"],["Metabolismo","Bilancio Hall"],["Peso W","Uscita [kg]"]];
  flow(slide,nodes,y,h);
  const sum=left+3*(w+gap)+w/2, out=left+5*(w+gap)+w/2;
  const feedbackY=466;
  block(slide,out, y+h, 2,feedbackY-(y+h),color.blue,"stage-7-a");
  arrow(slide,sum+8,feedbackY-7,out-sum-6,14,"left","stage-7-b");
  block(slide,sum-1,y+h+8,2,feedbackY-y-h-5,color.blue,"stage-7-c");
  arrow(slide,sum-7,y+h+1,14,21,"up","stage-7-d");
  txt(slide,"Richiamo    −k(C)(W − W₀)",sum+17,391,out-sum-34,42,{size:23,bold:true,align:"center",color:color.navy,name:"stage-7-e"});
  txt(slide,"EI₀ − Dsv",sum-70,162,140,28,{size:19,align:"center",color:color.muted,name:"stage-4-input"});
  arrow(slide,sum-6,190,12,19,"down","stage-4-input-arrow");
  rowList(slide,[["PD0 selezionato","k è costante"],["PD1 candidato","C modula anche k"]],left,510,585,57,true);
}

function refsLine(spec) {
  if(!spec.refs.length) return "";
  return spec.refs.slice(0,2).map(([ref,locator])=>`${bibliography[ref][0]} · ${locator}`).join("   /   ");
}

function footer(slide, spec, n) {
  block(slide,left,654,width,1,color.line);
  const section=sections.findIndex((part)=>spec.order<=part.end);
  sections.forEach((part,i)=>{
    block(slide,left+i*31,669,24,4,i===section?color.blue:color.line);
  });
  txt(slide,sections[section].name,left+193,660,195,22,{size:12,bold:true,color:color.navy});
  txt(slide,refsLine(spec),left+390,660,685,22,{size:11.5,color:color.muted,align:"right"});
  txt(slide,`${formatNumber(n)} / ${slides.length}`,right-67,658,67,25,{size:15,bold:true,color:color.navy,align:"right"});
}

function cover(slide, spec, n) {
  slide.background.fill = color.paper;
  block(slide,0,0,16,H,color.navy);
  block(slide,left,167,110,5,color.blue);
  txt(slide,"UNIVERSITÀ DI PISA",left,53,900,31,{size:25,bold:true,color:color.navy});
  txt(slide,"Laurea Magistrale in Ingegneria Robotica e dell’Automazione",left,89,1050,33,{size:23,color:color.muted});
  txt(slide,"Insegnamento di Cibernetica Fisiologica",left,119,950,28,{size:20,color:color.muted});
  txt(slide,"Modellazione e controllo del peso\ndurante e dopo la terapia con semaglutide",left,194,1140,150,{size:49,bold:true,color:color.navy,valign:"top"});
  txt(slide,"Un approccio integrato PK/PD–Hall",left,350,1140,60,{size:35,color:color.navy});
  block(slide,left,464,width,1,color.line);
  txt(slide,"Alessio De Dato",left,481,560,45,{size:29,bold:true});
  txt(slide,"Prof. Alberto Landi e Prof. Paolo Piaggi",left,530,1000,36,{size:22,color:color.muted});
  footer(slide,spec,n);
}

function notes(spec,i) {
  const next = slides[i+1]?.title;
  const refs = spec.refs.map(([ref,loc])=>`${bibliography[ref].join(" · ")} · ${loc}`).join("\n");
  return [
    `${formatNumber(i+1)}  ${spec.title}`,
    `Obiettivo. ${spec.takeaway || spec.title}`,
    `Esposizione\n${spec.talk}`,
    `Approfondimento\n${spec.detail}`,
    ...(next ? [`Slide successiva. ${next}`] : []),
    `Fonti nel repository\n${spec.sources.join("\n")}${refs?"\n"+refs:""}`,
  ].join("\n\n");
}

async function body(slide,spec,i) {
  const n=spec.original;
  const entries=equationEntries(spec,i);
  const rows=spec.rows;
  switch(spec.kind){
    case "roadmap":
      roadmap(slide);
      break;
    case "architecture":
      architecture(slide);
      break;
    case "comparison":
      table(slide,spec.headers,rows,left,197,width,65,21,[1.25,1,1,1,1]);
      break;
    case "matrix":
      rowList(slide,rows,left,199,width,91);
      break;
    case "flow": {
      flow(slide,spec.nodes,192);
      if(entries.length) await picture(slide,entries[0][0],left+10,322,width-20,83);
      rowList(slide,rows,left,entries.length?432:343,width,61);
      break;
    }
    case "equation": {
      const band=entries.length===1?110:156;
      block(slide,left,185,width,band,color.paper);
      for(const [j,[name]] of entries.entries()) {
        await picture(slide,name,left+29,196+j*70,width-58,entries.length>1?64:86);
      }
      rowList(slide,rows,left,185+band+26,width,rows.length===4?57:72);
      break;
    }
    case "dual":
    case "triptych": {
      const count=spec.assets.length, gap=22, column=(width-(count-1)*gap)/count;
      const figHeight=rows?258:391;
      for(const [j,stem] of spec.assets.entries()){
        const x=left+j*(column+gap);
        txt(slide,spec.labels[j],x,175,column,49,{size:count===3?18:19,bold:true,color:color.navy,align:"center"});
        await picture(slide,stem,x,226,column,figHeight);
      }
      if(rows) rowList(slide,rows,left,511,width,52,true);
      break;
    }
    case "chart": {
      const isWideTable=spec.headers?.length===5;
      const chartW=n===13?568:n===15?648:isWideTable?552:665;
      const sidebar=left+chartW+24;
      const sw=right-sidebar;
      await picture(slide,spec.assets[0],left,179,chartW,445);
      block(slide,sidebar,213,2,316,color.line);
      let y=217;
      for(const [name] of entries){
        await picture(slide,name,sidebar+17,y,sw-17,69);
        y+=83;
      }
      if(spec.headers){
        const weights=n===26?[1.85,1,1,1]:isWideTable?[1.65,1,1,1,1]:undefined;
        table(slide,spec.headers,rows,sidebar+18,y,sw-18,isWideTable?62:66,isWideTable?16:n===26?17:19,weights);
      } else {
        const placed = n===15 ? rows.map(([label,value],j)=>[label,j===2?value.replace(" · "," ·\n"):value]) : rows;
        rowList(slide,placed,sidebar+18,y,sw-18,rows.length===3?83:76,true);
      }
      if(n===20 || n===21){
        txt(slide,"Puntinato  ultima dose nominale\nTratteggio  prima dose omessa",sidebar+19,500,sw-20,68,{size:17,color:color.muted});
      }
      if(n===26){
        txt(slide,"Medie per visita. Trigliceridi su scala geometrica.",sidebar+19,510,sw-20,55,{size:17,color:color.muted});
      }
      break;
    }
    case "table":
      await picture(slide,spec.assets[0],left,176,548,413);
      table(slide,spec.headers,rows,642,213,573,63,18,[1.45,1,1.32]);
      rowList(slide,spec.subrows,642,509,573,53,true);
      break;
    case "bibliography":
      spec.refs.forEach(([id,locator],j)=>{
        const [author,doi]=bibliography[id], y=175+j*55;
        block(slide,left,y,width,1,color.line);
        txt(slide,author,left,y+2,355,48,{size:19,bold:true,color:color.navy});
        const source=txt(slide,id==="fda"?"Revisione clinico-farmacologica":doi,left+363,y+2,371,48,{size:17,color:color.blue});
        source.text.get(id==="fda"?"Revisione clinico-farmacologica":doi).link={uri:doi.startsWith("https")?doi:`https://doi.org/${doi}`,isExternal:true};
        txt(slide,locator,left+750,y+2,400,48,{size:17,color:color.muted});
      });
      break;
    default:
      throw new Error(`Unexpected slide type ${spec.kind}`);
  }
}

for(const [i,spec] of slides.entries()){
  const n=i+1, slide=pres.slides.add();
  slide.background.fill=color.white;
  slide.speakerNotes.text=notes(spec,i);
  if(spec.kind==="cover"){cover(slide,spec,n);continue;}
  if(spec.kind==="thanks"){
    slide.background.fill=color.paper;
    block(slide,left,211,118,6,color.blue);
    txt(slide,spec.title,left,238,width,108,{size:65,bold:true,color:color.navy});
    txt(slide,"Alessio De Dato",left,357,width,45,{size:30,color:color.ink});
    txt(slide,"Università di Pisa · Cibernetica Fisiologica",left,414,width,37,{size:24,color:color.muted});
    txt(slide,spec.takeaway,left,516,width,70,{size:25,color:color.navy});
    footer(slide,spec,n);
    continue;
  }
  block(slide,left,48,48,4,color.blue);
  txt(slide,spec.title,left,58,width,66,{size:44,bold:true,color:color.navy});
  if(spec.takeaway) txt(slide,spec.takeaway,left,128,width,44,{size:23,color:color.muted});
  await body(slide,spec,i);
  footer(slide,spec,n);
}

const pptx=await PresentationFile.exportPptx(pres);
await pptx.save(path.join(work,short?"short.pptx":scaleFactor===2?"canva_uhd.pptx":"draft.pptx"));
await fs.writeFile(path.join(work,short?"short.json":"editorial.json"), JSON.stringify({
  slides:slides.map((s,i)=>({...s, note:notes(s,i), equations:equationEntries(s,i)})), questions,bibliography,
},null,2));
