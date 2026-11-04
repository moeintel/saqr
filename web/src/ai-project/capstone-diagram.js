// One A4 overview. Original technical content stays exact in titles, ARIA and focus details.
const esc = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
export const capstonePalette = [
  {id:'requirements',label:'Requirements',ink:'#53627a',tint:'#f1f4f8',rule:'#d0d9e5'},
  {id:'planning',label:'Plan / services',ink:'#276d60',tint:'#edf6f2',rule:'#c5dfd5'},
  {id:'evaluation',label:'Evaluate',ink:'#6b5791',tint:'#f5f1f9',rule:'#d9cfea'},
  {id:'governance',label:'Govern',ink:'#8d6324',tint:'#fbf5e8',rule:'#e7d8b9'},
  {id:'serving',label:'Serve / GPU',ink:'#335f92',tint:'#eef4fb',rule:'#ccdcee'},
  {id:'learning',label:'Learn',ink:'#437451',tint:'#f0f7f1',rule:'#cfe2d0'}
];
const stageFamilies=[0,1,1,2,3,4,4,5];

export function renderCapstoneDiagram(data) {
  const out=[],nodes=new Map(),left=76,span=1024,centre=588,stages=[];
  const text=(value,x,y,size=18.5,kind='body')=>`<text class="${kind}" x="${x}" y="${y}" font-size="${size}">${esc(value)}</text>`;
  const edge=(d,kind='edge',arrow=true,meta={})=>{
    const marker=kind==='feedback-edge'?'feedback':kind==='response-edge'?'response':kind==='control-edge'?'control':kind==='hold-edge'?'hold':'data';
    const attrs=Object.entries(meta).map(([key,value])=>` data-${key}="${esc(value)}"`).join('');
    return `<path class="${kind}" d="${d}"${attrs}${arrow?` marker-end="url(#capstone-arrow-${marker})"`:''}/>`;
  };
  const node=(stage,index,x,y,w,h,label,lines=[])=>{
    const source=data.stages[stage].cards[index],detail=source.slice(1).join(' · '),id=`${stage+1}-${index}`,tone=capstonePalette[stageFamilies[stage]].ink;
    out.push(`<g data-capstone-node="${id}" data-capstone-title="${esc(source[0])}" data-capstone-detail="${esc(detail)}" data-capstone-tone="${tone}" tabindex="0" role="group" aria-label="${esc(source.join('. '))}"><title>${esc(source.join('. '))}</title><rect class="node" x="${x}" y="${y}" width="${w}" height="${h}" rx="8"/><path class="node-accent" d="M${x+2} ${y+13}V${y+h-13}"/>${text(label,x+14,y+26,22,'node-title')}${lines.map((line,i)=>text(line,x+14,y+49+i*24,18.5)).join('')}</g>`);
    const box={id,x,y,w,h,cx:x+w/2,cy:y+h/2,right:x+w,bottom:y+h};nodes.set(id,box);return box;
  };
  const row=(stage,indices,y,h,labels,bodies,flow=false)=>{
    const gap=24,w=(span-(indices.length-1)*gap)/indices.length;
    const boxes=indices.map((n,i)=>node(stage,n,left+i*(w+gap),y,w,h,labels[i],bodies[i]));
    if(flow)boxes.slice(0,-1).forEach((a,i)=>out.push(edge(`M${a.right+3} ${y+h/2}H${boxes[i+1].x-4}`,'edge',true,{source:a.id,target:boxes[i+1].id})));
    return boxes;
  };
  function stage(index,y,h,build) {
    const p=capstonePalette[stageFamilies[index]];
    out.push(`<g id="capstone-stage-${index+1}" data-capstone-heading="" data-capstone-stage="${index+1}" data-family="${p.id}" tabindex="-1" style="--tone:${p.ink};--tint:${p.tint};--rule:${p.rule}" aria-label="${index+1}. ${esc(data.stages[index].title)}"><desc>${esc(data.stages[index].result||'')}</desc><rect class="stage" x="48" y="${y}" width="1080" height="${h}" rx="12"/><circle class="stage-chip" cx="88" cy="${y+27}" r="13"/>${text(String(index+1).padStart(2,'0'),88,y+32,13,'stage-number')}${text(data.stages[index].title,112,y+32,28,'stage-title')}`);
    build(y+44);out.push('</g>');stages.push({top:y,bottom:y+h});
  }
  stage(0,72,108,y=>node(0,0,left,y,span,56,'Requirements Registry & Workload Specifications',['Models · Users · Latency · Quality · Throughput · SLOs · Budgets · Deployment constraints']));
  stage(1,198,218,y=>{
    const master=node(1,0,280,y,616,60,'Master Orchestrator / Agent Planner',['Requirements · Delegation · Coordination · Conflict resolution']);
    const agents=row(1,[1,2,3],y+88,80,['DevOps Agent','Reliability Agent','Cost Agent'],[['Serving · Placement','Routing · Scaling'],['Protect SLOs · Detect faults','Recovery plans'],['Token economics · GPU-hours','Budgets · Quality/cost']]);
    const bus=master.bottom+12;out.push(edge(`M${centre} ${master.bottom+2}V${bus}`,'edge',false));
    agents.forEach(a=>out.push(edge(`M${centre} ${bus}H${a.cx}V${a.y-3}`,'edge',true,{source:master.id,target:a.id})));
  });
  stage(2,434,246,y=>{
    const inputs=row(2,[0,1,4],y+8,88,['Workload Profiler','Predictive Intelligence','GPU Inventory & Topology'],[['Traffic · Tokens · Concurrency','Queues · Prefill/decode · KV cache'],['Demand · Capacity · Performance','Forecast uncertainty'],['GPU / VRAM / allocations','NVLink / IB · Compatibility']]);
    out.push(edge(`M${inputs[0].right+3} ${inputs[0].cy}H${inputs[1].x-4}`,'edge',true,{source:'3-0',target:'3-1'}));
    const opts=row(2,[2,3],y+112,80,['Configuration Optimizer','GPU Allocation Optimizer'],[['Engine · Batching · Quantization · Replicas','TP / PP · Prefill/decode layout'],['Placement · GPU assignment · Pools','Sharing · Capacity reservations']]);
    const bus=y+104;
    out.push(edge(`M${inputs[1].cx} ${inputs[1].bottom+2}V${bus}`,'edge',false));
    out.push(edge(`M${inputs[2].cx} ${inputs[2].bottom+2}V${bus}H${centre}`,'edge',false));
    opts.forEach(a=>out.push(edge(`M${centre} ${bus}H${a.cx}V${a.y-3}`,'edge',true,{source:'3-1 3-4',target:a.id})));
  });
  stage(3,698,128,y=>row(3,[0,1,2],y,72,['Candidate configurations','Benchmark & simulate','Policy & ranking'],[['Valid hardware / software'],['TTFT · ITL · Goodput · Quality · Cost'],['Reject unsafe · Rank options']],true));
  stage(4,844,156,y=>{
    const boxes=row(4,[0,1,2],y,72,['Permissions & Guardrails','Approval & Change','Deployment Controller'],[['Scoped tools · SLO/budget bounds'],['Plan/diff · Dry run · High-risk approval'],['Approved plan · Git/IaC · Rollback']]);
    out.push(edge(`M${boxes[0].right+3} ${boxes[0].cy}H${boxes[1].x-4}`,'edge',true,{source:'5-0',target:'5-1'}));
    out.push(edge(`M${boxes[1].right+3} ${boxes[1].cy}H${boxes[2].x-4}`,'control-edge',true,{connector:'approved-plan',source:'5-1',target:'5-2',condition:'approved'}));
    const holdY=y+80;
    out.push(edge(`M${centre} ${boxes[1].bottom+1}V${holdY-3}`,'hold-edge',true,{connector:'approval-hold',source:'5-1',target:'approval-hold',condition:'pending-or-rejected'}));
    out.push(`<g data-capstone-hold=""><rect class="hold" x="366" y="${holdY}" width="444" height="24" rx="8"/>${text('Pending / rejected: keep current configuration',380,holdY+18,17,'hold-text')}</g>`);
  });
  stage(5,1018,320,y=>{
    const routers=row(5,[0,1,2],y+6,72,['Client → API Gateway','NVIDIA Switchyard','NVIDIA Dynamo'],[['Auth · Admission · Rate limits'],['Model: quality · Task · Cost'],['KV locality · Queue · Health']],true);
    const engine=node(5,3,236,y+104,704,56,'Serving engine · vLLM / TensorRT-LLM',['Batching · KV-cache management · Parallelism · Quantization']);
    out.push(edge(`M${routers[2].cx} ${routers[2].bottom+2}V${engine.y-12}H${centre}V${engine.y-4}`,'edge',true,{source:'6-2',target:'6-3'}));
    const choiceY=engine.bottom+22;
    out.push(edge(`M${centre} ${engine.bottom+2}V${choiceY-13}`));
    out.push(`<g data-serving-choice=""><path class="choice" d="M${centre} ${choiceY-12}L${centre+19} ${choiceY}L${centre} ${choiceY+12}L${centre-19} ${choiceY}Z"/>${text('OR',centre,choiceY+5,16,'choice-text')}${text('Selected serving layout',left,choiceY+6,17,'choice-label')}</g>`);
    const layouts=row(5,[4,5],y+204,64,['Aggregated Serving','Disaggregated Serving'],[['Prefill + decode on the same workers'],['Separate prefill/decode · KV transfer']]);
    layouts.forEach((a,i)=>out.push(edge(`M${centre+(i?19:-19)} ${choiceY}H${a.cx}V${a.y-4}`,'edge',true,{connector:'serving-alternative',source:'6-3',target:a.id,condition:i?'disaggregated':'aggregated'})));
  });
  stage(6,1356,110,y=>{
    node(6,0,left,y,span,32,'gpu-02 · 8 × NVIDIA A100 80GB',[]);
    const gap=10,w=(span-7*gap)/8;
    out.push(`<g data-capstone-gpus="" aria-label="Eight GPU testbed">${Array.from({length:8},(_,i)=>`<rect class="gpu" x="${left+i*(w+gap)}" y="${y+36}" width="${w}" height="26" rx="5"/><text class="gpu-label" x="${left+i*(w+gap)+w/2}" y="${y+57}">GPU ${i}</text>`).join('')}</g>`);
  });
  stage(7,1484,210,y=>{
    const a=row(7,[0,1],y,68,['Telemetry & Monitoring','Historical Workload & Experiment Store'],[['Traces · Tokens · GPU/VRAM · TTFT/ITL · SLOs'],['Requirements · Traces · Configs · Outcomes']],true);
    const b=row(7,[2,3],y+88,68,['Prediction Model Training & Validation','Evaluation & Continuous Improvement'],[['Demand · Capacity/performance · Drift'],['Baselines · Incident replay · Regression · Accuracy']],true);
    out.push(edge(`M${a[1].cx} ${a[1].bottom+2}V${a[1].bottom+11}H${b[0].cx}V${b[0].y-4}`,'edge',true,{source:'8-1',target:'8-2'}));
  });
  const get=id=>nodes.get(id);
  out.push(edge(`M${centre} ${get('1-0').bottom+2}V${get('2-0').y-4}`,'edge',true,{source:'1-0',target:'2-0'}));
  for(const id of ['2-1','2-2','2-3']){const a=get(id);out.push(edge(`M${a.cx} ${a.bottom+2}V422H${centre}`,'edge',false,{source:id,target:'stage-3'}));}
  out.push(edge(`M${centre} 422V430`));
  for(const id of ['3-2','3-3']){const a=get(id);out.push(edge(`M${a.cx} ${a.bottom+2}V686H${centre}`,'edge',false,{source:id,target:'stage-4'}));}
  out.push(edge(`M${centre} 686V694`));
  out.push(edge(`M${get('4-2').cx} ${get('4-2').bottom+2}V832H${centre}V840`,'edge',true,{source:'4-2',target:'stage-5'}));
  // Approved configuration is a control path, distinct from client inference requests.
  const deploy=get('5-2'),engine=get('6-3'),gateway=get('6-0');
  out.push(edge(`M${deploy.right+3} ${deploy.cy}H1156V${engine.cy}H${engine.right+4}`,'control-edge',true,{connector:'approved-configuration',source:'5-2',target:'6-3',condition:'approved'}));
  out.push(`<text class="control-label" x="1146" y="${(deploy.cy+engine.cy)/2}" transform="rotate(-90 1146 ${(deploy.cy+engine.cy)/2})" text-anchor="middle">APPROVED CONFIG</text>`);
  for(const id of ['6-4','6-5']){const a=get(id);out.push(edge(`M${a.cx} ${a.bottom+2}V1346H${centre}`,'edge',false,{source:id,target:'stage-7'}));}
  out.push(edge(`M${centre} 1346V1352`));
  out.push(edge(`M${centre} 1469V1480`,'edge',true,{source:'stage-6 stage-7',target:'stage-8',flow:'runtime-and-GPU-telemetry'}));
  // Only validated evaluation feeds the next planning cycle; topology is not the feedback source.
  const evaluation=get('8-3'),profiler=get('3-0'),master=get('2-0'),feedbackX=1192;
  out.push(edge(`M${evaluation.right+3} ${evaluation.cy}H${feedbackX}V${master.cy}H${master.right+4}`,'feedback-edge',true,{connector:'evaluation-to-orchestrator',source:'8-3',target:'2-0'}));
  out.push(edge(`M${feedbackX} 478H${profiler.cx}V${profiler.y-4}`,'feedback-edge',true,{connector:'evaluation-to-profiler',source:'8-3',target:'3-0'}));
  out.push(`<text class="loop-label" x="1206" y="955" transform="rotate(-90 1206 955)" text-anchor="middle">VALIDATED FEEDBACK → PROFILER / AGENTS → RE-OPTIMIZATION</text>`);
  // Tokens return from serving to the gateway, not directly from the physical GPU inventory.
  out.push(edge(`M${engine.x-3} ${engine.cy}H34V${gateway.cy}H${gateway.x-4}`,'response-edge',true,{connector:'engine-token-return',source:'6-3',target:'6-0'}));
  out.push(`<text class="response-label" x="62" y="${(engine.cy+gateway.cy)/2}" transform="rotate(-90 62 ${(engine.cy+gateway.cy)/2})" text-anchor="middle">TOKENS</text>`);
  const marker=(id,colour)=>`<marker id="capstone-arrow-${id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M1 1L8 5L1 9" fill="none" stroke="${colour}" stroke-width="1.6"/></marker>`;
  const legend=capstonePalette.map((p,i)=>`<g data-colour-legend="${p.id}"><circle cx="${62+i*180}" cy="41" r="5" fill="${p.ink}"/>${text(p.label,75+i*180,47,16,'legend')}</g>`).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 1240 1754.2857" role="img" aria-labelledby="capstone-map-title capstone-map-description" data-capstone-diagram="">
    <title id="capstone-map-title">Agentic Inference Autopilot · Complete system architecture · One A4</title><desc id="capstone-map-description">${esc(data.introduction+' '+data.positioning+' '+data.objective)} Eight stages, 27 components and one A4. Solid arrows carry requests/data; dashed amber arrows configure serving after approval; green feedback returns from evaluation; blue tokens return from serving to the gateway. One serving layout is selected. Unapproved changes remain held. Hover or focus a component for its full specification.</desc>
    <defs>${marker('data','#657487')}${marker('control','#8d6324')}${marker('feedback','#437451')}${marker('response','#335f92')}${marker('hold','#8c3f45')}</defs>
    <style>svg{font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:#fdfdfb}text{fill:#4c5968}.stage{fill:var(--tint);stroke:var(--rule);stroke-width:1.2}.node{fill:#fff;stroke:var(--rule);stroke-width:1.3}.node-accent{stroke:var(--tone);stroke-width:3;stroke-linecap:round;fill:none}.node-title{fill:#243449;font-weight:650}.stage-title{fill:var(--tone);font-weight:650}.stage-chip{fill:var(--tone)}.stage-number{fill:#fff;text-anchor:middle;font-family:ui-monospace,monospace}.edge{stroke:#657487;stroke-width:1.7;fill:none}.control-edge{stroke:#8d6324;stroke-width:1.8;stroke-dasharray:6 4;fill:none}.feedback-edge{stroke:#437451;stroke-width:1.8;stroke-dasharray:7 5;fill:none}.response-edge{stroke:#335f92;stroke-width:1.8;fill:none}.response-label{fill:#335f92;font:13px ui-monospace,monospace}.control-label{fill:#8d6324;font:13px ui-monospace,monospace}.hold{fill:#fff4f3;stroke:#ae5a5a;stroke-width:1.1}.hold-edge{stroke:#ae5a5a;stroke-width:1.5;fill:none}.hold-text{fill:#8c3f45}.gpu{fill:#fff;stroke:var(--rule)}.gpu-label{fill:#335f92;font:18.5px ui-monospace,monospace;text-anchor:middle}.loop-label{fill:#437451;font:13px ui-monospace,monospace;letter-spacing:.03em}.choice{fill:#fff;stroke:#335f92;stroke-width:1.4}.choice-text{fill:#335f92;font-weight:650;text-anchor:middle}.choice-label{fill:#335f92}.legend{fill:#4c5968}[data-capstone-heading]:focus,[data-capstone-node]:focus{outline:2px solid var(--tone);outline-offset:3px}[data-capstone-node]:hover .node{stroke:var(--tone);stroke-width:2}</style>
    <rect width="1240" height="1754.2857" fill="#fdfdfb"/>${legend}
    ${text('Solid: request / data   ·   Amber dashed: approved control   ·   Green dashed: learning   ·   Blue: tokens',48,66,14,'legend')}
    ${out.join('')}
    ${text('Design specification · Integrations and gpu-02 availability remain unverified.',48,1718,16)}
  </svg>`;
}
