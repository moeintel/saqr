const motifs = [
  ['Profile<br>workloads', '<path d="M3 18h18M4 13l4-4 4 3 7-7"/><circle cx="19" cy="5" r="1.5"/>'],
  ['Evaluate<br>resources', '<rect x="3" y="4" width="18" height="6" rx="1.5"/><rect x="3" y="14" width="18" height="6" rx="1.5"/><path d="M7 7h.01M7 17h.01m4-10h6m-6 10h6"/>'],
  ['Recommend<br>a plan', '<path d="M5 3v18m7-18v18m7-18v18"/><rect x="3" y="7" width="4" height="4" rx="1"/><rect x="10" y="13" width="4" height="4" rx="1"/><rect x="17" y="5" width="4" height="4" rx="1"/>'],
  ['Validate<br>outcomes', '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>']
];
const icon = drawing => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">'+drawing+'</svg>';

export function renderAixoraCover(documentSource) {
  const artwork = new URL('./cover-gpu-lab.png', import.meta.url).href;
  const subtitle = documentSource.blocks[1].html.replace(/^<h2[^>]*>/, '<p class="cover-subtitle">').replace(/<\/h2>$/, '</p>');
  return `<article class="aixora-cover" aria-labelledby="aixora-cover-title">
    <div class="cover-masthead">
      ${icon('<rect x="7" y="7" width="10" height="10" rx="1.25"/><rect x="10" y="10" width="4" height="4" rx=".5"/><path d="M9 3v4m6-4v4M9 17v4m6-4v4M3 9h4m-4 6h4m10-6h4m-4 6h4"/>')}
      <p>Capstone research proposal</p>
    </div>
    <p class="cover-date"><time datetime="2026-11">November 2026</time></p>
    <figure class="cover-art"><img src="${artwork}" width="1024" height="1536" alt="Concept illustration of a GPU accelerator tray in a research lab"></figure>
    <div class="cover-copy">
      <h2 id="aixora-cover-title">AIXORA</h2>
      ${subtitle}
      <p class="cover-introduction">${documentSource.headerHtml}</p>
    </div>
    <ul class="cover-motifs">${motifs.map(([label,drawing])=>'<li>'+icon(drawing)+'<span>'+label+'</span></li>').join('')}</ul>
    <footer class="cover-footer">
      <dl>
        <div><dt>Proposed by</dt><dd>Mohammad Abu Jafar</dd></div>
        <div><dt>Program</dt><dd>MAAI Class of 2027<br>MBZUAI</dd></div>
        <div><dt>Supervisor</dt><dd>Prof. Manzoor Khan</dd></div>
      </dl>
      <div class="cover-imprint"><span>MBZUAI</span><span aria-hidden="true"></span><span>Capstone research proposal</span></div>
    </footer>
  </article>`;
}
