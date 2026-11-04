// One A4 overview. Original technical content stays exact in titles, ARIA and focus details.
const esc = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
export const capstonePalette = [
  {id:'requirements',label:'Requirements',ink:'#334155',tint:'#f7f8fa',rule:'#dce2e8'},
  {id:'planning',label:'Plan / services',ink:'#255a8a',tint:'#f0f6fc',rule:'#cbdff1'},
  {id:'evaluation',label:'Evaluate',ink:'#6a4c91',tint:'#f5f1fb',rule:'#ded1ee'},
  {id:'governance',label:'Govern',ink:'#29664e',tint:'#f0f7f3',rule:'#cce2d5'},
  {id:'serving',label:'Serve / GPU',ink:'#255a8a',tint:'#f0f6fc',rule:'#cbdff1'},
  {id:'learning',label:'Learn',ink:'#29664e',tint:'#f0f7f3',rule:'#cce2d5'}
];
const stageFamilies=[0,1,1,2,3,4,4,5];
// Retain the existing layer identities and their approved restrained palette.
const paletteForStage=index=>{
  const family=capstonePalette[stageFamilies[index]];
  const colour=index===2?capstonePalette[2]:index===6?capstonePalette[0]:family;
  return {...family,ink:colour.ink,tint:colour.tint,rule:colour.rule};
};
// Small, self-contained line symbols; labels retain the meaning without relying on glyph fonts.
const stageSymbols = [
  ['requirements','<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V2h6v2M9 9h6M9 13h6M9 17h4"/>'],
  ['orchestrator','<rect x="8" y="2" width="8" height="6" rx="1"/><path d="M12 8v5M4 16v-3h16v3"/><rect x="1" y="16" width="6" height="6" rx="1"/><rect x="9" y="16" width="6" height="6" rx="1"/><rect x="17" y="16" width="6" height="6" rx="1"/>'],
  ['intelligence','<circle cx="12" cy="12" r="4"/><circle cx="4" cy="4" r="2"/><circle cx="20" cy="4" r="2"/><circle cx="4" cy="20" r="2"/><circle cx="20" cy="20" r="2"/><path d="m6 6 3 3m6 0 3-3M6 18l3-3m6 0 3 3"/>'],
  ['evaluation','<path d="M3 3v18h18M7 16v-5m5 5V7m5 9v-8M5 8l6-4 5 1 5-3"/>'],
  ['governance','<path d="m12 2 8 3v6c0 5-4 9-8 11-4-2-8-6-8-11V5l8-3Z"/><path d="m8 12 3 3 5-6"/>'],
  ['serving','<rect x="3" y="3" width="18" height="7" rx="2"/><rect x="3" y="14" width="18" height="7" rx="2"/><path d="M7 6.5h.1M7 17.5h.1M13 6.5h5M13 17.5h5M12 10v4"/>'],
  ['gpu','<rect x="5" y="5" width="14" height="14" rx="2"/><rect x="9" y="9" width="6" height="6" rx="1"/><path d="M8 1v4m4-4v4m4-4v4M8 19v4m4-4v4m4-4v4M1 8h4m-4 4h4m-4 4h4m14-8h4m-4 4h4m-4 4h4"/>'],
  ['learning','<path d="M20 8a9 9 0 0 0-16-2L2 9m0-6v6h6m-4 7a9 9 0 0 0 16 2l2-3m0 6v-6h-6M8 14l3-4 3 2 3-4"/>']
];

