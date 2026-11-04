// One A4 overview; full, unchanged component specifications remain in accessible node titles.
const esc = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
export function renderCapstoneDiagram(data) {
  const out=[],left=76,span=1024,centre=588,positions=[];
  const text=(value,x,y,size=17,kind='body')=>`<text class="${kind}" x="${x}" y="${y}" font-size="${size}">${esc(value)}</text>`;
  const edge=(d,kind='edge',arrow=true)=>`<path class="${kind}" d="${d}"${arrow?' marker-end="url(#capstone-arrow)"':''}/>`;
  const node=(stage,index,x,y,w,h,label,lines=[])=>{
    const source=data.stages[stage].cards[index],detail=source.slice(1).join(' · '),id=`${stage+1}-${index}`;
    out.push(`<g data-capstone-node="${id}" data-capstone-title="${esc(source[0])}" data-capstone-detail="${esc(detail)}" tabindex="0" role="group" aria-label="${esc(source.join('. '))}"><title>${esc(source.join('. '))}</title><rect class="node" x="${x}" y="${y}" width="${w}" height="${h}" rx="4"/>${text(label,x+14,y+24,21,'node-title')}${lines.map((line,i)=>text(line,x+14,y+46+i*21,17)).join('')}</g>`);
    return {x,y,w,h,cx:x+w/2,bottom:y+h};
  };
  const row=(stage,indices,y,h,labels,bodies,flow=false)=>{
    const gap=24,w=(span-(indices.length-1)*gap)/indices.length;
    const nodes=indices.map((n,i)=>node(stage,n,left+i*(w+gap),y,w,h,labels[i],bodies[i]));
    if(flow)nodes.slice(0,-1).forEach((a,i)=>out.push(edge(`M${a.x+a.w+3} ${y+h/2}H${nodes[i+1].x-4}`)));
    return nodes;
  };
  function stage(index,y,h,build) {
    out.push(`<rect class="stage" x="48" y="${y}" width="1080" height="${h}" rx="6"/><g id="capstone-stage-${index+1}" data-capstone-heading="" data-capstone-stage="${index+1}" tabindex="-1" aria-label="${index+1}. ${esc(data.stages[index].title)}"><desc>${esc(data.stages[index].result||'')}</desc>${text(String(index+1).padStart(2,'0'),left,y+28,14,'number')}${text(data.stages[index].title,left+34,y+28,25,'stage-title')}`);
    build(y+40);out.push('</g>');positions.push({top:y,bottom:y+h});
    if(index<7)out.push(edge(`M${centre} ${y+h+3}V${y+h+14}`));
  }
  stage(0,134,100,y=>node(0,0,left,y,span,52,'Requirements Registry & Workload Specifications',['Models · Users · Latency · Quality · Throughput · SLOs · Budgets · Deployment constraints']));
  stage(1,252,204,y=>{
    const master=node(1,0,280,y,616,55,'Master Orchestrator / Agent Planner',['Understand requirements · Delegate · Coordinate · Resolve conflicts']);
    const agents=row(1,[1,2,3],y+80,72,['DevOps Agent','Reliability Agent','Cost Agent'],[['Serving · Placement','Routing · Scaling'],['Protect SLOs · Detect faults','Recovery plans'],['Token economics · GPU-hours','Budgets · Quality/cost']]);
    const bus=master.bottom+12;out.push(edge(`M${centre} ${master.bottom+2}V${bus}`,'edge',false));
    agents.forEach(a=>out.push(edge(`M${centre} ${bus}H${a.cx}V${a.y-3}`)));
  });
  stage(2,474,234,y=>{
    const inputs=row(2,[0,1,4],y,90,['Workload Profiler','Predictive Intelligence','GPU Inventory & Topology'],[['Traffic · Tokens · Concurrency','Queues · Prefill/decode · KV cache'],['Demand · Capacity · Performance','Forecast uncertainty'],['GPU / VRAM / allocations','NVLink / IB · Runtime compatibility']]);
    out.push(edge(`M${inputs[0].x+inputs[0].w+3} ${y+45}H${inputs[1].x-4}`));
    const opts=row(2,[2,3],y+106,72,['Configuration Optimizer','GPU Allocation Optimizer'],[['Engine · Batching · Quantization · Replicas','TP / PP · Prefill/decode layout'],['Placement · GPU assignment · Pools','Sharing · Capacity reservations']]);
    const bus=y+98;
    out.push(edge(`M${inputs[1].cx} ${inputs[1].bottom+2}V${bus}`,'edge',false));
    out.push(edge(`M${inputs[2].cx} ${inputs[2].bottom+2}V${bus}H${centre}`,'edge',false));
    opts.forEach(a=>out.push(edge(`M${centre} ${bus}H${a.cx}V${a.y-3}`)));
  });
  stage(3,726,116,y=>row(3,[0,1,2],y,64,['Candidate configurations','Benchmark & simulate','Policy arbitration & ranking'],[['Valid hardware / software'],['TTFT · ITL · Goodput · Quality · Cost'],['Reject unsafe · Rank recommendations']],true));
  stage(4,860,136,y=>{
    const nodes=row(4,[0,1,2],y,64,['Permissions & Guardrails','Approval & Change','Deployment Controller'],[['Scoped tools · SLO/budget bounds'],['Plan/diff · Dry run · Human gate'],['Git/IaC · Runtime · Canary/rollback']],true);
    out.push(edge(`M${centre} ${nodes[1].bottom+1}V${nodes[1].bottom+8}`));
    out.push(`<g data-capstone-hold="">${text('Pending / rejected → keep current configuration',382,y+86,17,'hold-text')}</g>`);
    out.push(edge(`M${nodes[2].cx} ${nodes[2].bottom+1}V${y+91}H${centre}`));
  });
  let gateway;
  stage(5,1014,304,y=>{
    const routers=row(5,[0,1,2],y+6,64,['Client → API Gateway','NVIDIA Switchyard','NVIDIA Dynamo'],[['Auth · Admission · Rate limits'],['Model: quality · Difficulty · Cost'],['Worker: KV locality · Queue · Health']],true);gateway=routers[0];
    const engine=node(5,3,236,y+94,704,56,'Serving engine · vLLM / TensorRT-LLM',['Batching · KV-cache management · Parallelism · Quantization']);
    out.push(edge(`M${routers[2].cx} ${routers[2].bottom+2}V${engine.y-10}H${centre}V${engine.y-3}`));
    out.push(text('Selected serving layout',centre-104,y+174,17,'number'));
    const layouts=row(5,[4,5],y+190,60,['Aggregated Serving','Disaggregated Serving'],[['Prefill + decode on the same workers'],['Separate prefill/decode · KV transfer']]);
    const bus=engine.bottom+12;out.push(edge(`M${centre} ${engine.bottom+2}V${bus}`,'edge',false));
    layouts.forEach(a=>out.push(edge(`M${centre} ${bus}H${a.cx}V${a.y-3}`)));
  });
  stage(6,1336,100,y=>{
    node(6,0,left,y,span,30,'gpu-02 · 8 × NVIDIA A100 80GB',[]);
    const gap=10,w=(span-7*gap)/8;
    out.push(`<g data-capstone-gpus="" aria-label="Eight GPU testbed">${Array.from({length:8},(_,i)=>`<rect class="gpu" x="${left+i*(w+gap)}" y="${y+34}" width="${w}" height="22" rx="3"/><text class="gpu-label" x="${left+i*(w+gap)+w/2}" y="${y+51}">GPU ${i}</text>`).join('')}</g>`);
  });
  stage(7,1454,204,y=>{
    const a=row(7,[0,1],y,64,['Telemetry & Monitoring','Historical Workload & Experiment Store'],[['Traces · Tokens · GPU/VRAM · SLOs · Failures'],['Requirements · Traces · Configs · Decisions · Outcomes']],true);
    const b=row(7,[2,3],y+84,64,['Prediction Model Training & Validation','Evaluation & Continuous Improvement'],[['Demand · Capacity/performance · Drift'],['Baselines · Incident replay · Regression · Accuracy']],true);
    out.push(edge(`M${a[1].cx} ${a[1].bottom+2}V${a[1].bottom+10}H${b[0].cx}V${b[0].y-3}`));
  });
  const feedbackX=1192,from=positions[7].top+60,to=positions[1].top+45;
  out.push(edge(`M1128 ${from}H${feedbackX}V${to}H1133`,'feedback-edge'));
  out.push(edge(`M${feedbackX} ${positions[2].top+45}H1133`,'feedback-edge'));
  out.push(`<text class="loop-label" x="1218" y="940" transform="rotate(-90 1218 940)" text-anchor="middle">TELEMETRY → VALIDATED PREDICTIONS → AGENTS → RE-OPTIMIZATION</text>`);
  const tokenTop=gateway.y+gateway.h/2;
  out.push(edge(`M48 1392H24V${tokenTop}H${gateway.x-4}`,'response-edge'));
  out.push(`<text class="response-label" x="15" y="1238" transform="rotate(-90 15 1238)" text-anchor="middle">TOKENS → CLIENT</text>`);
  const note='Design specification · Integrations and gpu-02 availability remain unverified.';
  return `<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 1240 1754.2857" role="img" aria-labelledby="capstone-map-title capstone-map-description" data-capstone-diagram="">
    <title id="capstone-map-title">Agentic Inference Autopilot · Complete system architecture · One A4</title><desc id="capstone-map-description">${esc(data.introduction+' '+data.positioning+' '+data.objective)} All eight stages and 27 components share one A4 overview. Focus or hover over a component for its complete technical specification. This is a design, not a verified deployment.</desc>
    <defs><marker id="capstone-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M1 1L8 5L1 9" fill="none" stroke="#6d6b67" stroke-width="1.5"/></marker></defs>
    <style>svg{font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:#fbf9f4}text{fill:#6d6b67}.stage{fill:#fbf9f4;stroke:#d6d8d5;stroke-width:1.3}.node{fill:#fbf9f4;stroke:#d6d8d5;stroke-width:1.2}.node-title,.stage-title{fill:#173b57;font-weight:650}.number{fill:#742d3e;font-family:ui-monospace,monospace}.edge{stroke:#6d6b67;stroke-width:1.5;fill:none}.feedback-edge{stroke:#89651f;stroke-width:1.8;stroke-dasharray:6 5;fill:none}.response-edge{stroke:#742d3e;stroke-width:1.4;fill:none}.response-label{fill:#742d3e;font:13px ui-monospace,monospace;letter-spacing:.03em}.hold-text{fill:#742d3e}.gpu{fill:#f3f0e8;stroke:#d6d8d5}.gpu-label{fill:#173b57;font:17px ui-monospace,monospace;text-anchor:middle}.loop-label{fill:#89651f;font:13px ui-monospace,monospace;letter-spacing:.04em}[data-capstone-heading]:focus,[data-capstone-node]:focus{outline:2px solid #742d3e;outline-offset:3px}</style>
    <rect width="1240" height="1754.2857" fill="#fbf9f4"/>
    ${text('CAPSTONE / A4 / V3.1 / MOHAMMAD ABU JAFAR',48,45,14,'number')}${text(data.title,48,82,35,'stage-title')}${text(data.edition,48,110,17)}
    ${out.join('')}
    ${text('Requirements → evidence-backed inference decisions → governed execution → continuous improvement',48,1683,18,'stage-title')}
    ${text(note,48,1705,16)}
  </svg>`;
}