export function renderCapstoneDiagram(data) {
  const out=[],nodes=new Map(),left=80,span=1016,centre=588,stages=[];
  const text=(value,x,y,size=16.5,kind='body')=>`<text class="${kind}" x="${x}" y="${y}" font-size="${size}">${esc(value)}</text>`;
  const edge=(d,kind='edge',arrow=true,meta={})=>{
    const marker=kind==='feedback-edge'?'feedback':kind==='response-edge'?'response':kind==='control-edge'?'control':kind==='hold-edge'?'hold':'data';
    const attrs=Object.entries(meta).map(([key,value])=>` data-${key}="${esc(value)}"`).join('');
    return `<path class="${kind}" d="${d}"${attrs}${arrow?` marker-end="url(#capstone-arrow-${marker})"`:''}/>`;
  };
  const node=(stage,index,x,y,w,h,label,lines=[])=>{
    const source=data.stages[stage].cards[index],detail=source.slice(1).join(' · '),id=`${stage+1}-${index}`,tone=paletteForStage(stage).ink;
    // Centre the complete title/body block; sibling cards share a height and left inset.
    const titleY=y+(h-(21+lines.length*22))/2+(lines.length?18:17.5);
    out.push(`<g data-capstone-node="${id}" data-capstone-title="${esc(source[0])}" data-capstone-detail="${esc(detail)}" data-capstone-tone="${tone}" tabindex="0" role="group" aria-label="${esc(source.join('. '))}"><title>${esc(source.join('. '))}</title><rect class="node" x="${x}" y="${y}" width="${w}" height="${h}" rx="4"/>${text(label,x+20,titleY,19,'node-title')}${lines.map((line,i)=>text(line,x+20,titleY+(i+1)*22,16.5)).join('')}</g>`);
    const box={id,x,y,w,h,cx:x+w/2,cy:y+h/2,right:x+w,bottom:y+h};nodes.set(id,box);return box;
  };
  const row=(stage,indices,y,h,labels,bodies,flow=false)=>{
    const gap=24,w=(span-(indices.length-1)*gap)/indices.length;
    const boxes=indices.map((n,i)=>node(stage,n,left+i*(w+gap),y,w,h,labels[i],bodies[i]));
    if(flow)boxes.slice(0,-1).forEach((a,i)=>out.push(edge(`M${a.right+3} ${y+h/2}H${boxes[i+1].x-4}`,'edge',true,{source:a.id,target:boxes[i+1].id})));
    return boxes;
  };
  function stage(index,y,h,build,{x=48,w=1080,header=44,titleLines=[data.stages[index].title]}={}) {
    const p=paletteForStage(index),[symbol,art]=stageSymbols[index];
    out.push(`<g id="capstone-stage-${index+1}" data-capstone-heading="" data-capstone-stage="${index+1}" data-family="${p.id}" tabindex="-1" style="--tone:${p.ink};--tint:${p.tint};--rule:${p.rule}" aria-label="${index+1}. ${esc(data.stages[index].title)}"><desc>${esc(data.stages[index].result||'')}</desc><rect class="stage" x="${x}" y="${y}" width="${w}" height="${h}" rx="8"/>${text(String(index+1).padStart(2,'0'),x+36,y+31,16.5,'stage-number')}<g class="stage-symbol" data-capstone-symbol="${symbol}" aria-hidden="true" transform="translate(${x+60} ${y+12}) scale(.9)">${art}</g>${titleLines.map((line,i)=>text(line,x+96,y+31+i*27,23,'stage-title')).join('')}`);
    build(y+header);out.push('</g>');stages.push({top:y,bottom:y+h});
  }
  stage(0,72,108,y=>node(0,0,left,y,span,56,'Requirements Registry & Workload Specifications',['Models · Users · Latency · Quality · Throughput · SLOs · Budgets · Deployment constraints']));
  stage(1,198,218,y=>{
    const master=node(1,0,280,y-2,616,64,'Master Orchestrator / Agent Planner',['Requirements · Delegation · Coordination · Conflict resolution']);
    const agents=row(1,[1,2,3],y+88,80,['DevOps Agent','Reliability Agent','Cost Agent'],[['Serving · Placement','Routing · Scaling'],['Protect SLOs · Detect faults','Recovery plans'],['Token economics · GPU-hours','Budgets · Quality/cost']]);
    const bus=master.bottom+12;out.push(edge(`M${centre} ${master.bottom+2}V${bus}`,'edge',false));
    agents.forEach(a=>out.push(edge(`M${centre} ${bus}H${a.cx}V${a.y-3}`,'edge',true,{source:master.id,target:a.id})));
  });
  // Shared services feed evaluation left-to-right; they are not parallel agents.
  stage(2,434,382,y=>{
    const inventory=node(2,4,80,y,584,56,'GPU Inventory & Topology',['GPU / VRAM / allocations · NVLink / IB · Compatibility']);
    const profiler=node(2,0,80,y+78,280,96,'Workload Profiler',['Traffic · Tokens · Concurrency','Queues · Prefill/decode','KV cache']);
    const prediction=node(2,1,384,y+78,280,96,'Predictive Intelligence',['Demand · Capacity','Performance estimates','Forecast uncertainty']);
    const config=node(2,2,80,y+196,280,96,'Configuration Optimizer',['Engine · Batching','Quantization · Replicas','TP / PP · Prefill/decode layout']);
    const allocation=node(2,3,384,y+196,280,96,'GPU Allocation Optimizer',['Placement · GPU assignment','Pools · Sharing','Capacity reservations']);
    out.push(edge(`M${profiler.right+3} ${profiler.cy}H${prediction.x-4}`,'edge',true,{source:profiler.id,target:prediction.id}));
    const bus=y+186;
    out.push(edge(`M${prediction.cx} ${prediction.bottom+2}V${bus}H372`,'edge',false));
    out.push(edge(`M${inventory.right+3} ${inventory.cy}H676V${bus}H372`,'edge',false));
    for(const box of [config,allocation])out.push(edge(`M372 ${bus}H${box.cx}V${box.y-4}`,'edge',true,{source:'3-1 3-4',target:box.id}));
  },{w:648,header:80,titleLines:['Shared intelligence &','optimization services']});
  stage(3,434,382,y=>{
    const candidate=node(3,0,752,y,344,80,'Candidate configurations',['Config A · Config B · Config C','Valid hardware / software']);
    const benchmark=node(3,1,752,y+102,344,80,'Benchmark & simulate',['TTFT · ITL · Goodput · Quality','GPU-hours · Cost · Reliability']);
    const ranking=node(3,2,752,y+204,344,80,'Policy & ranking',['Compare outcomes · Rank options','Reject unsafe configurations']);
    for(const [from,to] of [[candidate,benchmark],[benchmark,ranking]])out.push(edge(`M${from.cx} ${from.bottom+2}V${to.y-4}`,'edge',true,{source:from.id,target:to.id}));
  },{x:720,w:408,header:80,titleLines:['Configuration evaluation','& decision engine']});
  stage(4,844,156,y=>{
    const boxes=row(4,[0,1,2],y+4,64,['Permissions & Guardrails','Approval & Change','Deployment Controller'],[['Scoped tools · SLO/budget bounds'],['Plan/diff · Dry run · High-risk approval'],['Approved plan · Git/IaC · Rollback']]);
    out.push(edge(`M${boxes[0].right+3} ${boxes[0].cy}H${boxes[1].x-4}`,'edge',true,{source:'5-0',target:'5-1'}));
    out.push(edge(`M${boxes[1].right+3} ${boxes[1].cy}H${boxes[2].x-4}`,'control-edge',true,{connector:'approved-plan',source:'5-1',target:'5-2',condition:'approved'}));
    const holdY=y+80;
    out.push(edge(`M${centre} ${boxes[1].bottom+1}V${holdY-3}`,'hold-edge',true,{connector:'approval-hold',source:'5-1',target:'approval-hold',condition:'pending-or-rejected'}));
    out.push(`<g data-capstone-hold=""><rect class="hold" x="366" y="${holdY}" width="444" height="24" rx="8"/>${text('Pending / rejected: keep current configuration',380,holdY+17,15.5,'hold-text')}</g>`);
  });
  stage(5,1018,320,y=>{
    const routers=row(5,[0,1,2],y+10,64,['Client → API Gateway','NVIDIA Switchyard','NVIDIA Dynamo'],[['Auth · Admission · Rate limits'],['Model: quality · Task · Cost'],['KV locality · Queue · Health']],true);
    const engine=node(5,3,236,y+100,704,64,'Serving engine · vLLM / TensorRT-LLM',['Batching · KV-cache management · Parallelism · Quantization']);
    out.push(edge(`M${routers[2].cx} ${routers[2].bottom+2}V${engine.y-12}H${centre}V${engine.y-4}`,'edge',true,{source:'6-2',target:'6-3'}));
    const choiceY=engine.bottom+22;
    out.push(edge(`M${centre} ${engine.bottom+2}V${choiceY-13}`));
    out.push(`<g data-serving-choice=""><path class="choice" d="M${centre} ${choiceY-12}L${centre+19} ${choiceY}L${centre} ${choiceY+12}L${centre-19} ${choiceY}Z"/>${text('OR',centre,choiceY+5,14.5,'choice-text')}${text('Selected serving layout',left,choiceY+6,15.5,'choice-label')}</g>`);
    const layouts=row(5,[4,5],y+204,64,['Aggregated Serving','Disaggregated Serving'],[['Prefill + decode on the same workers'],['Separate prefill/decode · KV transfer']]);
    layouts.forEach((a,i)=>out.push(edge(`M${centre+(i?19:-19)} ${choiceY}H${a.cx}V${a.y-4}`,'edge',true,{connector:'serving-alternative',source:'6-3',target:a.id,condition:i?'disaggregated':'aggregated'})));
  });
  stage(6,1356,110,y=>{
    node(6,0,left,y,span,32,'gpu-02 · 8 × NVIDIA A100 80GB',[]);
    const gap=10,w=(span-7*gap)/8;
    out.push(`<g data-capstone-gpus="" aria-label="Eight GPU testbed">${Array.from({length:8},(_,i)=>`<rect class="gpu" x="${left+i*(w+gap)}" y="${y+36}" width="${w}" height="26" rx="5"/><text class="gpu-label" x="${left+i*(w+gap)+w/2}" y="${y+56}">GPU ${i}</text>`).join('')}</g>`);
  });
  stage(7,1484,210,y=>{
    const a=row(7,[0,1],y+2,64,['Telemetry & Monitoring','Historical Workload & Experiment Store'],[['Traces · Tokens · GPU/VRAM · TTFT/ITL · SLOs'],['Requirements · Traces · Configs · Outcomes']],true);
    const b=row(7,[2,3],y+90,64,['Prediction Model Training & Validation','Evaluation & Continuous Improvement'],[['Demand · Capacity/performance · Drift'],['Baselines · Incident replay · Regression · Accuracy']],true);
    out.push(edge(`M${a[1].cx} ${a[1].bottom+2}V${a[1].bottom+11}H${b[0].cx}V${b[0].y-4}`,'edge',true,{source:'8-1',target:'8-2'}));
  });
  const get=id=>nodes.get(id);
  out.push(edge(`M${centre} ${get('1-0').bottom+2}V${get('2-0').y-4}`,'edge',true,{source:'1-0',target:'2-0'}));
  for(const id of ['2-1','2-2','2-3']){const a=get(id);out.push(edge(`M${a.cx} ${a.bottom+2}V422H372`,'edge',false,{source:id,target:'stage-3'}));}
  out.push(edge(`M372 422V430`));
  for(const id of ['3-2','3-3']){const a=get(id);out.push(edge(`M${a.cx} ${a.bottom+2}V822H708`,'edge',false,{source:id,target:'stage-4'}));}
  out.push(edge(`M708 822V${get('4-0').cy}H${get('4-0').x-4}`,'edge',true,{connector:'optimization-to-evaluation',source:'3-2 3-3',target:'4-0'}));
  out.push(edge(`M${get('4-2').cx} ${get('4-2').bottom+2}V832H${centre}V840`,'edge',true,{source:'4-2',target:'stage-5'}));
  // Approved configuration is a control path, distinct from client inference requests.
  const deploy=get('5-2'),engine=get('6-3'),gateway=get('6-0');
  out.push(edge(`M${deploy.right+3} ${deploy.cy}H1156V${engine.cy}H${engine.right+4}`,'control-edge',true,{connector:'approved-configuration',source:'5-2',target:'6-3',condition:'approved'}));
  out.push(`<text class="control-label" x="1146" y="${(deploy.cy+engine.cy)/2}" transform="rotate(-90 1146 ${(deploy.cy+engine.cy)/2})" text-anchor="middle">APPROVED CHANGE</text>`);
  for(const id of ['6-4','6-5']){const a=get(id);out.push(edge(`M${a.cx} ${a.bottom+2}V1346H${centre}`,'edge',false,{source:id,target:'stage-7'}));}
  out.push(edge(`M${centre} 1346V1352`));
  out.push(edge(`M${centre} 1469V1480`,'edge',true,{source:'stage-6 stage-7',target:'stage-8',flow:'runtime-and-GPU-telemetry'}));
  // Only validated evaluation feeds the next planning cycle; topology is not the feedback source.
  const evaluation=get('8-3'),profiler=get('3-0'),master=get('2-0'),feedbackX=1192;
  out.push(edge(`M${evaluation.right+3} ${evaluation.cy}H${feedbackX}V${master.cy}H${master.right+4}`,'feedback-edge',true,{connector:'evaluation-to-orchestrator',source:'8-3',target:'2-0'}));
  out.push(edge(`M${evaluation.cx} ${evaluation.bottom+2}V1700H34V${profiler.cy}H${profiler.x-4}`,'feedback-edge',true,{connector:'evaluation-to-profiler',source:'8-3',target:'3-0'}));
  out.push(`<text class="loop-label" x="1206" y="955" transform="rotate(-90 1206 955)" text-anchor="middle">VALIDATED FEEDBACK</text>`);
  // Tokens return from serving to the gateway, not directly from the physical GPU inventory.
  out.push(edge(`M${engine.x-3} ${engine.cy}H64V${gateway.cy}H${gateway.x-4}`,'response-edge',true,{connector:'engine-token-return',source:'6-3',target:'6-0'}));
  out.push(`<text class="response-label" x="54" y="${(engine.cy+gateway.cy)/2}" transform="rotate(-90 54 ${(engine.cy+gateway.cy)/2})" text-anchor="middle">TOKENS</text>`);
  const marker=(id,colour)=>`<marker id="capstone-arrow-${id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M1 1L8 5L1 9" fill="none" stroke="${colour}" stroke-width="1.6"/></marker>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 1240 1754.2857" role="img" aria-labelledby="capstone-map-title capstone-map-description" data-capstone-diagram="">
    <title id="capstone-map-title">Agentic Inference Autopilot · Complete system architecture · One A4</title><desc id="capstone-map-description">${esc(data.introduction+' '+data.positioning+' '+data.objective)} Eight stages, 27 components and one A4. Solid arrows carry requests/data; dashed burgundy arrows configure serving after approval; green feedback returns from evaluation; navy tokens return from serving to the gateway. One serving layout is selected. Unapproved changes remain held. Hover or focus a component for its full specification.</desc>
    <defs>${marker('data','#7b858b')}${marker('control','#742d3e')}${marker('feedback','#276358')}${marker('response','#173b57')}${marker('hold','#742d3e')}</defs>
    <style>svg{font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:#fff}text{fill:#434a4d}.body{font-weight:450}.stage{fill:var(--tint);stroke:var(--rule);stroke-width:1.8}.stage-symbol{fill:none;stroke:var(--tone);stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.node{fill:#fff;stroke:#e0e5eb;stroke-width:1.1}.node-title{fill:#173b57;font-weight:600}.stage-title{fill:var(--tone);font-weight:600}.stage-number{fill:var(--tone);text-anchor:middle;font-family:ui-monospace,monospace;font-weight:600}.edge{stroke:#7b858b;stroke-width:1.3;fill:none}.control-edge{stroke:#742d3e;stroke-width:1.5;stroke-dasharray:6 4;fill:none}.feedback-edge{stroke:#276358;stroke-width:1.5;stroke-dasharray:7 5;fill:none}.response-edge{stroke:#173b57;stroke-width:1.5;fill:none}.response-label{fill:#173b57;font:14px ui-monospace,monospace}.control-label{fill:#742d3e;font:14px ui-monospace,monospace}.hold{fill:#fbf9f4;stroke:#c9adb3;stroke-width:1}.hold-edge{stroke:#742d3e;stroke-width:1.3;fill:none}.hold-text{fill:#742d3e}.gpu{fill:#fff;stroke:#d6d8d5}.gpu-label{fill:#173b57;font:16.5px ui-monospace,monospace;text-anchor:middle}.loop-label{fill:#276358;font:14px ui-monospace,monospace;letter-spacing:.03em}.choice{fill:#fff;stroke:#7b858b;stroke-width:1.2}.choice-text{fill:#173b57;font-weight:600;text-anchor:middle}.choice-label{fill:#434a4d}.legend{fill:#6d6b67}[data-capstone-heading]:focus,[data-capstone-node]:focus{outline:2px solid var(--tone);outline-offset:3px}[data-capstone-node]:hover .node{stroke:var(--tone);stroke-width:2}</style>
    <rect width="1240" height="1754.2857" fill="#fff"/>
    ${text('READ 01–08 ↓    ·    Solid: requests / data    ·    Dashed: approved changes / learning    ·    Navy return: tokens',48,48,14.5,'legend')}
    ${out.join('')}
    ${text('Design specification · Integrations and gpu-02 availability remain unverified.',48,1718,14.5)}
  </svg>`;
}
